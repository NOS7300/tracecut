from pathlib import Path

import yt_dlp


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

    with yt_dlp.YoutubeDL(options) as downloader:

        info = downloader.extract_info(
            url,
            download=True,
        )

        prepared = Path(
            downloader.prepare_filename(info)
        )

    merged = prepared.with_suffix(".mp4")

    if merged.exists():
        return merged

    if prepared.exists():
        return prepared

    raise FileNotFoundError(
        "yt-dlp completed, but the downloaded "
        "media file could not be located."
    )