from pathlib import Path
from shutil import copy2

from app.core.config import settings
from app.ingestion.downloader import download_media
from app.ingestion.metadata import probe_media
from app.provenance.hashing import sha256_file


class MediaIngestionService:

    def ingest_local_file(
        self,
        source_path: str | Path,
    ) -> dict:

        source = Path(
            source_path
        ).expanduser().resolve()

        if not source.exists():
            raise FileNotFoundError(
                f"Media file not found: {source}"
            )

        if not source.is_file():
            raise ValueError(
                f"Path is not a file: {source}"
            )

        settings.media_dir.mkdir(
            parents=True,
            exist_ok=True,
        )

        destination = (
            settings.media_dir / source.name
        )

        if source != destination:
            copy2(source, destination)

        metadata = probe_media(
            destination
        )

        digest = sha256_file(
            destination
        )

        return {
            "filename": destination.name,
            "path": str(destination),
            "sha256": digest,
            "metadata": metadata,
        }

    def ingest_url(
        self,
        url: str,
    ) -> dict:

        destination = download_media(
            url,
            settings.media_dir,
        )

        metadata = probe_media(
            destination
        )

        digest = sha256_file(
            destination
        )

        return {
            "filename": destination.name,
            "path": str(destination),
            "source_url": url,
            "sha256": digest,
            "metadata": metadata,
        }