from dataclasses import dataclass
from typing import Iterable

from app.intelligence.highlight_detector import Highlight


@dataclass
class ClipPlan:
    start: float
    end: float
    duration: float
    score: float
    topic: str
    text: str
    output_name: str


class ClipPlanner:
    def __init__(
        self,
        min_duration: float = 8.0,
        max_duration: float = 30.0,
        padding_before: float = 1.0,
        padding_after: float = 1.0,
    ):
        self.min_duration = min_duration
        self.max_duration = max_duration
        self.padding_before = padding_before
        self.padding_after = padding_after

    def plan(
        self,
        highlights: Iterable[Highlight],
    ) -> list[ClipPlan]:

        plans = []

        for index, highlight in enumerate(
            highlights,
            1,
        ):
            start = max(
                0.0,
                float(highlight.start)
                - self.padding_before,
            )

            end = (
                float(highlight.end)
                + self.padding_after
            )

            duration = end - start

            # Don't allow clips longer than the
            # configured maximum.
            if duration > self.max_duration:
                end = start + self.max_duration
                duration = self.max_duration

            # Skip clips that are too short.
            if duration < self.min_duration:
                continue

            plans.append(
                ClipPlan(
                    start=round(start, 3),
                    end=round(end, 3),
                    duration=round(
                        duration,
                        3,
                    ),
                    score=float(
                        highlight.score
                    ),
                    topic=highlight.topic,
                    text=highlight.text,
                    output_name=(
                        f"highlight_{index:03d}.mp4"
                    ),
                )
            )

        return plans
