import json
import subprocess
from pathlib import Path


def probe_media(path: str | Path) -> dict:
    """
    Extract media metadata using FFprobe.
    """

    media_path = Path(path)

    if not media_path.is_file():
        raise FileNotFoundError(
            f"Media file not found: {media_path}"
        )

    command = [
        "ffprobe",
        "-v",
        "error",
        "-show_format",
        "-show_streams",
        "-of",
        "json",
        str(media_path),
    ]

    result = subprocess.run(
        command,
        capture_output=True,
        text=True,
        check=True,
    )

    data = json.loads(result.stdout)

    streams = data.get("streams", [])
    format_data = data.get("format", {})

    video_stream = next(
        (
            stream
            for stream in streams
            if stream.get("codec_type") == "video"
        ),
        None,
    )

    audio_stream = next(
        (
            stream
            for stream in streams
            if stream.get("codec_type") == "audio"
        ),
        None,
    )

    metadata = {
        "filename": media_path.name,
        "size_bytes": media_path.stat().st_size,
        "duration": float(
            format_data.get("duration", 0)
        ),
        "format": format_data.get("format_name"),
        "video": None,
        "audio": None,
    }

    if video_stream:
        metadata["video"] = {
            "codec": video_stream.get("codec_name"),
            "width": video_stream.get("width"),
            "height": video_stream.get("height"),
            "fps": _parse_fps(
                video_stream.get("r_frame_rate")
            ),
        }

    if audio_stream:
        metadata["audio"] = {
            "codec": audio_stream.get("codec_name"),
            "sample_rate": audio_stream.get(
                "sample_rate"
            ),
            "channels": audio_stream.get(
                "channels"
            ),
        }

    return metadata


def _parse_fps(value: str | None) -> float | None:
    if not value or value == "0/0":
        return None

    numerator, denominator = value.split("/")

    if float(denominator) == 0:
        return None

    return float(numerator) / float(denominator)