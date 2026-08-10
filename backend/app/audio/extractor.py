from pathlib import Path
import subprocess

from app.core.config import settings


class AudioExtractor:

    def extract(
        self,
        media_path: str | Path,
    ) -> Path:

        source = Path(media_path)

        if not source.is_file():
            raise FileNotFoundError(
                f"Media file not found: {source}"
            )

        settings.audio_dir.mkdir(
            parents=True,
            exist_ok=True,
        )

        output = (
            settings.audio_dir
            / f"{source.stem}.wav"
        )

        command = [
            "ffmpeg",
            "-y",
            "-i",
            str(source),
            "-vn",
            "-ac",
            "1",
            "-ar",
            "16000",
            "-c:a",
            "pcm_s16le",
            str(output),
        ]

        subprocess.run(
            command,
            check=True,
            capture_output=True,
            text=True,
        )

        if not output.exists():
            raise RuntimeError(
                "FFmpeg completed but audio "
                "file was not created."
            )

        return output