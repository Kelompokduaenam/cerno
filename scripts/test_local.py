"""Select the disposable database before importing the app or collecting tests."""
import os
import argparse
from pathlib import Path
import subprocess
import sys

from dotenv import dotenv_values
from sqlalchemy.engine import make_url

api = Path(__file__).resolve().parents[1] / "apps" / "api"
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--migrate-only", action="store_true")
args = parser.parse_args()
values = dotenv_values(api / ".env.testing")
url = values.get("DATABASE_URL")
if not url or not make_url(url).database or not make_url(url).database.endswith("_test"):
    raise SystemExit("Konfigurasikan apps/api/.env.testing dengan database disposable *_test.")
environment = os.environ.copy()
environment.update({k: v for k, v in values.items() if v is not None})
environment["CERNO_TEST_DATABASE_URL"] = url
if args.migrate_only:
    raise SystemExit(subprocess.call([sys.executable, "-m", "alembic", "upgrade", "head"], cwd=api, env=environment))
raise SystemExit(subprocess.call([sys.executable, "-m", "pytest", "-q"], cwd=api, env=environment))
