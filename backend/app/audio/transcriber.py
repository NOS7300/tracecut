from pathlib import Path

from faster_whisper import WhisperModel


class Transcriber:

    def __init__(
        self,
        model_size: str = "small",
    ):

        self.model = WhisperModel(
            model_size,
            device="cuda",
            compute_type="float16",
        )

    def transcribe(
        self,
        audio_path: str | Path,
    ) -> list[dict]:

        audio = Path(audio_path)

        if not audio.is_file():
            raise FileNotFoundError(
                f"Audio file not found: {audio}"
            )

        segments, _ = self.model.transcribe(
            str(audio),
            word_timestamps=True,
            vad_filter=True,
        )

        results = []

        for segment in segments:

            words = []

            if segment.words:
                for word in segment.words:

                    words.append({
                        "word": word.word,
                        "start": word.start,
                        "end": word.end,
                    })

            results.append({
                "start": segment.start,
                "end": segment.end,
                "text": segment.text.strip(),
                "words": words,
            })

        return results