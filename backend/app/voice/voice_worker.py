import logging
import queue
import threading

import sounddevice as sd

from app.voice.command_grammar import match_command
from app.voice.vosk_engine import SAMPLE_RATE, VoskEngine

logger = logging.getLogger("voice_worker")

BLOCK_SIZE = 8000


class VoiceWorker:
    def __init__(self) -> None:
        self.is_running = False
        self.last_error: str | None = None
        self.event_queue: "queue.Queue[dict]" = queue.Queue()

        self._engine: VoskEngine | None = None
        self._stream: sd.RawInputStream | None = None
        self._audio_queue: "queue.Queue[bytes]" = queue.Queue()
        self._thread: threading.Thread | None = None
        self._stop_event = threading.Event()

    def start(self) -> bool:
        if self.is_running:
            return True

        try:
            self._engine = VoskEngine()
        except Exception as exc:  # model missing/corrupt, etc.
            self.last_error = f"não foi possível carregar o modelo de voz: {exc}"
            self.event_queue.put({"kind": "error", "message": self.last_error})
            return False

        try:
            self._stream = sd.RawInputStream(
                samplerate=SAMPLE_RATE,
                blocksize=BLOCK_SIZE,
                dtype="int16",
                channels=1,
                callback=self._audio_callback,
            )
            self._stream.start()
        except Exception as exc:  # no microphone / access denied
            self.last_error = f"não foi possível abrir o microfone: {exc}"
            self.event_queue.put({"kind": "error", "message": self.last_error})
            self._engine = None
            self._stream = None
            return False

        self._stop_event.clear()
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()
        self.is_running = True
        self.last_error = None
        return True

    def stop(self) -> None:
        self._stop_event.set()
        if self._thread is not None:
            self._thread.join(timeout=2)
        if self._stream is not None:
            self._stream.stop()
            self._stream.close()
        self.is_running = False
        self._thread = None
        self._stream = None
        self._engine = None

    def _audio_callback(self, indata, frames, time_info, status) -> None:
        if status:
            logger.debug("sounddevice status: %s", status)
        self._audio_queue.put(bytes(indata))

    def _run(self) -> None:
        assert self._engine is not None
        last_partial = ""
        while not self._stop_event.is_set():
            try:
                chunk = self._audio_queue.get(timeout=0.5)
            except queue.Empty:
                continue

            result = self._engine.accept_audio(chunk)
            if result is None:
                partial = self._engine.partial_text()
                if partial and partial != last_partial:
                    self.event_queue.put({"kind": "partial", "text": partial})
                last_partial = partial
                continue

            last_partial = ""
            text, confidence = result
            command = match_command(text)
            if command is not None:
                self.event_queue.put(
                    {"kind": "command", "command": command, "raw_text": text, "confidence": confidence}
                )
            else:
                self.event_queue.put({"kind": "unmatched", "text": text})


voice_worker = VoiceWorker()
