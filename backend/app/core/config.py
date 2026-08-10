from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "TraceCut"
    version: str = "0.1.0"

    project_root: Path = Path(__file__).resolve().parents[3]

    storage_dir: Path = project_root / "storage"

    media_dir: Path = storage_dir / "media"
    audio_dir: Path = storage_dir / "audio"
    frames_dir: Path = storage_dir / "frames"
    clips_dir: Path = storage_dir / "clips"
    exports_dir: Path = storage_dir / "exports"

    models_dir: Path = project_root / "models"

    database_url: str = (
        "sqlite:///"
        + str(project_root / "tracecut.db")
    )

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()