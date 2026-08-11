from pathlib import Path

import yt_dlp
from yt_dlp.utils import DownloadError


def download_media(
    url: str,
    output_directory: str | Path,
) -> Path:

    output_path = Path(output_directory)

    output_path.mkdir(
        parents=True,
        exist_ok=True,
    )

    options = {
        "outtmpl": str(
            output_path / "%(id)s.%(ext)s"
        ),
        "format": "bv*+ba/b",
        "merge_output_format": "mp4",
        "noplaylist": True,
    }

    try:
        with yt_dlp.YoutubeDL(options) as downloader:

            info = downloader.extract_info(
                url,
                download=True,
            )

            prepared = Path(
                downloader.prepare_filename(info)
            )

    except DownloadError as exc:
        raise RuntimeError(
            f"Could not download media from URL:\n"
            f"{url}\n\n"
            f"Reason: {exc}"
        ) from exc

    merged = prepared.with_suffix(".mp4")

    if merged.exists():
        return merged

    if prepared.exists():
        return prepared

    raise FileNotFoundError(
        "yt-dlp completed, but the downloaded "
        "media file could not be located."
    )