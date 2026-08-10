from pathlib import Path

from app.vision.ocr import OCREngine
from app.vision.text_regions import TextRegionExtractor


class VisionAnalyzer:

    def __init__(
        self,
        ocr: OCREngine | None = None,
        regions: TextRegionExtractor | None = None,
        min_confidence: float = 50.0,
        max_words: int = 40,
        max_characters: int = 300,
    ):
        self.ocr = ocr or OCREngine()
        self.regions = (
            regions
            or TextRegionExtractor()
        )

        self.min_confidence = min_confidence
        self.max_words = max_words
        self.max_characters = max_characters

        self.ignored_text = {
            "branch education",
        }
    def _is_ignored_text(
        self,
        text: str,
    ) -> bool:

        normalized = " ".join(
            text.lower().split()
        )

        for ignored in self.ignored_text:

            if ignored in normalized:
                return True

        return False

    def analyze_frame(
        self,
        image_path: str | Path,
        timestamp: float | None = None,
    ) -> list[dict]:

        image_path = Path(image_path)

        detected_regions = (
            self.regions.detect(image_path)
        )

        results = []

        for region in detected_regions:

            result = self.ocr.extract_region(
                image_path,
                region,
            )
            if self._is_ignored_text(
                result.get("text", "")
            ):
                continue

            if not self._is_valid(result):
                continue

            results.append(
                {
                    "timestamp": timestamp,
                    "text": result["text"],
                    "confidence": result["confidence"],
                    "word_count": result["word_count"],
                    "region": result["region"],
                    "bbox": result["bbox"],
                    "frame": str(image_path),
                }
            )

        return self._deduplicate(results)

    def _is_valid(
        self,
        result: dict,
    ) -> bool:

        text = result.get("text", "").strip()

        if not text:
            return False

        confidence = float(
            result.get("confidence", 0.0)
        )

        if confidence < self.min_confidence:
            return False

        normalized = " ".join(text.split())
        tokens = normalized.split()

        if not tokens:
            return False

        if len(normalized) > self.max_characters:
            return False

        if len(tokens) > self.max_words:
            return False

        # -------------------------------------------------
        # English/Latin quality
        # -------------------------------------------------

        english_like = []

        for token in tokens:

            letters = [
                c for c in token
                if "a" <= c.lower() <= "z"
            ]

            if len(letters) >= 2:
                english_like.append(token)

        # We need at least one meaningful English-looking
        # word.
        if not english_like:
            return False

        # Calculate how much of the text is actually
        # represented by English-looking characters.
        latin_chars = sum(
            1
            for c in normalized
            if "a" <= c.lower() <= "z"
        )

        alphabetic_chars = sum(
            1
            for c in normalized
            if c.isalpha()
        )

        if alphabetic_chars == 0:
            return False

        latin_ratio = (
            latin_chars / alphabetic_chars
        )

        # Reject text dominated by Devanagari/other
        # characters.
        if latin_ratio < 0.55:
            return False

        # Reject extremely fragmented OCR.
        short_tokens = sum(
            1
            for token in tokens
            if len(token) <= 1
        )

        if short_tokens > len(tokens) * 0.35:
            return False

        return True

    @staticmethod
    def _deduplicate(
        results: list[dict],
    ) -> list[dict]:

        unique = {}

        for result in results:

            key = (
                result["text"]
                .strip()
                .lower()
            )

            if not key:
                continue

            existing = unique.get(key)

            if existing is None:
                unique[key] = result
                continue

            # Keep the highest-confidence result.
            if (
                result["confidence"]
                > existing["confidence"]
            ):
                unique[key] = result

        return list(unique.values())