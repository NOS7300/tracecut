from pathlib import Path

import cv2
import pytesseract
from pytesseract import Output


class OCREngine:



    def __init__(
        self,
        languages: str = "eng+hin+mar",
        min_confidence: float = 40.0,
        scale: int = 4,
        threshold: int = 160,
    ):
        self.languages = languages
        self.min_confidence = min_confidence
        self.scale = scale
        self.threshold = threshold

    def extract(
        self,
        image_path: str | Path,
    ) -> str:

        result = self.extract_with_confidence(
            image_path
        )

        return result["text"]

    def extract_with_confidence(
        self,
        image_path: str | Path,
    ) -> dict:

        image = Path(image_path)

        if not image.is_file():
            raise FileNotFoundError(
                f"Image not found: {image}"
            )

        data = pytesseract.image_to_data(
            str(image),
            lang=self.languages,
            output_type=Output.DICT,
        )

        return self._parse_ocr_data(data)

    def extract_region(
        self,
        image_path: str | Path,
        region: dict,
    ) -> dict:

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

        x = region["x"]
        y = region["y"]
        width = region["width"]
        height = region["height"]

        crop = image[
            y:y + height,
            x:x + width,
        ]

        if crop.size == 0:
            return {
                "text": "",
                "confidence": 0.0,
                "word_count": 0,
                "region": region["name"],
            }

        gray = cv2.cvtColor(
            crop,
            cv2.COLOR_BGR2GRAY,
        )

        gray = cv2.resize(
            gray,
            None,
            fx=self.scale,
            fy=self.scale,
            interpolation=cv2.INTER_CUBIC,
        )

        _, threshold = cv2.threshold(
            gray,
            self.threshold,
            255,
            cv2.THRESH_BINARY,
        )

        data = pytesseract.image_to_data(
            threshold,
            lang=self.languages,
            config="--psm 6",
            output_type=Output.DICT,
        )

        result = self._parse_ocr_data(data)

        result["region"] = region["name"]

        result["bbox"] = {
            "x": x,
            "y": y,
            "width": width,
            "height": height,
        }

        return result

    def _parse_ocr_data(
        self,
        data: dict,
    ) -> dict:

        words = []
        confidences = []

        for text, confidence in zip(
            data["text"],
            data["conf"],
        ):

            text = text.strip()

            try:
                confidence = float(confidence)
            except (TypeError, ValueError):
                continue

            if not text:
                continue

            if confidence < self.min_confidence:
                continue

            words.append(text)
            confidences.append(confidence)

        if not words:
            return {
                "text": "",
                "confidence": 0.0,
                "word_count": 0,
            }

        text = self._clean_text(words)

        if not text:
            return {
                "text": "",
                "confidence": 0.0,
                "word_count": 0,
            }

        cleaned_words = text.split()

        average_confidence = (
            sum(confidences)
            / len(confidences)
        )

        return {
            "text": text,
            "confidence": round(
                average_confidence,
                2,
            ),
            "word_count": len(cleaned_words),
        }

        average_confidence = (
            sum(confidences)
            / len(confidences)
        )

        return {
            "text": text,
            "confidence": round(
                average_confidence,
                2,
            ),
            "word_count": len(words),
        }


    @staticmethod
    def _clean_text(words: list[str]) -> str:

        cleaned = []

        for word in words:

            word = word.strip()

            if not word:
                continue

            # Remove surrounding punctuation/noise.
            word = word.strip(
                ".,!?;:'\"|\\/_-+=*()[]{}<>"
            )

            if not word:
                continue

            # Ignore isolated symbols/digits.
            if len(word) == 1:
                if not word.isalnum():
                    continue

                # Single Latin letters can be valid,
                # but isolated digits are usually OCR noise
                # in our current visual material.
                if word.isdigit():
                    continue

            cleaned.append(word)

        return " ".join(cleaned)