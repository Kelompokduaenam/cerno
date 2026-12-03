import hashlib
import importlib
import tempfile
from pathlib import Path
import unittest
from unittest.mock import patch
from ml.audit_release import classify
from ml.package_release import validate_review, build, REVIEW_GATES
from ml.common import CATALOG


class PublicationTests(unittest.TestCase):
    def test_scanner_synthetic_patterns_and_false_positive_caution(self):
        self.assertIn('email', classify('someone@example.test'))
        self.assertIn('credential', classify('OTP: 123456'))
        self.assertIn('long_digits', classify('123456789'))
        self.assertEqual(classify('halo kampus'), [])

    def test_import_has_no_training_side_effect(self):
        with patch('builtins.open', side_effect=AssertionError('Unexpected file read')):
            # Import recipe definitions only, not any CLI or notebook execution.
            module = importlib.import_module('ml.reproduce')
            self.assertTrue(callable(module.make_pipeline))

    def test_packaging_denies_pending_and_wrong_identity(self):
        with self.assertRaises(ValueError): validate_review({}, {})
        review = dict(release_id=CATALOG['release_id'], hashes={}, gates={})
        with self.assertRaises(ValueError): validate_review(review, {})
        review['gates'] = {name: dict(status='approved', reviewer='synthetic', evidence='fixture') for name in REVIEW_GATES}
        validate_review(review, {})
        with self.assertRaises(ValueError): validate_review(review, {'changed': 'hash'})

    def test_zip_allowlist_and_checksums_with_synthetic_bytes_only(self):
        from ml import package_release as package
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            source = root/'source'; source.mkdir()
            for name in package.FILES: (source/name).write_text('synthetic fixture')
            (source/'secret.env').write_text('synthetic excluded fixture')
            docs = root/'models/releases/reviewed-v1'; (docs/'notices').mkdir(parents=True)
            for name in ('MODEL_CARD.md','ATTRIBUTION.md','PUBLICATION_STATUS.md','README_SETUP.md','LICENSE_STATUS.md','notices/MPL-2.0.txt'):
                (docs/name).write_text('synthetic documentation')
            (docs/'PUBLICATION_STATUS.md').write_text('**Status: READY_FOR_PUBLICATION**')
            review = root/'review.json'; review.write_text('{}')
            with patch.object(package, 'ROOT', root), patch.object(package, 'verify', return_value={}), patch.object(package, 'validate_review'):
                path = build(source, review, root/'output')
            import zipfile
            with zipfile.ZipFile(path) as archive:
                self.assertNotIn('secret.env', archive.namelist())
                self.assertIn('freeze.json', archive.namelist())
                self.assertIn('artifacts/text_model.joblib', archive.namelist())
                for line in archive.read('SHA256SUMS.txt').decode().splitlines():
                    expected, name = line.split('  ', 1)
                    self.assertEqual(hashlib.sha256(archive.read(name)).hexdigest(), expected)


if __name__ == '__main__': unittest.main()
