from pathlib import Path

from app.audio.transcriber import Transcriber
from app.vision.scene_detector import SceneDetector
from app.vision.analyzer import VisionAnalyzer
from app.vision.ocr import OCREngine
from app.intelligence.timeline import Timeline


class TimelineBuilder:

    def __init__(
        self,
        whisper_model: str = "small",
    ):
        self.transcriber = Transcriber(
            whisper_model
        )

        self.scene_detector = SceneDetector()

        self.vision_analyzer = VisionAnalyzer(
            ocr=OCREngine(
                languages="eng",
                min_confidence=50.0,
            )
)
    def build(
        self,
        audio_path: str | Path,
        frames: list[str | Path],
    ) -> Timeline:

        timeline = Timeline()

        # -------------------------------------------------
        # 1. Speech
        # -------------------------------------------------

        print("Generating transcript...")

        transcript = self.transcriber.transcribe(
            audio_path
        )

        print(
            f"Speech segments: {len(transcript)}"
        )

        for segment in transcript:

            timeline.add(
                timestamp=float(
                    segment["start"]
                ),
                event_type="speech",
                data={
                    "end": float(
                        segment["end"]
                    ),
                    "text": segment["text"],
                },
            )

        # -------------------------------------------------
        # 2. Visual scenes
        # -------------------------------------------------

        print("Detecting visual scenes...")

        scenes = self.scene_detector.detect(
            [
                Path(frame)
                for frame in frames
            ]
        )

        print(
            f"Visual scenes: {len(scenes)}"
        )

        for scene in scenes:

            timeline.add(
                timestamp=float(
                    scene["timestamp"]
                ),
                event_type="visual_scene",
                data={
                    "frame": scene["frame"],
                    "score": scene.get(
                        "score"
                    ),
                },
            )

        # -------------------------------------------------
        # 3. OCR
        # -------------------------------------------------

        print("Running OCR on scene frames...")

        for scene in scenes:

            frame = scene["frame"]

            timestamp = float(
                scene["timestamp"]
            )

            results = (
                self.vision_analyzer.analyze_frame(
                    frame,
                    timestamp=timestamp,
                )
            )

            for result in results:

                timeline.add(
                    timestamp=timestamp,
                    event_type="visual_text",
                    data={
                        "text": result["text"],
                        "confidence": result[
                            "confidence"
                        ],
                        "region": result[
                            "region"
                        ],
                        "bbox": result[
                            "bbox"
                        ],
                        "frame": result[
                            "frame"
                        ],
                    },
                )

        timeline.sort()

        return timeline