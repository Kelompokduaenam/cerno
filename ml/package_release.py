"""Build a candidate ZIP only after recorded review gates pass. Never upload."""
import argparse
import json
import os
from pathlib import Path
import zipfile
from ml.common import CATALOG, FILES, ROOT, digest, private_output, verify

REVIEW_GATES = ('text_privacy', 'url_privacy', 'metadata_publication',
                'text_provenance', 'url_provenance', 'third_party_notices',
                'code_and_model_ownership', 'publication_authorization')


def validate_review(review, hashes):
    if review.get('release_id') != CATALOG['release_id'] or review.get('hashes') != hashes:
        raise ValueError('Review identity does not match exact frozen artifacts')
    for name in REVIEW_GATES:
        gate = review.get('gates', {}).get(name, {})
        if gate.get('status') != 'approved' or not gate.get('reviewer') or not gate.get('evidence'):
            raise ValueError('Publication review incomplete: '+name)


def build(source, review_path, output_path):
    source = Path(source).resolve()
    hashes = verify(source)
    review = json.loads(Path(review_path).read_text(encoding='utf8'))
    validate_review(review, hashes)  # Fail before creating any output.
    docs = ROOT/'models/releases/reviewed-v1'
    if '**Status: READY_FOR_PUBLICATION**' not in (docs/'PUBLICATION_STATUS.md').read_text(encoding='utf8'):
        raise ValueError('Public documentation still marks publication as held')
    output = private_output(output_path)
    archive = output/'cerno-models-reviewed-v1.zip'
    entries = {}
    for name in FILES:
        entries['freeze.json' if name == 'freeze.json' else 'artifacts/'+name] = source/name
    for name in ('MODEL_CARD.md', 'ATTRIBUTION.md', 'PUBLICATION_STATUS.md', 'README_SETUP.md', 'LICENSE_STATUS.md'):
        entries[name] = docs/name
    notice = docs/'notices/MPL-2.0.txt'
    if not notice.is_file(): raise ValueError('PSL license text missing')
    entries['notices/MPL-2.0.txt'] = notice
    checksums = ''.join(digest(path)+'  '+name+'\n' for name, path in sorted(entries.items()))
    with zipfile.ZipFile(archive, 'w', compression=zipfile.ZIP_DEFLATED) as zipped:
        for name, path in sorted(entries.items()):
            if path.is_symlink() or not path.is_file(): raise ValueError('Invalid release entry')
            zipped.write(path, arcname=name)
        zipped.writestr('SHA256SUMS.txt', checksums)
    with zipfile.ZipFile(archive) as zipped:
        if set(zipped.namelist()) != set(entries)|{'SHA256SUMS.txt'}:
            raise ValueError('Archive allowlist mismatch')
        import hashlib
        for name, path in entries.items():
            if hashlib.sha256(zipped.read(name)).hexdigest() != digest(path):
                raise ValueError('Archive member mismatch')
    print('Candidate ZIP built locally. This command never uploads or modifies the frozen source.')
    return archive


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', required=True)
    parser.add_argument('--review', required=True)
    parser.add_argument('--output', required=True)
    args = parser.parse_args()
    os.umask(0o077)
    try: build(args.source, args.review, args.output)
    except ValueError as error: raise SystemExit(str(error))


if __name__ == '__main__': main()
