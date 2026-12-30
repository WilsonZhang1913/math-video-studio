"""The only contract a new math topic must implement."""
from typing import Protocol
from .canvas import Canvas
from .timeline import Timeline

class PreparedTopic(Protocol):
    timeline: Timeline
    events: list[dict]
    report: dict

    def draw(self, canvas: Canvas, progress: float, seconds: float) -> None:
        """Draw one frame using precomputed topic data."""
        ...

class Topic(Protocol):
    def prepare(self, config: dict) -> PreparedTopic:
        ...
