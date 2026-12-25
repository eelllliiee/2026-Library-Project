
import sys

from PySide6.QtWidgets import (
    QApplication,
    QWidget,
    QVBoxLayout,
    QLabel,
    QPushButton,
    QTextEdit
)

from recorder import VoiceRecorder
from transcriber import TranscriptionWorker


app = QApplication(sys.argv)

window = QWidget()
window.setWindowTitle("Library Voice Input")
window.resize(500, 350)

layout = QVBoxLayout(window)

status_label = QLabel("Ready")
layout.addWidget(status_label)

transcript_box = QTextEdit()
transcript_box.setReadOnly(True)
transcript_box.setPlaceholderText("Your spoken words will appear here...")
layout.addWidget(transcript_box)

record_button = QPushButton("Start recording")
layout.addWidget(record_button)

stop_button = QPushButton("Stop recording")
stop_button.setEnabled(False)
layout.addWidget(stop_button)

recorder = VoiceRecorder()
transcriber = TranscriptionWorker()


def on_transcription(text):
    transcript_box.append(text)


def on_error(error):
    status_label.setText("Error: " + error)


def start_recording():
    if recorder.isRunning() or transcriber.isRunning():
        return

    transcript_box.clear()

    transcriber.start()
    recorder.start()

    record_button.setEnabled(False)
    stop_button.setEnabled(True)

    status_label.setText("Starting...")


def stop_recording():
    if recorder.isRunning():
        recorder.stop()
        recorder.wait()

    if transcriber.isRunning():
        transcriber.stop()
        transcriber.wait()

    record_button.setEnabled(True)
    stop_button.setEnabled(False)

    status_label.setText("Recording stopped")


recorder.phrase_detected.connect(
    transcriber.submit_phrase
)

recorder.error_occurred.connect(on_error)
transcriber.error_occurred.connect(on_error)

transcriber.transcript_ready.connect(on_transcription)
transcriber.status_changed.connect(status_label.setText)

record_button.clicked.connect(start_recording)
stop_button.clicked.connect(stop_recording)


def close_event(event):
    stop_recording()
    event.accept()


window.closeEvent = close_event

window.show()

sys.exit(app.exec())
