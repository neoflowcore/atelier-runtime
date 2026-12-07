import tempfile
import unittest
from pathlib import Path
from preflight import inventory,validate_lock,check,PROFILE,MODELS


def lock():
    return {'profile':PROFILE,'python':'3.13.5','system':'Linux','machine':'x86_64','device':'cpu','packages':{'paddlepaddle':'3.2.1','paddleocr':'3.8.0','paddlex':'3.8.0','pypdfium2':'5.8.0','Pillow':'12.3.0','reportlab':'4.4.9'},'models':{k:'a'*64 for k in MODELS},'wheelhouse_sha256':'b'*64,'requirements_sha256':'c'*64,'source_commit':'d'*40,'source_tree':'e'*40}


class PreflightTests(unittest.TestCase):
    def test_inventory_determinism_and_change(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);(root/'b').write_bytes(b'b');(root/'a').write_bytes(b'a')
            digest,count=inventory(root);self.assertEqual(count,2);self.assertEqual(digest,inventory(root)[0])
            (root/'a').write_bytes(b'x');self.assertNotEqual(digest,inventory(root)[0])

    def test_symlink_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);(root/'a').write_bytes(b'a');(root/'link').symlink_to(root/'a')
            with self.assertRaises(ValueError): inventory(root)

    def test_unpinned_model_and_cpu_gpu_conflict(self):
        a=lock();a['models'][MODELS[0]]='PENDING'
        with self.assertRaises(ValueError):validate_lock(a)
        a=lock();a['packages']['paddlepaddle-gpu']='3.2.1'
        with self.assertRaises(ValueError):validate_lock(a)

    def test_missing_models_do_not_authorize(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);r=check(lock(),root,root/'wheelhouse',root/'requirements.txt')
            self.assertEqual(r['status'],'BLOCKED');self.assertFalse(r['dispatch_authorized']);self.assertFalse(r['real_inference_verified'])
            self.assertTrue(any(v.startswith('MODEL_MISMATCH:') for v in r['failures']))


if __name__=='__main__':unittest.main()
