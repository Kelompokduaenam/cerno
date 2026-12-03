"""Inspect pinned model objects locally. No prediction, fit, or dataset reading."""
import argparse
from collections import Counter
import json
import os
from pathlib import Path
import re
from ml.common import FILES, CATALOG, digest, private_output, runtime_features, verify, write_json

PATTERNS = {
    'email': re.compile(r'[\w.+-]+@[\w.-]+\.[a-z]{2,}', re.I),
    'phone': re.compile(r'(?<!\w)(?:\+?62|0)[\d .-]{8,15}\d(?!\w)'),
    'long_digits': re.compile(r'\d{8,}'),
    'url': re.compile(r'https?://|www\.', re.I),
    'credential': re.compile(r'\b(?:otp|pin|password|kata sandi)\s*[:= ]\s*\d{4,}', re.I),
    'absolute_path': re.compile(r'(?:[a-z]:[\\/]|/(?:home|Users|content|mnt)/)', re.I),
    'private_key': re.compile(r'BEGIN .*PRIVATE KEY'),
    'access_key': re.compile(r'AccountKey=[A-Za-z0-9+/]{30,}|gh[pousr]_[A-Za-z0-9]{30,}'),
}


def classify(value):
    return [kind for kind, pattern in PATTERNS.items() if pattern.search(value)]


def inspect_model(model):
    counts, findings, vocabulary, classes = Counter(), [], {}, Counter()
    seen = set()

    def walk(value, location='model', depth=0):
        if depth > 30 or id(value) in seen:
            return
        if isinstance(value, str):
            for kind in classify(value):
                counts[kind] += 1
                findings.append(dict(kind=kind, location=location, value=value))
            return
        if value is None or isinstance(value, (int, float, bool, bytes)):
            return
        seen.add(id(value))
        if isinstance(value, dict):
            for key, item in value.items():
                walk(key, location+'.key', depth+1)
                walk(item, location+'.value', depth+1)
        elif isinstance(value, (list, tuple, set)):
            for i, item in enumerate(value): walk(item, location+f'[{i}]', depth+1)
        elif type(value).__module__.startswith('numpy'):
            if getattr(getattr(value, 'dtype', None), 'kind', '') in 'OUS' and hasattr(value, 'flat'):
                for item in value.flat: walk(str(item), location+'.array', depth+1)
        elif hasattr(value, '__dict__'):
            classes[type(value).__module__+'.'+type(value).__name__] += 1
            words = getattr(value, 'vocabulary_', None)
            if isinstance(words, dict): vocabulary[location] = sorted(words)
            walk(vars(value), location, depth+1)
    walk(model)
    return dict(counts=counts, findings=findings, vocabulary=vocabulary, object_types=classes)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', required=True)
    parser.add_argument('--output', required=True)
    args = parser.parse_args()
    os.umask(0o077)
    root = Path(args.source).resolve()
    hashes = verify(root)  # Verify BEFORE any deserialization.
    output = private_output(args.output)
    runtime_features()
    import joblib
    summary = dict(schema_version=1, release_id=CATALOG['release_id'], hashes=hashes,
                   prediction_performed=False, datasets_read=False, models={})
    for task in ('text', 'url'):
        report = inspect_model(joblib.load(root/f'{task}_model.joblib'))
        write_json(output/f'{task}_private_inspection.json', report)
        summary['models'][task] = dict(candidate_counts=dict(report['counts']),
            vocabulary_sizes={key: len(words) for key, words in report['vocabulary'].items()},
            object_types=dict(report['object_types']), manual_privacy_review='pending')
    metadata_findings = []
    for name in ('text_manifest.json', 'url_manifest.json', 'freeze.json', 'cerno_features.py'):
        text = (root/name).read_text(encoding='utf8')
        # Store potentially sensitive matches only in ignored private output.
        for kind, pattern in PATTERNS.items():
            for match in pattern.finditer(text):
                metadata_findings.append(dict(file=name, kind=kind, value=match.group()))
    write_json(output/'metadata_private_findings.json', metadata_findings)
    summary['metadata_candidate_counts'] = dict(Counter(item['kind'] for item in metadata_findings))
    summary['publication_status'] = 'HOLD_PENDING_PROVENANCE_PRIVACY_AND_OWNER_REVIEW'
    write_json(output/'audit-summary.json', summary)
    print(json.dumps({'status': summary['publication_status'],
                      'models': {task: item['candidate_counts'] for task, item in summary['models'].items()},
                      'metadata_counts': summary['metadata_candidate_counts']}))


if __name__ == '__main__': main()
