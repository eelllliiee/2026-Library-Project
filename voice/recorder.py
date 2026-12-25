
import queue
import numpy as np
import sounddevice as sd
import torch

from PySide6.QtCore import QThread, Signal
from silero_vad import load_silero_vad, VADIterator


class VoiceRecorder(QThread):
    """
    Continuously records microphone audio and detects completed
    speech phrases using Silero VAD.
    """

    phrase_detected = Signal(object)
    error_occurred = Signal(str)

    SAMPLE_RATE = 16000
    BLOCK_SIZE = 512

    def __init__(self, parent=None):
        super().__init__(parent)

        self.audio_queue = queue.Queue()
        self.running = False

        self.model = None
        self.vad_iterator = None

    def stop(self):
        self.running = False

    def audio_callback(self, indata, frames, time_info, status):
        """Called by sounddevice whenever microphone audio arrives."""

        if status:
            print("Audio status:", status)

        if self.running:
            self.audio_queue.put(indata[:, 0].copy())

    def run(self):
        try:
            print("Loading Silero VAD...")

            self.model = load_silero_vad()
            self.vad_iterator = VADIterator(
                self.model,
                sampling_rate=self.SAMPLE_RATE,
                threshold=0.5,
                min_silence_duration_ms=700,
            )

            self.running = True
            speech_frames = []
            speech_started = False

            print("Microphone listening...")

            with sd.InputStream(
                samplerate=self.SAMPLE_RATE,
                channels=1,
                dtype="float32",
                blocksize=self.BLOCK_SIZE,
                callback=self.audio_callback,
            ):

                while self.running:
                    try:
                        audio = self.audio_queue.get(timeout=0.2)
                    except queue.Empty:
                        continue

                    audio_tensor = torch.from_numpy(audio)

                    event = self.vad_iterator(audio_tensor)

                    if event:
                        if "start" in event:
                            speech_started = True
                            speech_frames = [audio]

                        elif "end" in event and speech_started:
                            speech_frames.append(audio)

                            phrase = np.concatenate(speech_frames)

                            if len(phrase) > 0:
                                self.phrase_detected.emit(phrase)

                            speech_frames = []
                            speech_started = False

                    elif speech_started:
                        speech_frames.append(audio)

            self.vad_iterator.reset_states()

        except Exception as error:
            self.error_occurred.emit(str(error))

        finally:
            self.running = False
            print("Microphone stopped.")
