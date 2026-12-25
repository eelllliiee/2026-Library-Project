
import sys

from PySide6.QtWidgets import QApplication, QWidget, QVBoxLayout, QLabel, QPushButton
from recorder import VoiceRecorder


app = QApplication(sys.argv)

window = QWidget()
window.setWindowTitle("Voice Recorder Test")
window.resize(400, 180)

layout = QVBoxLayout(window)

status_label = QLabel("Ready to record")
layout.addWidget(status_label)

record_button = QPushButton("Start recording")
layout.addWidget(record_button)

stop_button = QPushButton("Stop recording")
stop_button.setEnabled(False)
layout.addWidget(stop_button)

recorder = VoiceRecorder()


def on_phrase_detected(audio):
    duration = len(audio) / 16000
    print(f"Speech detected! Duration: {duration:.2f} seconds")
    status_label.setText(f"Speech detected: {duration:.2f} seconds")


def on_error(error):
    print("ERROR:", error)
    status_label.setText(f"Error: {error}")


def start_recording():
    if recorder.isRunning():
        return

    recorder.start()
    record_button.setEnabled(False)
    stop_button.setEnabled(True)
    status_label.setText("Listening...")


def stop_recording():
    if recorder.isRunning():
        recorder.stop()
        recorder.wait()

    record_button.setEnabled(True)
    stop_button.setEnabled(False)
    status_label.setText("Recording stopped")


recorder.phrase_detected.connect(on_phrase_detected)
recorder.error_occurred.connect(on_error)

record_button.clicked.connect(start_recording)
stop_button.clicked.connect(stop_recording)

window.closeEvent = lambda event: (
    stop_recording(),
    event.accept()
)

window.show()

sys.exit(app.exec())
