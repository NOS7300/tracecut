from pathlib import Path

import cv2


class SceneDetector:

    def __init__(
        self,
        threshold: float = 0.18,
        min_scene_gap: float = 8.0,
        confirmation_frames: int = 2,
    ):
        self.threshold = threshold
        self.min_scene_gap = min_scene_gap
        self.confirmation_frames = confirmation_frames

    def compare(
        self,
        first: str | Path,
        second: str | Path,
    ) -> float:

        image_a = cv2.imread(str(first))
        image_b = cv2.imread(str(second))

        if image_a is None:
            raise FileNotFoundError(
                f"Could not read frame: {first}"
            )

        if image_b is None:
            raise FileNotFoundError(
                f"Could not read frame: {second}"
            )

        image_a = cv2.resize(
            image_a,
            (320, 180),
        )

        image_b = cv2.resize(
            image_b,
            (320, 180),
        )

        gray_a = cv2.cvtColor(
            image_a,
            cv2.COLOR_BGR2GRAY,
        )

        gray_b = cv2.cvtColor(
            image_b,
            cv2.COLOR_BGR2GRAY,
        )

        # Blur reduces sensitivity to small movement,
        # compression noise and animation details.
        gray_a = cv2.GaussianBlur(
            gray_a,
            (5, 5),
            0,
        )

        gray_b = cv2.GaussianBlur(
            gray_b,
            (5, 5),
            0,
        )

        difference = cv2.absdiff(
            gray_a,
            gray_b,
        )

        return float(
            difference.mean() / 255.0
        )

    def is_scene_change(
        self,
        first: str | Path,
        second: str | Path,
    ) -> bool:

        return (
            self.compare(first, second)
            >= self.threshold
        )

    def detect(
        self,
        frames: list[str | Path],
    ) -> list[dict]:

        if not frames:
            return []

        frames = sorted(
            frames,
            key=lambda p: float(
                Path(p).stem.rsplit("_", 1)[1]
            ),
        )

        scenes = [
            {
                "timestamp": 0.0,
                "frame": str(frames[0]),
            }
        ]

        candidate_count = 0
        last_scene_time = 0.0

        for previous, current in zip(
            frames,
            frames[1:],
        ):

            current_path = Path(current)

            current_time = float(
                current_path.stem.rsplit("_", 1)[1]
            )

            score = self.compare(
                previous,
                current,
            )

            if score >= self.threshold:
                candidate_count += 1
            else:
                candidate_count = 0

            enough_gap = (
                current_time - last_scene_time
                >= self.min_scene_gap
            )

            confirmed = (
                candidate_count
                >= self.confirmation_frames
            )

            if confirmed and enough_gap:

                scenes.append(
                    {
                        "timestamp": current_time,
                        "frame": str(current),
                        "score": score,
                    }
                )

                last_scene_time = current_time
                candidate_count = 0

        return scenes