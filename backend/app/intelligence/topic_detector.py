from dataclasses import dataclass
import re
import math

from app.intelligence.timeline import Timeline


@dataclass
class Topic:
    start: float
    end: float
    title: str
    text: str
    keywords: list[str]


class TopicDetector:

    STOPWORDS = {
        "the", "a", "an", "and", "or", "but",
        "if", "then", "than", "that", "this",
        "these", "those", "with", "from", "into",
        "about", "for", "are", "is", "was", "were",
        "be", "been", "being", "to", "of", "in",
        "on", "at", "as", "by", "it", "its",
        "we", "you", "they", "he", "she",
        "our", "your", "their", "how", "what",
        "why", "which", "who", "will", "would",
        "can", "could", "do", "does", "did",
        "have", "has", "had", "not", "so",
        "very", "just", "also", "more", "less",
        "now", "let", "lets", "understand",
        "look", "looking", "see", "seeing",
        "think", "thinking", "know", "going",
        "get", "gets", "got", "make", "makes",
        "made", "use", "uses", "using", "used",
        "provide", "provides", "perform",
        "performs", "working", "work", "works",
        "come", "comes", "take", "takes",
        "taking", "give", "gives", "given",
        "want", "wants", "should", "really",
        "actually",
    }
    CONCEPTS = {
    "GPU Architecture": [
        "gpu",
        "graphics processing unit",
        "graphics card",
        "gpu architecture",
    ],

    "CPU vs GPU": [
        "cpu",
        "gpu",
        "central processing unit",
        "graphics processing unit",
    ],

    "GPU Cores": [
        "cuda core",
        "cuda cores",
        "tensor core",
        "tensor cores",
        "ray tracing core",
        "ray tracing cores",
        "streaming multiprocessor",
        "sm",
        "gpc",
        "warp",
    ],

    "GPU Chip Architecture": [
        "ga-102",
        "transistors",
        "chip",
        "die",
        "gpc",
        "streaming multiprocessor",
        "cuda cores",
    ],

    "Graphics Memory": [
        "graphics memory",
        "gddr",
        "gddr6x",
        "gddr7",
        "memory chips",
        "memory bandwidth",
        "bandwidth",
        "bus width",
        "memory controller",
        "hbm",
        "hbm3e",
    ],

    "SIMD": [
        "simd",
        "single instruction multiple data",
        "parallel",
        "parallel tasks",
    ],

    "3D Graphics": [
        "3d",
        "vertices",
        "triangles",
        "model space",
        "world space",
        "graphics rendering",
        "rendering pipeline",
    ],

    "SIMT and Warps": [
        "simt",
        "single instruction multiple threads",
        "threads",
        "thread blocks",
        "warp",
        "warps",
        "warp divergence",
        "lockstep",
    ],

    "Bitcoin Mining": [
        "bitcoin",
        "bitcoin mining",
        "sha-256",
        "hash",
        "hashes",
        "asic",
        "blockchain",
    ],

    "Tensor Cores": [
        "tensor core",
        "tensor cores",
        "matrix multiplication",
        "matrix math",
        "matrices",
    ],

    "Neural Networks": [
        "neural network",
        "neural networks",
        "generative ai",
        "ai",
    ],

    "Ray Tracing": [
        "ray tracing",
        "ray tracing core",
        "ray tracing cores",
    ],
}



    def __init__(
        self,
        min_topic_duration: float = 45.0,
        max_topic_duration: float = 240.0,
        similarity_threshold: float = 0.12,
        merge_threshold: float = 0.20,
    ):
        self.min_topic_duration = min_topic_duration
        self.max_topic_duration = max_topic_duration
        self.similarity_threshold = similarity_threshold
        self.merge_threshold = merge_threshold

    # ---------------------------------------------------------
    # Public API
    # ---------------------------------------------------------

    def detect(
        self,
        timeline: Timeline,
    ) -> list[Topic]:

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

        initial_topics = self._segment(
            speech_events
        )

        merged_topics = self._merge_topics(
            initial_topics
        )

        return merged_topics

    # ---------------------------------------------------------
    # Initial segmentation
    # ---------------------------------------------------------

    def _segment(self, events):

        topics = []

        current = []
        current_start = None

        for event in events:

            if current_start is None:
                current_start = float(
                    event.timestamp
                )

            current.append(event)

            current_end = self._event_end(
                event
            )

            duration = (
                current_end - current_start
            )

            # Never split a topic before the
            # minimum duration.
            if duration < self.min_topic_duration:
                continue

            # Force a split when a topic becomes
            # too large.
            if duration >= self.max_topic_duration:

                topics.append(
                    self._build_topic(current)
                )

                current = []
                current_start = None
                continue

            # -------------------------------------------------
            # Compare the new segment with the ENTIRE
            # current topic, rather than only the previous
            # sentence.
            # -------------------------------------------------

            if len(current) < 3:
                continue

            current_text = self._topic_text(
                current
            )

            previous_text = current[-1].data.get(
                "text",
                ""
            )

            similarity = self._similarity(
                current_text,
                previous_text,
            )

            # Only split when the current segment
            # introduces a strong topic change.
            if similarity < self.similarity_threshold:

                completed = current[:-1]

                completed_duration = (
                    self._event_end(completed[-1])
                    - current_start
                )

                if (
                    completed_duration
                    >= self.min_topic_duration
                ):
                    topics.append(
                        self._build_topic(
                            completed
                        )
                    )

                    current = [
                        current[-1]
                    ]

                    current_start = float(
                        current[0].timestamp
                    )

        if current:
            topics.append(
                self._build_topic(current)
            )

        return topics

    # ---------------------------------------------------------
    # Topic merging
    # ---------------------------------------------------------

    def _merge_topics(
        self,
        topics: list[Topic],
    ) -> list[Topic]:

        if len(topics) <= 1:
            return topics

        merged = []

        current = topics[0]

        for next_topic in topics[1:]:

            similarity = self._similarity(
                current.text,
                next_topic.text,
            )

            combined_duration = (
                next_topic.end
                - current.start
            )

            # Merge topics when:
            #
            # 1. They are semantically related
            # 2. Combined duration is reasonable
            #
            if (
                similarity
                >= self.merge_threshold
                and combined_duration
                <= self.max_topic_duration
            ):

                current = self._combine_topics(
                    current,
                    next_topic,
                )

            else:

                merged.append(current)
                current = next_topic

        merged.append(current)

        return merged

    # ---------------------------------------------------------
    # Topic combination
    # ---------------------------------------------------------

    def _combine_topics(
        self,
        first: Topic,
        second: Topic,
    ) -> Topic:

        text = (
            first.text
            + " "
            + second.text
        ).strip()

        keywords = self._keywords(text)

        return Topic(
            start=first.start,
            end=second.end,
            title=self._make_title(
                keywords
            ),
            text=text,
            keywords=keywords,
        )

    # ---------------------------------------------------------
    # Helpers
    # ---------------------------------------------------------

    @staticmethod
    def _event_end(event) -> float:

        return float(
            event.data.get(
                "end",
                event.timestamp,
            )
        )

    @staticmethod
    def _topic_text(events) -> str:

        return " ".join(
            event.data.get(
                "text",
                "",
            )
            for event in events
        ).strip()

    def _build_topic(self, events) -> Topic:

        start = float(
            events[0].timestamp
        )

        end = self._event_end(
            events[-1]
        )

        text = self._topic_text(
            events
        )

        keywords = self._keywords(
            text
        )

        concepts = self._concepts(text)

        title = self._make_title(
            keywords,
            concepts,
        )

        return Topic(
            start=start,
            end=end,
            title=title,
            text=text,
            keywords=keywords,
        )

    # ---------------------------------------------------------
    # Keyword extraction
    # ---------------------------------------------------------

    def _keywords(
        self,
        text: str,
        limit: int = 8,
    ) -> list[str]:

        words = re.findall(
            r"[A-Za-z][A-Za-z0-9'-]+",
            text.lower(),
        )

        counts = {}

        for word in words:

            word = word.strip("-'")

            if (
                len(word) < 3
                or word in self.STOPWORDS
            ):
                continue

            counts[word] = (
                counts.get(word, 0) + 1
            )

        ranked = sorted(
            counts.items(),
            key=lambda item: (
                -item[1],
                item[0],
            ),
        )

        return [
            word
            for word, _ in ranked[:limit]
        ]

    # ---------------------------------------------------------
    # Similarity
    # ---------------------------------------------------------

    def _similarity(
        self,
        text_a: str,
        text_b: str,
    ) -> float:

        a = set(
            self._meaningful_words(
                text_a
            )
        )

        b = set(
            self._meaningful_words(
                text_b
            )
        )

        if not a or not b:
            return 0.0

        intersection = len(
            a & b
        )

        union = len(
            a | b
        )

        if union == 0:
            return 0.0

        jaccard = (
            intersection / union
        )

        # Add a small word-frequency component.
        #
        # This prevents a topic from being split
        # simply because the exact same words are
        # not repeated in every sentence.

        frequency_bonus = (
            self._frequency_overlap(
                text_a,
                text_b,
            )
        )

        return (
            0.75 * jaccard
            + 0.25 * frequency_bonus
        )

    def _meaningful_words(
        self,
        text: str,
    ) -> list[str]:

        words = re.findall(
            r"[A-Za-z][A-Za-z0-9'-]+",
            text.lower(),
        )

        return [
            word.strip("-'")
            for word in words
            if (
                len(word.strip("-'")) >= 3
                and word.strip("-'")
                not in self.STOPWORDS
            )
        ]

    def _frequency_overlap(
        self,
        text_a: str,
        text_b: str,
    ) -> float:

        words_a = self._meaningful_words(
            text_a
        )

        words_b = self._meaningful_words(
            text_b
        )

        if not words_a or not words_b:
            return 0.0

        counts_a = {}

        for word in words_a:
            counts_a[word] = (
                counts_a.get(word, 0)
                + 1
            )

        counts_b = {}

        for word in words_b:
            counts_b[word] = (
                counts_b.get(word, 0)
                + 1
            )

        shared = 0

        for word in counts_a:

            if word in counts_b:
                shared += min(
                    counts_a[word],
                    counts_b[word],
                )

        denominator = min(
            len(words_a),
            len(words_b),
        )

        if denominator == 0:
            return 0.0

        return min(
            shared / denominator,
            1.0,
        )

    # ---------------------------------------------------------
    # Title generation
    # ---------------------------------------------------------

    @staticmethod
    def _make_title(
        keywords: list[str],
        concepts: list[tuple[str, int]],
    ) -> str:

        if concepts:

            top_concept = concepts[0][0]

            if len(concepts) > 1:
                second_concept = concepts[1][0]

                if (
                    second_concept
                    != top_concept
                ):
                    return (
                        f"{top_concept} "
                        f"and "
                        f"{second_concept}"
                    )

            return top_concept

        if not keywords:
            return "Untitled Topic"

        return "  ".join(
            word.title()
            for word in keywords[:3]
        )
    def _concepts(
        self,
        text: str,
    ) -> list[tuple[str, int]]:

        text_lower = text.lower()

        scores = []

        for concept, phrases in self.CONCEPTS.items():

            score = 0

            for phrase in phrases:
                score += text_lower.count(
                    phrase.lower()
                )

            if score > 0:
                scores.append(
                    (concept, score)
                )

        scores.sort(
            key=lambda item: item[1],
            reverse=True,
        )

        return scores