from __future__ import annotations

import argparse
import sys
from pathlib import Path

from app.intelligence.timeline_builder import TimelineBuilder
from app.intelligence.topic_detector import TopicDetector
from app.intelligence.highlight_detector import HighlightDetector
from app.intelligence.query_engine import QueryEngine
from app.ingestion.service import MediaIngestionService
from app.rendering.clip_planner import ClipPlanner
from app.rendering.batch_renderer import BatchRenderer


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="tracecut",
        description=(
            "Multimodal AI video analysis and "
            "highlight extraction."
        ),
    )

    subparsers = parser.add_subparsers(
        dest="command",
        required=True,
    )

    process = subparsers.add_parser(
        "process",
        help="Analyze a video and generate highlights.",
    )

    process.add_argument(
        "video",
        type=Path,
        help="Input video file.",
    )

    process.add_argument(
        "--highlights",
        type=int,
        default=10,
        help="Number of highlights to render (default: 10).",
    )

    process.add_argument(
        "--whisper-model",
        default="small",
        help="Whisper model to use (default: small).",
    )

    process.add_argument(
        "--output",
        type=Path,
        default=Path("storage/output"),
        help="Output directory.",
    )

    extract = subparsers.add_parser(
    "extract",
    help="Find and render a requested part of a video.",
    )

    extract.add_argument(
        "video",
        help="Input video file or URL.",
    )

    extract.add_argument(
        "--request",
        required=True,
        help="Natural-language description of the desired section.",
    )

    extract.add_argument(
        "--whisper-model",
        default="small",
        help="Whisper model to use (default: small).",
    )

    extract.add_argument(
        "--output",
        type=Path,
        default=Path("storage/output"),
        help="Output directory.",
    )

    return parser


def process_video(args: argparse.Namespace) -> int:
    video = args.video.resolve()

    if not video.is_file():
        print(
            f"Error: video not found: {video}",
            file=sys.stderr,
        )
        return 1

    output_dir = args.output

    audio_dir = Path("storage/audio")
    frames_dir = Path("storage/frames")

    audio_dir.mkdir(
        parents=True,
        exist_ok=True,
    )

    frames_dir.mkdir(
        parents=True,
        exist_ok=True,
    )

    output_dir.mkdir(
        parents=True,
        exist_ok=True,
    )

    stem = video.stem

    audio_path = audio_dir / f"{stem}.wav"

    print("=" * 70)
    print("TRACECUT")
    print("=" * 70)
    print()
    print("Input:", video)
    print("Output:", output_dir)
    print()

    # -------------------------------------------------
    # Audio
    # -------------------------------------------------

    print("Extracting audio...")

    from app.audio.extractor import AudioExtractor

    extractor = AudioExtractor()

    audio_path = extractor.extract(video)
    print(
        f"Audio: {audio_path}"
    )

    # -------------------------------------------------
    # Frames
    # -------------------------------------------------

    print("Extracting frames...")

    from app.vision.frame_extractor import FrameExtractor

    frame_extractor = FrameExtractor()

    frame_records = frame_extractor.extract(
        video,
    )

    frames = sorted(
        frames_dir.glob(
            f"{stem}_*.jpg"
        )
    )

    if not frames:
        print(
            "Error: no frames were extracted.",
            file=sys.stderr,
        )
        return 1

    print(
        f"Frames: {len(frames)}"
    )

    # -------------------------------------------------
    # Timeline
    # -------------------------------------------------

    print()
    print("Building multimodal timeline...")

    timeline = TimelineBuilder(
        whisper_model=args.whisper_model,
    ).build(
        audio_path,
        frames,
    )

    print(
        f"Timeline events: {len(timeline)}"
    )

    # -------------------------------------------------
    # Topics
    # -------------------------------------------------

    print()
    print("Detecting topics...")

    topics = TopicDetector().detect(
        timeline
    )

    print(
        f"Topics: {len(topics)}"
    )

    # -------------------------------------------------
    # Highlights
    # -------------------------------------------------

    print()
    print("Detecting highlights...")

    highlights = HighlightDetector().detect(
        timeline,
        topics,
    )

    print(
        f"Highlights: {len(highlights)}"
    )

    if not highlights:
        print(
            "No highlights detected.",
            file=sys.stderr,
        )
        return 1

    # -------------------------------------------------
    # Clip planning
    # -------------------------------------------------

    print()
    print("Planning clips...")

    planner = ClipPlanner()

    plans = planner.plan(
        highlights[:args.highlights]
    )

    print(
        f"Clip plans: {len(plans)}"
    )

    if not plans:
        print(
            "No clips could be planned.",
            file=sys.stderr,
        )
        return 1

    # -------------------------------------------------
    # Rendering
    # -------------------------------------------------

    print()
    print("Rendering highlights...")

    renderer = BatchRenderer(
        output_dir=output_dir,
    )

    results = renderer.render(
        video,
        plans,
    )

    metadata = renderer.save_metadata(
        results
    )

    # -------------------------------------------------
    # Summary
    # -------------------------------------------------

    print()
    print("=" * 70)
    print("TRACE CUT COMPLETE")
    print("=" * 70)
    print()

    print(
        f"Generated highlights: {len(results)}"
    )

    print(
        f"Metadata: {metadata}"
    )

    print()

    for result in results:
        print(
            f"{result['rank']:02d}. "
            f"{result['start']:.2f}s -> "
            f"{result['end']:.2f}s | "
            f"score={result['score']:.2f}"
        )

        print(
            f"    {result['output']}"
        )

    print()

    return 0
