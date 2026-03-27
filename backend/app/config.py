from __future__ import annotations

from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "公开信息关系研究平台"
    app_version: str = "0.1.0"
    app_phase: str = "skeleton"
    api_prefix: str = "/api"
    data_dir: Path = Path(__file__).resolve().parents[2] / "data"
    sqlite_path: Path = Path(__file__).resolve().parents[2] / "data" / "app.db"

    model_config = SettingsConfigDict(
        env_prefix="PIRP_",
        env_file=".env",
        extra="ignore",
    )


settings = Settings()

