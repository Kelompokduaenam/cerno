"""Export the actual API contract without accessing the database."""
import json
from pathlib import Path

from app.main import app


if __name__ == "__main__":
    destination = Path(__file__).resolve().parents[3] / "docs" / "openapi.json"
    destination.parent.mkdir(exist_ok=True)
    destination.write_text(json.dumps(app.openapi(), ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print("docs/openapi.json exported")
