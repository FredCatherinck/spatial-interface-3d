import json

from vosk import KaldiRecognizer, Model

from app.config import VOSK_MODEL_DIR
from app.voice.command_grammar import grammar_phrases

SAMPLE_RATE = 16000


class VoskEngine:
    def __init__(self) -> None:
        self._model = Model(str(VOSK_MODEL_DIR))
        self._recognizer = KaldiRecognizer(self._model, SAMPLE_RATE, json.dumps(grammar_phrases()))
        self._recognizer.SetWords(False)

    def accept_audio(self, pcm_bytes: bytes) -> tuple[str, float] | None:
        """Feed raw 16-bit PCM audio. Returns (text, confidence) on a finalized utterance."""
        if not self._recognizer.AcceptWaveform(pcm_bytes):
            return None
        result = json.loads(self._recognizer.Result())
        text = result.get("text", "").strip()
        if not text:
            return None
        return text, 1.0

    def partial_text(self) -> str:
        """Interim (not yet finalized) hypothesis, for live "is it hearing me" feedback."""
        partial = json.loads(self._recognizer.PartialResult())
        return partial.get("partial", "").strip()
