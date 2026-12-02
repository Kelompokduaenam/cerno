"""Public release identity only; datasets, binaries and approvals stay local."""
import hashlib,json
from pathlib import Path
CATALOG=json.loads(Path(__file__).with_name('final_release.json').read_text())
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def validate_final(root,task):
    root=Path(root);spec=CATALOG['models'][task]
    manifest_path=root/f'{task}_manifest.json'
    if digest(manifest_path)!=spec['manifest_sha256']:raise ValueError('RELEASE_MISMATCH')
    m=json.loads(manifest_path.read_text())
    if m['provisional'] or not m['gate_passed'] or m['evaluation']['split']!='test' or m['freeze_sha256']!=CATALOG['freeze_sha256'] or m['threshold']!=spec['threshold']:
        raise ValueError('MANIFEST_INVALID')
    if digest(root/'freeze.json')!=CATALOG['freeze_sha256']:raise ValueError('FREEZE_MISMATCH')
    if digest(root/'cerno_features.py')!=CATALOG['preprocessing_sha256']:raise ValueError('PREPROCESSING_MISMATCH')
    if digest(root/f'{task}_model.joblib')!=spec['artifact_sha256']:raise ValueError('CHECKSUM_MISMATCH')
    if hashlib.sha1((root/'public_suffix_list.dat').read_bytes()).hexdigest()!=CATALOG['psl_sha1']:raise ValueError('PSL_MISMATCH')