def extract_video(args: argparse.Namespace) -> int:
    source = args.video
    output_dir = args.output

    output_dir.mkdir(
        parents=True,
        exist_ok=True,
    )

    print("=" * 70)
    print("TRACECUT EXTRACT")
    print("=" * 70)
    print()

    # -------------------------------------------------
    # Ingestion
    # -------------------------------------------------

    print("Ingesting media...")

    ingestion = MediaIngestionService()

    try:
        if source.startswith(("http://", "https://")):
            media = ingestion.ingest_url(source)
        else:
            media = ingestion.ingest_local_file(source)

    except (RuntimeError, FileNotFoundError, ValueError) as exc:
        print(
            f"Error: {exc}",
            file=sys.stderr,
        )
        return 1

    video = Path(media["path"])

    print(f"Video: {video}")

    # -------------------------------------------------
    # Audio
    # -------------------------------------------------

    print()
    print("Extracting audio...")

    from app.audio.extractor import AudioExtractor

    audio_path = AudioExtractor().extract(video)

    print(f"Audio: {audio_path}")

    # -------------------------------------------------
    # Frames
    # -------------------------------------------------

    print()
    print("Extracting frames...")

    from app.vision.frame_extractor import FrameExtractor

    frame_extractor = FrameExtractor()

    frame_extractor.extract(video)

    frames_dir = Path("storage/frames")

    frames = sorted(
        frames_dir.glob(
            f"{video.stem}_*.jpg"
        )
    )

    if not frames:
        print(
            "Error: no frames were extracted.",
            file=sys.stderr,
        )
        return 1

    print(f"Frames: {len(frames)}")

    # -------------------------------------------------
    # Timeline
    # -------------------------------------------------

    print()
    print("Building multimodal timeline...")

    timeline = TimelineBuilder(
        whisper_model=args.whisper_model,
    ).build(
        audio_path,
        frames,
    )

    print(
        f"Timeline events: {len(timeline)}"
    )

    # -------------------------------------------------
    # Topics
    # -------------------------------------------------

    print()
    print("Detecting topics...")

    topics = TopicDetector().detect(
        timeline
    )

    print(
        f"Topics: {len(topics)}"
    )

    # -------------------------------------------------
    # Query
    # -------------------------------------------------

    print()
    print("Searching requested section...")

    print(
        f"Request: {args.request}"
    )

    matches = QueryEngine().search(
        timeline,
        args.request,
        topics,
        limit=5,
    )

    if not matches:
        print(
            "No matching section found.",
            file=sys.stderr,
        )
        return 1

    best = matches[0]

    print()
    print(
        f"Best match: "
        f"{best.start:.2f}s -> "
        f"{best.end:.2f}s"
    )

    print(
        f"Score: {best.score:.2f}"
    )

    if best.topic:
        print(
            f"Topic: {best.topic}"
        )

    print(
        f"Text: {best.text}"
    )

    # -------------------------------------------------
    # Convert query match into a clip
    # -------------------------------------------------

    print()
    print("Planning clip...")

    from app.rendering.clip_planner import ClipPlanner

    planner = ClipPlanner()

    from app.intelligence.highlight_detector import Highlight

    highlight = Highlight(
        start=best.start,
        end=best.end,
        score=best.score,
        topic=best.topic or "Requested Section",
        text=best.text,
    )

    plans = planner.plan(
        [highlight]
    )

    if not plans:
        print(
            "Could not create clip plan.",
            file=sys.stderr,
        )
        return 1

    # -------------------------------------------------
    # Rendering
    # -------------------------------------------------

    print()
    print("Rendering requested section...")

    renderer = BatchRenderer(
        output_dir=output_dir,
    )

    results = renderer.render(
        video,
        plans,
    )

    if not results:
        print(
            "Rendering failed.",
            file=sys.stderr,
        )
        return 1

    metadata = renderer.save_metadata(
        results
    )

    print()
    print("=" * 70)
    print("TRACE CUT EXTRACT COMPLETE")
    print("=" * 70)
    print()

    for result in results:
        print(
            f"Output: {result['output']}"
        )

    print(
        f"Metadata: {metadata}"
    )

    return 0

def main() -> int:
    parser = build_parser()

    args = parser.parse_args()

    if args.command == "process":
        return process_video(args)

    if args.command == "extract":
        return extract_video(args)

    parser.print_help()

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
