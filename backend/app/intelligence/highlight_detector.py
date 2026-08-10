from dataclasses import dataclass
import re

from app.intelligence.timeline import Timeline
from app.intelligence.topic_detector import Topic


@dataclass
class Highlight:
    start: float
    end: float
    score: float
    text: str
    topic: str = ""


class HighlightDetector:

    HIGH_VALUE_TERMS = {
        "gpu",
        "cpu",
        "graphics",
        "processor",
        "architecture",
        "core",
        "cores",
        "cuda",
        "memory",
        "bandwidth",
        "parallel",
        "simd",
        "simt",
        "warp",
        "threads",
        "tensor",
        "neural",
        "ai",
        "bitcoin",
        "ray tracing",
        "algorithm",
        "matrix",
        "matrices",
        "transistor",
        "transistors",
    }

    HOOK_PHRASES = {
        "how many",
        "why",
        "what happens",
        "the reason",
        "however",
        "but",
        "in order to",
        "this means",
        "the key",
        "the important",
        "imagine",
        "surprisingly",
        "rather than",
        "instead",
    }

    CTA_PHRASES = {
        "like and subscribe",
        "like, comment",
        "subscribe",
        "thanks for watching",
        "check out the link",
        "patreon",
        "sponsor",
        "sponsored by",
        "this video is sponsored",
        "follow me",
        "follow us",
    }

    def __init__(
        self,
        min_duration: float = 8.0,
        max_duration: float = 45.0,
        min_score: float = 2.0,
    ):
        self.min_duration = min_duration
        self.max_duration = max_duration
        self.min_score = min_score

    def detect(
        self,
        timeline: Timeline,
        topics: list[Topic] | None = None,
    ) -> list[Highlight]:

        speech_events = [
            event
            for event in timeline.events
            if event.event_type == "speech"
        ]

        if not speech_events:
            return []

        speech_events.sort(
            key=lambda event: event.timestamp
        )

        highlights = []

        for index, event in enumerate(speech_events):

            start = float(event.timestamp)

            end = float(
                event.data.get(
                    "end",
                    event.timestamp,
                )
            )

            text = str(
                event.data.get(
                    "text",
                    "",
                )
            ).strip()

            if self._is_excluded(text):
                continue

            if not text:
                continue

            score = self._score_text(text)

            # Try to extend short speech segments
            # with following segments.
            combined_text = text
            combined_end = end

            j = index + 1

            while (
                j < len(speech_events)
                and combined_end - start
                < self.max_duration
            ):

                next_event = speech_events[j]

                next_start = float(
                    next_event.timestamp
                )

                next_end = float(
                    next_event.data.get(
                        "end",
                        next_event.timestamp,
                    )
                )

                # Stop if there is a large gap.
                if next_start - combined_end > 6.0:
                    break

                candidate_text = str(
                    next_event.data.get(
                        "text",
                        "",
                    )
                ).strip()

                if candidate_text:
                    combined_text += " " + candidate_text

                combined_end = next_end

                j += 1

                if combined_end - start >= self.min_duration:
                    break

            duration = combined_end - start

            if duration < self.min_duration:
                continue

            score += self._duration_score(
                duration
            )

            score += self._number_score(
                combined_text
            )

            score += self._comparison_score(
                combined_text
            )

            score += self._hook_score(
                combined_text
            )

            score -= self._cta_penalty(
                combined_text
            )

            if score < self.min_score:
                continue

            topic_title = self._find_topic(
                start,
                combined_end,
                topics,
            )

            highlights.append(
                Highlight(
                    start=round(start, 2),
                    end=round(combined_end, 2),
                    score=round(score, 2),
                    text=combined_text,
                    topic=topic_title,
                )
            )

        highlights = self._remove_overlaps(
            highlights
        )

        highlights.sort(
            key=lambda item: item.score,
            reverse=True,
        )

        return highlights

    def _score_text(
        self,
        text: str,
    ) -> float:

        text_lower = text.lower()

        score = 0.0

        for term in self.HIGH_VALUE_TERMS:

            if term in text_lower:
                score += 1.0

        return score

    @staticmethod
    def _duration_score(
        duration: float,
    ) -> float:

        if 15 <= duration <= 35:
            return 2.0

        if 10 <= duration <= 45:
            return 1.0

        return 0.0

    @staticmethod
    def _number_score(
        text: str,
    ) -> float:

        numbers = re.findall(
            r"\b\d+(?:\.\d+)?\b",
            text,
        )

        if not numbers:
            return 0.0

        return min(
            len(numbers) * 0.75,
            3.0,
        )

    def _comparison_score(
        self,
        text: str,
    ) -> float:

        text_lower = text.lower()

        comparison_terms = [
            "versus",
            "vs",
            "compared",
            "difference",
            "more than",
            "less than",
            "faster than",
            "slower than",
            "while",
            "however",
            "but",
            "instead",
        ]

        return min(
            sum(
                1
                for term in comparison_terms
                if term in text_lower
            ),
            3,
        ) * 0.75

    def _hook_score(
        self,
        text: str,
    ) -> float:

        text_lower = text.lower()

        score = 0.0

        for phrase in self.HOOK_PHRASES:

            if phrase in text_lower:
                score += 0.75

        if "?" in text:
            score += 1.0

        return min(score, 3.0)

    def _cta_penalty(
        self,
        text: str,
    ) -> float:

        text_lower = text.lower()

        penalty = 0.0

        for phrase in self.CTA_PHRASES:

            if phrase in text_lower:
                penalty += 5.0

        return penalty

    @staticmethod
    def _find_topic(
        start: float,
        end: float,
        topics: list[Topic] | None,
    ) -> str:

        if not topics:
            return ""

        best_topic = None
        best_overlap = 0.0

        for topic in topics:

            overlap_start = max(
                start,
                topic.start,
            )

            overlap_end = min(
                end,
                topic.end,
            )

            overlap = max(
                0.0,
                overlap_end - overlap_start,
            )

            if overlap > best_overlap:
                best_overlap = overlap
                best_topic = topic

        if best_topic:
            return best_topic.title

        return ""

    @staticmethod
    def _remove_overlaps(
        highlights: list[Highlight],
    ) -> list[Highlight]:

        highlights.sort(
            key=lambda item: item.score,
            reverse=True,
        )

        kept = []

        for candidate in highlights:

            overlap = False

            for existing in kept:

                intersection_start = max(
                    candidate.start,
                    existing.start,
                )

                intersection_end = min(
                    candidate.end,
                    existing.end,
                )

                intersection = max(
                    0.0,
                    intersection_end
                    - intersection_start,
                )

                candidate_duration = (
                    candidate.end
                    - candidate.start
                )

                if candidate_duration <= 0:
                    continue

                overlap_ratio = (
                    intersection
                    / candidate_duration
                )

                if overlap_ratio > 0.5:
                    overlap = True
                    break

            if not overlap:
                kept.append(candidate)

        return kept

    def _is_excluded(
        self,
        text: str,
    ) -> bool:

        text_lower = text.lower()

        for phrase in self.CTA_PHRASES:
            if phrase in text_lower:
                return True

        return False