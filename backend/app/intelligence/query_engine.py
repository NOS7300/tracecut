from dataclasses import dataclass
import re

from app.intelligence.timeline import Timeline
from app.intelligence.topic_detector import Topic


@dataclass
class QueryMatch:
    start: float
    end: float
    score: float
    text: str
    topic: str | None = None


class QueryEngine:
    """
    Finds transcript regions relevant to a natural-language request.

    The first version intentionally uses lightweight lexical matching so
    TraceCut has no additional ML dependency for query understanding.
    """

    STOPWORDS = {
        "the", "a", "an", "and", "or", "but", "if", "then",
        "than", "that", "this", "these", "those", "with",
        "from", "into", "about", "for", "are", "is", "was",
        "were", "be", "been", "being", "to", "of", "in",
        "on", "at", "as", "by", "it", "its", "we", "you",
        "they", "he", "she", "our", "your", "their",
        "how", "what", "why", "which", "who", "will",
        "would", "can", "could", "do", "does", "did",
        "have", "has", "had", "not", "so", "very", "just",
        "also", "more", "less", "now", "let", "lets",
        "understand", "look", "looking", "see", "seeing",
        "think", "thinking", "know", "going", "get", "gets",
        "got", "make", "makes", "made", "use", "uses",
        "using", "used", "provide", "provides", "perform",
        "performs", "working", "work", "works", "come",
        "comes", "take", "takes", "taking", "give", "gives",
        "given", "want", "wants", "should", "really",
        "actually",
    }

    def __init__(
        self,
        min_score: float = 0.20,
    ):
        self.min_score = min_score

    def search(
        self,
        timeline: Timeline,
        query: str,
        topics: list[Topic] | None = None,
        limit: int = 5,
    ) -> list[QueryMatch]:

        query_terms = self._terms(query)

        if not query_terms:
            return []

        topic_lookup = topics or []

        matches: list[QueryMatch] = []

        speech_events = [
            event
            for event in timeline.events
            if event.event_type == "speech"
        ]

        for event in speech_events:
            text = event.data.get("text", "")

            if not text:
                continue

            text_terms = self._terms(text)

            if not text_terms:
                continue

            overlap = query_terms & text_terms

            if not overlap:
                continue

            score = len(overlap) / len(query_terms)

            # Small bonus when the matched words are relatively concentrated.
            score += min(
                len(overlap) / max(len(text_terms), 1),
                0.20,
            )

            if score < self.min_score:
                continue

            start = float(event.timestamp)
            end = float(
                event.data.get(
                    "end",
                    event.timestamp,
                )
            )

            topic_name = self._find_topic(
                start,
                end,
                topic_lookup,
            )

            matches.append(
                QueryMatch(
                    start=start,
                    end=end,
                    score=score,
                    text=text.strip(),
                    topic=topic_name,
                )
            )

        # Also search topic-level concepts. This makes queries such as
        # "GPU cores" work even when the exact phrase isn't in one segment.
        for topic in topic_lookup:
            topic_terms = (
                set(topic.keywords)
                | self._terms(topic.title)
            )

            overlap = query_terms & topic_terms

            if not overlap:
                continue

            score = len(overlap) / len(query_terms)

            score += 0.15

            matches.append(
                QueryMatch(
                    start=topic.start,
                    end=topic.end,
                    score=score,
                    text=topic.text,
                    topic=topic.title,
                )
            )

        matches.sort(
            key=lambda match: match.score,
            reverse=True,
        )

        return self._merge_matches(
            matches[: max(limit * 3, 10)],
            limit,
        )

    def _find_topic(
        self,
        start: float,
        end: float,
        topics: list[Topic],
    ) -> str | None:

        for topic in topics:
            if (
                topic.start <= start <= topic.end
                or topic.start <= end <= topic.end
            ):
                return topic.title

        return None

    @staticmethod
    def _terms(text: str) -> set[str]:
        words = re.findall(
            r"[A-Za-z][A-Za-z0-9'-]+",
            text.lower(),
        )

        return {
            word.strip("-'")
            for word in words
            if len(word.strip("-'")) >= 3
            and word.strip("-'") not in QueryEngine.STOPWORDS
        }

    @staticmethod
    def _merge_matches(
        matches: list[QueryMatch],
        limit: int,
    ) -> list[QueryMatch]:

        selected: list[QueryMatch] = []

        for match in matches:
            overlaps = False

            for existing in selected:
                if (
                    match.start <= existing.end
                    and match.end >= existing.start
                ):
                    overlaps = True
                    break

            if overlaps:
                continue

            selected.append(match)

            if len(selected) >= limit:
                break

        return selected
