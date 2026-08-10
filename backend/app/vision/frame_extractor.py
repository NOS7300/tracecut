from pathlib import Path

import cv2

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

        settings.frames_dir.mkdir(
            parents=True,
            exist_ok=True,
        )

        capture = cv2.VideoCapture(
            str(source)
        )

        if not capture.isOpened():
            raise RuntimeError(
                f"Could not open video: {source}"
            )

        fps = capture.get(
            cv2.CAP_PROP_FPS
        )

        if fps <= 0:
            capture.release()

            raise RuntimeError(
                "Unable to determine video FPS."
            )

        frame_interval = max(
            1,
            int(fps * interval_seconds),
        )

        frames = []

        frame_index = 0

        while True:

            success, frame = capture.read()

            if not success:
                break

            if frame_index % frame_interval == 0:

                timestamp = (
                    frame_index / fps
                )

                output = (
                    settings.frames_dir
                    / f"{source.stem}_{timestamp:.3f}.jpg"
                )

                cv2.imwrite(
                    str(output),
                    frame,
                    [
                        cv2.IMWRITE_JPEG_QUALITY,
                        85,
                    ],
                )

                frames.append({
                    "path": str(output),
                    "timestamp": timestamp,
                })

            frame_index += 1

        capture.release()

        return frames