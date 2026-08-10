from pathlib import Path
import subprocess

from app.rendering.clip_planner import ClipPlan


class ClipRenderer:
    def __init__(
        self,
        output_dir: str | Path = "storage/output",
    ):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(
            parents=True,
            exist_ok=True,
        )

    def render(
        self,
        video_path: str | Path,
        clip: ClipPlan,
    ) -> Path:

        video = Path(video_path)

        if not video.is_file():
            raise FileNotFoundError(
                f"Video not found: {video}"
            )

        output = (
            self.output_dir
            / clip.output_name
        )

        command = [
            "ffmpeg",
            "-y",

            "-ss",
            str(clip.start),

            "-i",
            str(video),

            "-t",
            str(clip.duration),

            "-map",
            "0:v:0",

            "-map",
            "0:a:0?",

            "-c:v",
            "h264_nvenc",

            "-preset",
            "p4",

            "-cq",
            "23",

            "-c:a",
            "aac",

            "-b:a",
            "192k",

            "-movflags",
            "+faststart",

            str(output),
        ]

        subprocess.run(
            command,
            check=True,
        )

        return output
