from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=Path(__file__).resolve().parents[1] / ".env", extra="ignore")

    risk_policy: Literal["rules-v1", "hybrid-v1"] = "rules-v1"
    ai_mode: Literal["disabled", "candidate", "final"] = "disabled"
    ai_model_dir: str = str(Path(__file__).resolve().parents[3] / "models" / "local")
    ai_psl_library: str = ""
    ai_psl_data: str = ""
    environment: Literal["development", "production"] = "development"
    allow_unverified_registration: bool = False
    database_url: str = "postgresql+psycopg://postgres:postgres@localhost:5432/cerno"
    ocr_backend: Literal["azure", "local-postgres"] = "azure"
    ocr_local_dir: str = "/app/.local/ocr"
    ocr_max_storage_bytes: int = 536870912
    ocr_min_free_bytes: int = 2147483648
    storage_connection_string: str = "UseDevelopmentStorage=true"
    ocr_queue_name: str = "cerno-ocr"
    ocr_container_name: str = "cerno-ocr"
    tesseract_cmd: str = "tesseract"
    tesseract_lang: str = "ind+eng"
    tessdata_prefix: str | None = None
    max_upload_bytes: int = 5_000_000
    session_days: int = 7
    allowed_origin: str = "http://localhost:5173"

    @property
    def production(self) -> bool:
        return self.environment.lower() == "production"


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
