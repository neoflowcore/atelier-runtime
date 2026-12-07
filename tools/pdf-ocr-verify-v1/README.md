# PDF_OCR_VERIFY_V1 — isolated candidate profile

2026-12-07. Additive candidate only, base 066418b37e949531e9f1da0fa0ff2f07dd3f9c03. Existing NODE_WEB_VERIFY schema, frozen Rev5.2 interfaces, dispatch, billing firewall, and workflow files are unchanged. This is not an advertised available execution capability. The runtime repo stores contracts and scripts, not compute, package binaries, models or case documents. No automatic Actions or provider dispatch. No runtime registration, source-write or cost authority is granted.

## Use case
Qualify LexLoom's PP-OCRv5 Korean + PaddleOCR-VL-1.8 local worker using synthetic Korean scans only. Real case data always stays on an institution-approved local PC. No remote actual case input, even for testing. Existing LexLoom cloud storage policy is unchanged.

## Provisioning gate (not performed)
- Choose a fresh approved x64 CPU or NVIDIA GPU environment. CPU manual inference is documented, not performance-qualified. GPU requires a compatible driver and build.
- Official candidate references: https://www.paddleocr.ai/main/en/version3.x/pipeline_usage/PaddleOCR-VL.html and https://www.paddleocr.ai/main/en/version3.x/algorithm/PaddleOCR-VL/PaddleOCR-VL-1.8.html . Python 3.9–3.13, PaddlePaddle >=3.2.1, PaddleOCR doc-parser 3.8.x; official NVIDIA offline image is about 10 GB. Do not assume a GPU or a downloaded image is present. Model names/directories are candidates until checked against installed API.
- On an approved provisioning machine with permitted network, obtain official wheels and model releases, review licenses and checksums, pin all transitive wheels (including hashes) in requirements.lock. Transfer via approved local media or approved infrastructure; do not upload models to GitHub or embed them in Git. Separate model provisioning from inference; egress disabled for inference.
- In the approved isolated Python environment, install only from the reviewed wheelhouse using python -m pip install --no-index --find-links <wheelhouse> --require-hashes -r requirements.lock. Do not install both Paddle CPU and GPU packages. No remote inference.
- Populate qualification-lock.template.json with exact platform and package versions, four model tree hashes, wheelhouse and lockfile hashes, exact target commit/tree. The template intentionally fails validation until all values are available. Hash formula: SHA256(UTF-8 compact JSON sorted list of [relative POSIX path, byte size, file SHA256]). Source integrity and OS isolation require separate receipts; preflight cannot prove them. Only use reviewed artifact hashes, not self-approved hashes of untrusted downloads.

## Read-only preflight
python preflight.py --lock <reviewed-lock.json> --models <local-model-root> --wheelhouse <wheelhouse> --requirements <requirements.lock> --receipt <new-receipt.json>

Status READY_FOR_SEPARATE_SYNTHETIC_INFERENCE_GATE means specified local metadata and file hashes match; it does NOT grant dispatch, certify a full dependency graph, prove imports/driver/OS egress, or establish model accuracy. Run pip check, exact source-tree verification, actual imports and device check separately. Do not put raw OCR values or filenames in public receipts. Missing/mismatched components return BLOCKED. No auto install, network access, model download or fallback.

## Remaining implementation and gates
1. Approved compute + exact dependencies/weights and source/egress attestation.
2. Genuine dual inference on synthetic scans; record exact commands, versions, model hash, timings and errors without raw case data.
3. Coordinate and PII coverage/false-positive scoring with ground truth; evaluate 0/90/180/270 degrees; image/signature candidates separate from true detection.
4. High-resolution A4 100/300 page benchmark, peak RAM/GPU, disk and cancellation.
5. Canonical receipt acceptance and explicit registration under a new versioned runtime contract if authorized. Do not modify frozen interfaces to claim availability.
6. Independent local production bridge: same-origin loopback UI/service under explicit user launch, no case content to GitHub/Atelier/cloud. Direct browser integration requires separate security/UX verification.

## Supplemental tests
python -m unittest discover -s . -p 'test_*.py'
Local candidate test run: 4/4 PASS (inventory changes/symlinks, placeholder rejection, CPU/GPU conflict, blocked absent artifacts). Tested Git blobs preflight.py 54061148d11cfad9bc1aa88d0ed1206b81f7b22b and test_preflight.py f1c7dcd221e1dc6d49e8b6612ffbf7192b961dab. No actual model execution, provision, registration or full runtime verification.
