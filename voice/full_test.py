
import sys

from PySide6.QtWidgets import (
    QApplication,
    QWidget,
    QVBoxLayout,
    QLabel,
    QPushButton,
    QLineEdit,
)

from recorder import VoiceRecorder
from transcriber import TranscriptionWorker
from parser import parse_book_phrase


app = QApplication(sys.argv)

window = QWidget()
window.setWindowTitle("Library Voice Input")
window.resize(500, 300)

layout = QVBoxLayout(window)

status_label = QLabel("Ready")
layout.addWidget(status_label)

author_label = QLabel("Author:")
layout.addWidget(author_label)

author_input = QLineEdit()
author_input.setPlaceholderText("Detected author...")
layout.addWidget(author_input)

title_label = QLabel("Book title:")
layout.addWidget(title_label)

title_input = QLineEdit()
title_input.setPlaceholderText("Detected book title...")
layout.addWidget(title_input)

record_button = QPushButton("Start recording")
layout.addWidget(record_button)

stop_button = QPushButton("Stop recording")
stop_button.setEnabled(False)
layout.addWidget(stop_button)


recorder = VoiceRecorder()
transcriber = TranscriptionWorker()


def on_transcription(text):

    print("\nTranscription:", text)

    result = parse_book_phrase(text)

    if result["success"]:

        author_input.setText(result["author"])
        title_input.setText(result["title"])

        status_label.setText("Book detected! Check the fields.")

    else:

        status_label.setText(
            "Could not identify author and title. Check transcription."
        )

        print("Parser could not identify both fields.")


def on_error(error):

    status_label.setText("Error: " + error)
    print("ERROR:", error)


def start_recording():

    if recorder.isRunning() or transcriber.isRunning():
        return

    author_input.clear()
    title_input.clear()

    transcriber.start()
    recorder.start()

    record_button.setEnabled(False)
    stop_button.setEnabled(True)

    status_label.setText("Listening...")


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

transcriber.transcript_ready.connect(on_transcription)
transcriber.error_occurred.connect(on_error)
transcriber.status_changed.connect(status_label.setText)

record_button.clicked.connect(start_recording)
stop_button.clicked.connect(stop_recording)


def close_event(event):

    stop_recording()
    event.accept()


window.closeEvent = close_event

window.show()

sys.exit(app.exec())
