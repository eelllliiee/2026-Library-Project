
import queue

from PySide6.QtCore import QThread, Signal
from faster_whisper import WhisperModel


class TranscriptionWorker(QThread):

    transcript_ready = Signal(str)
    status_changed = Signal(str)
    error_occurred = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)

        self.audio_queue = queue.Queue()
        self.model = None

    def submit_phrase(self, audio):
        """Add a completed audio phrase to the transcription queue."""
        self.audio_queue.put(audio)

    def stop(self):
        """Finish processing and stop the worker."""
        self.audio_queue.put(None)

    def run(self):
        try:
            self.status_changed.emit("Loading Whisper model...")

            # Load the model once, not for every phrase.
            self.model = WhisperModel(
                "small",
                device="cpu",
                compute_type="int8"
            )

            self.status_changed.emit("Whisper ready. Listening...")

            while True:
                audio = self.audio_queue.get()

                if audio is None:
                    break

                self.status_changed.emit("Transcribing...")

                segments, info = self.model.transcribe(
                    audio,
                    beam_size=5,
                    language=None,
                    vad_filter=False
                )

                text = " ".join(
                    segment.text.strip()
                    for segment in segments
                ).strip()

                if text:
                    print("TRANSCRIPTION:", text)
                    self.transcript_ready.emit(text)

            self.status_changed.emit("Transcription stopped.")

        except Exception as error:
            self.error_occurred.emit(str(error))
