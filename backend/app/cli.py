from __future__ import annotations

import argparse
import sys
from pathlib import Path

from app.intelligence.timeline_builder import TimelineBuilder
from app.intelligence.topic_detector import TopicDetector
from app.intelligence.highlight_detector import HighlightDetector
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


def main() -> int:
    parser = build_parser()

    args = parser.parse_args()

    if args.command == "process":
        return process_video(args)

    parser.print_help()

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
