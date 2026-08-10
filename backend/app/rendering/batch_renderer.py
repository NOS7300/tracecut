from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from app.rendering.clip_renderer import ClipRenderer


class BatchRenderer:
    def __init__(
        self,
        output_dir: str | Path = "storage/output",
    ):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(
            parents=True,
            exist_ok=True,
        )

        self.renderer = ClipRenderer()

    def render(
        self,
        video: str | Path,
        clips: list[Any],
        limit: int | None = None,
    ) -> list[dict]:

        video = Path(video)

        if not video.is_file():
            raise FileNotFoundError(
                f"Video not found: {video}"
            )

        if limit is not None:
            clips = clips[:limit]

        results = []

        for index, clip in enumerate(
            clips,
            start=1,
        ):
            print(
                f"Rendering {index}/{len(clips)}..."
            )

            # Give every batch item a predictable name.
            clip.output_name = (
                f"highlight_{index:03d}.mp4"
            )

            output = self.renderer.render(
                video,
                clip,
            )

            results.append(
                {
                    "rank": index,
                    "start": float(clip.start),
                    "end": float(clip.end),
                    "duration": float(clip.duration),
                    "score": float(clip.score),
                    "topic": clip.topic,
                    "text": clip.text,
                    "output": str(output),
                }
            )

        return results

    def save_metadata(
        self,
        results: list[dict],
        filename: str = "highlights.json",
    ) -> Path:

        output_path = self.output_dir / filename

        with output_path.open(
            "w",
            encoding="utf-8",
        ) as file:
            json.dump(
                results,
                file,
                indent=2,
                ensure_ascii=False,
            )

        return output_path
