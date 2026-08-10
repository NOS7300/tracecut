from pathlib import Path

import cv2


class TextRegionExtractor:

    def __init__(
        self,
        overlap: float = 0.4,
    ):
        self.overlap = overlap

    def detect(
        self,
        image_path: str | Path,
    ) -> list[dict]:

        image_path = Path(image_path)

        if not image_path.is_file():
            raise FileNotFoundError(
                f"Image not found: {image_path}"
            )

        image = cv2.imread(str(image_path))

        if image is None:
            raise ValueError(
                f"Unable to read image: {image_path}"
            )

        height, width = image.shape[:2]

        regions = []

        # Full frame.
        regions.append(
            self._region(
                "full",
                0,
                0,
                width,
                height,
            )
        )

        # Large overlapping regions.
        regions.append(
            self._region(
                "top_left",
                0,
                0,
                int(width * 0.6),
                int(height * 0.6),
            )
        )

        regions.append(
            self._region(
                "top_right",
                int(width * 0.4),
                0,
                int(width * 0.6),
                int(height * 0.6),
            )
        )

        regions.append(
            self._region(
                "bottom_left",
                0,
                int(height * 0.4),
                int(width * 0.6),
                int(height * 0.6),
            )
        )

        regions.append(
            self._region(
                "bottom_right",
                int(width * 0.4),
                int(height * 0.4),
                int(width * 0.6),
                int(height * 0.6),
            )
        )

        return regions

    @staticmethod
    def _region(
        name: str,
        x: int,
        y: int,
        width: int,
        height: int,
    ) -> dict:

        return {
            "name": name,
            "x": x,
            "y": y,
            "width": width,
            "height": height,
            "area": width * height,
        }