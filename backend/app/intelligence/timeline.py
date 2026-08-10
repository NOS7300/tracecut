from dataclasses import dataclass, field
from typing import Any


@dataclass
class TimelineEvent:
    timestamp: float
    event_type: str
    data: dict[str, Any] = field(default_factory=dict)


class Timeline:

    def __init__(self):
        self.events: list[TimelineEvent] = []

    def add(
        self,
        timestamp: float,
        event_type: str,
        data: dict[str, Any] | None = None,
    ):
        self.events.append(
            TimelineEvent(
                timestamp=timestamp,
                event_type=event_type,
                data=data or {},
            )
        )

    def sort(self):
        self.events.sort(
            key=lambda event: event.timestamp
        )

    def between(
        self,
        start: float,
        end: float,
    ) -> list[TimelineEvent]:

        return [
            event
            for event in self.events
            if start <= event.timestamp <= end
        ]

    def at(
        self,
        timestamp: float,
        tolerance: float = 2.0,
    ) -> list[TimelineEvent]:

        return [
            event
            for event in self.events
            if abs(event.timestamp - timestamp)
            <= tolerance
        ]

    def __len__(self):
        return len(self.events)