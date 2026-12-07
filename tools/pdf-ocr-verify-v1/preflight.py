"""Read-only PDF_OCR_VERIFY_V1 candidate preflight; no inference or provisioning."""
import argparse
import hashlib
import importlib.metadata as metadata
import json
import platform
import re
import sys
from pathlib import Path

PROFILE = 'PDF_OCR_VERIFY_V1'
MODELS = ('PP-OCRv5_mobile_det', 'korean_PP-OCRv5_mobile_rec', 'PP-DocLayoutV4', 'PaddleOCR-VL-1.8')
HEX = re.compile(r'[a-f0-9]{64}')
VERSION = re.compile(r'[0-9][A-Za-z0-9.+!-]*')


def require(ok):
    if not ok:
        raise ValueError('invalid qualification lock')


def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        for part in iter(lambda: stream.read(1024*1024), b''):
            h.update(part)
    return h.hexdigest()


def inventory(root):
    """Canonical hash of UTF-8 relative POSIX path, size, sha256 records. No symlinks."""
    require(root.is_dir() and not root.is_symlink())
    rows = []
    for p in sorted(root.rglob('*'), key=lambda p:p.relative_to(root).as_posix()):
        require(not p.is_symlink())
        if p.is_dir():
            continue
        require(p.is_file())
        before = p.stat()
        digest = sha(p)
        after = p.stat()
        require((before.st_size,before.st_mtime_ns)==(after.st_size,after.st_mtime_ns))
        rows.append([p.relative_to(root).as_posix(),after.st_size,digest])
    require(bool(rows))
    encoded = json.dumps(rows,ensure_ascii=False,separators=(',',':')).encode('utf-8')
    return hashlib.sha256(encoded).hexdigest(), len(rows)


def validate_lock(lock):
    require(isinstance(lock,dict) and set(lock)=={'profile','python','system','machine','device','packages','models','wheelhouse_sha256','requirements_sha256','source_commit','source_tree'})
    require(lock['profile']==PROFILE and re.fullmatch(r'3\.(?:9|10|11|12|13)\.\d+',lock['python']))
    require(lock['system'] in ('Windows','Linux') and lock['machine'] in ('AMD64','x86_64'))
    require(lock['device'] in ('cpu','gpu:0'))
    packages=lock['packages']
    require(isinstance(packages,dict) and all(isinstance(k,str) and re.fullmatch(r'[A-Za-z0-9_.-]+',k) and isinstance(v,str) and VERSION.fullmatch(v) for k,v in packages.items()))
    paddle='paddlepaddle' if lock['device']=='cpu' else 'paddlepaddle-gpu'
    other='paddlepaddle-gpu' if paddle=='paddlepaddle' else 'paddlepaddle'
    require({paddle,'paddleocr','paddlex','pypdfium2','Pillow','reportlab'} <= set(packages) and other not in packages)
    require(packages['paddleocr'].startswith('3.8.'))
    require(isinstance(lock['models'],dict) and set(lock['models'])==set(MODELS) and all(isinstance(v,str) and HEX.fullmatch(v) for v in lock['models'].values()))
    for key in ('wheelhouse_sha256','requirements_sha256'):
        require(isinstance(lock[key],str) and HEX.fullmatch(lock[key]))
    for key in ('source_commit','source_tree'):
        require(isinstance(lock[key],str) and re.fullmatch(r'[a-f0-9]{40}',lock[key]))
    return lock


def check(lock,models,wheelhouse,requirements):
    lock=validate_lock(lock)
    failures=[]
    if (platform.python_version(),platform.system(),platform.machine())!=(lock['python'],lock['system'],lock['machine']):
        failures.append('PLATFORM_MISMATCH')
    packages={}
    for name,expected in lock['packages'].items():
        try: actual=metadata.version(name)
        except metadata.PackageNotFoundError: actual=None
        packages[name]={'expected':expected,'actual':actual,'match':actual==expected}
        if actual!=expected: failures.append('PACKAGE_MISMATCH:'+name)
    other='paddlepaddle-gpu' if lock['device']=='cpu' else 'paddlepaddle'
    try:
        metadata.version(other); failures.append('CPU_GPU_CONFLICT')
    except metadata.PackageNotFoundError: pass
    model_status={}
    for name in MODELS:
        try:
            digest,count=inventory(models/name)
            model_status[name]={'sha256':digest,'files':count,'match':digest==lock['models'][name]}
        except (OSError,ValueError): model_status[name]={'match':False}
        if not model_status[name]['match']: failures.append('MODEL_MISMATCH:'+name)
    try: wheel_ok=inventory(wheelhouse)[0]==lock['wheelhouse_sha256']
    except (OSError,ValueError): wheel_ok=False
    if not wheel_ok: failures.append('WHEELHOUSE_MISMATCH')
    try: req_ok=requirements.is_file() and not requirements.is_symlink() and sha(requirements)==lock['requirements_sha256']
    except OSError: req_ok=False
    if not req_ok: failures.append('REQUIREMENTS_MISMATCH')
    return {'profile':PROFILE,'source_commit_expected':lock['source_commit'],'source_tree_expected':lock['source_tree'],'platform':{'python':platform.python_version(),'system':platform.system(),'machine':platform.machine()},'packages':packages,'models':model_status,'wheelhouse_match':wheel_ok,'requirements_match':req_ok,'failures':failures,'status':'BLOCKED' if failures else 'READY_FOR_SEPARATE_SYNTHETIC_INFERENCE_GATE','source_integrity_verified':False,'network_isolation_verified':False,'real_inference_verified':False,'dispatch_authorized':False}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--lock',type=Path,required=True);p.add_argument('--models',type=Path,required=True)
    p.add_argument('--wheelhouse',type=Path,required=True);p.add_argument('--requirements',type=Path,required=True)
    p.add_argument('--receipt',type=Path,required=True)
    args=p.parse_args()
    try:
        lock=json.loads(args.lock.read_text(encoding='utf-8'))
        receipt=check(lock,args.models,args.wheelhouse,args.requirements)
        with args.receipt.open('x',encoding='utf-8') as f: json.dump(receipt,f,indent=2,ensure_ascii=False)
        print(receipt['status'])
        return 1 if receipt['failures'] else 0
    except (OSError,ValueError,TypeError,KeyError):
        print('INVALID_OR_UNAVAILABLE_QUALIFICATION_INPUT',file=sys.stderr)
        return 2


if __name__=='__main__': raise SystemExit(main())
