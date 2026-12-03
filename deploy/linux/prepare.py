#!/usr/bin/env python3
"""Generate private deployment config or import the approved model ZIP. No network."""
import argparse
import getpass
import ipaddress
import json
import os
from pathlib import Path
import re
import runpy
import secrets
import shutil
import subprocess
import tempfile
from urllib.parse import urlsplit
import zipfile

REPO = Path(__file__).resolve().parents[2]
FILES = ('text_model.joblib', 'text_manifest.json', 'url_model.joblib',
         'url_manifest.json', 'cerno_features.py', 'public_suffix_list.dat', 'freeze.json')


def external(value):
    path = Path(value).expanduser()
    if not path.is_absolute():
        raise ValueError('Gunakan path absolut di luar repository.')
    path = path.resolve()
    if path == REPO or REPO in path.parents:
        raise ValueError('Konfigurasi dan model wajib berada di luar repository.')
    return path


def write_config(destination):
    destination = external(destination)
    if destination.exists():
        raise ValueError('Konfigurasi sudah ada; tidak ditimpa.')
    origin = input('Origin publik HTTPS (contoh https://cerno.example.org): ').strip().rstrip('/')
    parsed = urlsplit(origin)
    if (parsed.scheme != 'https' or not parsed.hostname or parsed.username or parsed.password
            or parsed.path or parsed.query or parsed.fragment or parsed.port
            or not re.fullmatch(r'[a-zA-Z0-9.-]+', parsed.hostname)):
        raise ValueError('Gunakan HTTPS dengan hostname tanpa port/path/query.')
    models = external(input('Direktori model privat absolut: ').strip())
    tag = subprocess.check_output(['git', 'rev-parse', '--short=12', 'HEAD'], cwd=REPO, text=True).strip()
    values = dict(RELEASE_TAG=tag, PUBLIC_ORIGIN=origin, APP_DOMAIN=parsed.hostname,
                  POSTGRES_PASSWORD=secrets.token_urlsafe(32), OCR_BACKEND="local-postgres",
                  MODEL_DIR=str(models), ALLOW_UNVERIFIED_REGISTRATION='true',
                  OCR_QUEUE_NAME='cerno-staging-ocr', OCR_CONTAINER_NAME='cerno-staging-ocr',
                  WEB_PORT='18080', TRUSTED_PROXY_CIDRS='127.0.0.1/32')
    # Single quotes prevent Compose interpolation of credentials containing '$'.
    if any(any(c in str(v) for c in "'\r\n\x00") for v in values.values()):
        raise ValueError('Nilai konfigurasi mengandung karakter yang tidak didukung.')
    destination.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    with open(destination, 'x', encoding='utf-8', opener=lambda p, f: os.open(p, f, 0o600)) as stream:
        stream.write('\n'.join(f"{k}='{v}'" for k, v in values.items()) + '\n')
    print('Konfigurasi privat dibuat; isinya tidak ditampilkan.')


def import_models(source, destination):
    destination = external(destination)
    if destination.exists():
        raise ValueError('Tujuan sudah ada; gunakan direktori release baru.')
    destination.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    with tempfile.TemporaryDirectory(prefix='.cerno-import-', dir=destination.parent) as temp:
        stage = Path(temp) / 'models'
        stage.mkdir(mode=0o750)
        with zipfile.ZipFile(source) as archive:
            for filename in FILES:
                member = 'freeze.json' if filename == 'freeze.json' else f'artifacts/{filename}'
                matches = [entry for entry in archive.infolist() if entry.filename == member]
                if len(matches) != 1 or matches[0].file_size > 128 * 1024 * 1024:
                    raise ValueError('Paket model tidak sesuai format release.')
                # Never extract paths or execute supplied Python/pickle files.
                with archive.open(matches[0]) as src, (stage / filename).open('xb') as dst:
                    shutil.copyfileobj(src, dst, length=1024 * 1024)
        release = runpy.run_path(str(REPO / 'apps/api/app/ai/release.py'))
        for task in ('text', 'url'):
            release['validate_final'](stage, task)
        # GID 10001 matches only this application's container user. No world-read fallback.
        for path in [stage, *stage.iterdir()]:
            os.chown(path, -1, 10001)
            path.chmod(0o750 if path.is_dir() else 0o640)
        stage.rename(destination)
    print('Tujuh file release terverifikasi; model tidak dimuat atau dievaluasi.')


def main():
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    config = sub.add_parser('config')
    config.add_argument('destination')
    models = sub.add_parser('models')
    models.add_argument('zip_file')
    models.add_argument('destination')
    args = parser.parse_args()
    try:
        if args.command == 'config':
            write_config(args.destination)
        else:
            import_models(args.zip_file, args.destination)
    except (ValueError, OSError, KeyError, zipfile.BadZipFile, subprocess.SubprocessError):
        # Exception text can include secrets/paths. Keep diagnostic deliberately bounded.
        raise SystemExit('Persiapan gagal: periksa input, format/checksum release, izin file dan GID 10001. Tidak ada isi privat dicetak.')


if __name__ == '__main__':
    main()
