from pathlib import Path
import subprocess

from app.core.config import settings


class FrameExtractor:

    def extract(
        self,
        media_path: str | Path,
        interval_seconds: float = 2.0,
    ) -> list[dict]:

        source = Path(media_path)

        if not source.is_file():
            raise FileNotFoundError(
                f"Media file not found: {source}"
            )

        if interval_seconds <= 0:
            raise ValueError(
                "interval_seconds must be greater than 0."
            )

        settings.frames_dir.mkdir(
            parents=True,
            exist_ok=True,
        )

        output_pattern = (
            settings.frames_dir
            / f"{source.stem}_%08d.jpg"
        )

        command = [
            "ffmpeg",
            "-hide_banner",
            "-loglevel",
            "error",
            "-i",
            str(source),
            "-vf",
            f"fps=1/{interval_seconds}",
            "-q:v",
            "2",
            "-y",
            str(output_pattern),
        ]

        subprocess.run(
            command,
            check=True,
        )

        frame_paths = sorted(
            settings.frames_dir.glob(
                f"{source.stem}_*.jpg"
            )
        )

        frames = []

        for index, frame_path in enumerate(frame_paths):
            timestamp = index * interval_seconds

            frames.append(
                {
                    "path": str(frame_path),
                    "timestamp": timestamp,
                }
            )

        return frames
