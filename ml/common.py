"""Shared offline tooling. Never download data or execute handover Python."""
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
CATALOG = json.loads((ROOT/'apps/api/app/ai/final_release.json').read_text(encoding='utf8'))
FILES = ('text_model.joblib', 'text_manifest.json', 'url_model.joblib',
         'url_manifest.json', 'cerno_features.py', 'public_suffix_list.dat', 'freeze.json')


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def verify(root):
    root = Path(root).resolve()
    for name in FILES:
        if (root/name).is_symlink() or not (root/name).is_file():
            raise ValueError('Missing or linked release member')
    expected = {'freeze.json': CATALOG['freeze_sha256'],
                'cerno_features.py': CATALOG['preprocessing_sha256']}
    for task, spec in CATALOG['models'].items():
        expected[f'{task}_model.joblib'] = spec['artifact_sha256']
        expected[f'{task}_manifest.json'] = spec['manifest_sha256']
    for name, value in expected.items():
        if digest(root/name) != value:
            raise ValueError('Frozen artifact mismatch')
    if hashlib.sha1((root/'public_suffix_list.dat').read_bytes()).hexdigest() != CATALOG['psl_sha1']:
        raise ValueError('Frozen PSL mismatch')
    return {name: digest(root/name) for name in FILES}


def private_output(value):
    path = Path(value).expanduser().resolve()
    if path == ROOT or (ROOT in path.parents and ROOT/'.local' not in path.parents):
        raise ValueError('Output must be outside repo or under ignored .local')
    if path.exists():
        raise ValueError('Output exists, use a fresh directory')
    path.mkdir(parents=True, mode=0o700)
    return path


def runtime_features():
    sys.path.insert(0, str(ROOT/'apps/api'))
    from app.ai import features
    # Map only the reviewed implementation, not cerno_features.py from the ZIP.
    sys.modules['cerno_features'] = features
    return features


def write_json(path, value):
    Path(path).write_text(json.dumps(value, indent=2, ensure_ascii=False)+'\n', encoding='utf8')
