"""Prepare a private local PostgreSQL cluster without changing the installed service."""

import argparse
import json
import os
from pathlib import Path
import secrets
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]
LOCAL = ROOT / ".local"
API = ROOT / "apps" / "api"


def executable(name: str) -> str:
    found = shutil.which(name)
    if found:
        return found
    candidates = sorted(Path(os.environ.get("ProgramFiles", "C:/Program Files")).glob(f"PostgreSQL/*/bin/{name}.exe"), reverse=True)
    if not candidates:
        raise SystemExit(f"Tidak menemukan {name}; tambahkan PostgreSQL bin ke PATH.")
    return str(candidates[0])


def run(args, **kwargs):
    subprocess.run(args, check=True, **kwargs)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=55432)
    parser.add_argument("--stop", action="store_true")
    args = parser.parse_args()
    config_path = LOCAL / "local.json"
    data = LOCAL / "postgres"
    if args.stop:
        if not config_path.exists() or not (data / "PG_VERSION").exists():
            raise SystemExit("Cluster CERNO belum dibuat.")
        run([executable("pg_ctl"), "-D", str(data), "stop", "-m", "fast"])
        return
    if not config_path.exists():
        if (API / ".env").exists() or (API / ".env.testing").exists() or data.exists():
            raise SystemExit("Konfigurasi/data lokal sudah ada. Setup otomatis tidak menimpanya; ikuti docs/LOCAL_DEVELOPMENT.md untuk konfigurasi manual.")
        LOCAL.mkdir(parents=True, exist_ok=True)
        config_path.write_text(json.dumps({"port": args.port, "password": secrets.token_hex(24)}), encoding="utf-8")
    config = json.loads(config_path.read_text(encoding="utf-8"))
    password = config["password"]
    if not (data / "PG_VERSION").exists():
        password_file = LOCAL / "init-password"
        password_file.write_text(password, encoding="utf-8")
        try:
            run([executable("initdb"), "-D", str(data), "-U", "cerno_local", "--auth-host=scram-sha-256", "--auth-local=scram-sha-256", "--encoding=UTF8", f"--pwfile={password_file}"], stdout=subprocess.DEVNULL)
        finally:
            password_file.unlink(missing_ok=True)
    status = subprocess.run([executable("pg_ctl"), "-D", str(data), "status"], capture_output=True)
    if status.returncode:
        run([executable("pg_ctl"), "-D", str(data), "-l", str(LOCAL / "postgres.log"), "-o", f"-p {config['port']} -h 127.0.0.1", "-w", "start"])
    import psycopg
    from psycopg import sql

    with psycopg.connect(host="127.0.0.1", port=config["port"], user="cerno_local", password=password, dbname="postgres", autocommit=True) as db:
        for name in ["cerno_dev", "cerno_test"]:
            if not db.execute("SELECT 1 FROM pg_database WHERE datname = %s", (name,)).fetchone():
                db.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(name)))
    tesseract = shutil.which("tesseract") or "C:/Program Files/Tesseract-OCR/tesseract.exe"
    for name, filename in [("cerno_dev", ".env"), ("cerno_test", ".env.testing")]:
        url = f"postgresql+psycopg://cerno_local:{password}@127.0.0.1:{config['port']}/{name}"
        path = API / filename
        if not path.exists():
            content = (API / ".env.example").read_text(encoding="utf-8")
            lines = [f"DATABASE_URL={url}" if line.startswith("DATABASE_URL=") else f"TESSERACT_CMD={tesseract}" if line.startswith("TESSERACT_CMD=") else line for line in content.splitlines()]
            lines.append(f"TESSDATA_PREFIX={(API / '.venv' / 'tessdata').as_posix()}")
            if name.endswith("_test"):
                lines.extend([f"CERNO_TEST_DATABASE_URL={url}", "OCR_QUEUE_NAME=cerno-test-ocr", "OCR_CONTAINER_NAME=cerno-test-ocr"])
            path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        environment = os.environ.copy()
        # Read only our selected environment; do not let an inherited DATABASE_URL
        # accidentally migrate a different database.
        from dotenv import dotenv_values
        environment.update({key: value for key, value in dotenv_values(path).items() if value is not None})
        from sqlalchemy.engine import make_url
        actual = make_url(environment["DATABASE_URL"])
        if actual.host != "127.0.0.1" or actual.port != config["port"] or actual.database != name:
            raise SystemExit(f"{filename} berbeda dari cluster setup; migrasi otomatis dihentikan.")
        run([str(API / ".venv" / "Scripts" / "alembic.exe"), "upgrade", "head"], cwd=API, env=environment)
    print("Cluster CERNO siap; cerno_dev dan cerno_test dimigrasikan. Rahasia disimpan hanya di file lokal yang diabaikan Git.")


if __name__ == "__main__":
    main()
