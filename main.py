from __future__ import annotations
import sys
import warnings
import cv2
import numpy as np
from PyQt6.QtCore import Qt, pyqtSlot
from PyQt6.QtGui import QFont, QImage, QPixmap
from PyQt6.QtWidgets import QApplication, QHBoxLayout, QLabel, QMainWindow, QPushButton, QProgressBar, QStackedWidget, QVBoxLayout, QWidget
from voxsign.app_core import VoxSignCore
from voxsign.config import Config

warnings.filterwarnings("ignore", category=FutureWarning)

class HomePage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent_window = parent
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        title = QLabel("VoxSign")
        title.setFont(QFont("Arial", 48, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        subtitle = QLabel("Demande d'assistance aux personnes sourdes et muets")
        subtitle.setFont(QFont("Arial", 22))
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(subtitle)

        start_btn = QPushButton("Commencer maintenant")
        start_btn.clicked.connect(self.start_sign_mode)
        layout.addWidget(start_btn)

        self.status_label = QLabel("pret")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.status_label)

        self.parent_window.core.status_update.connect(self.status_label.setText)

    def start_sign_mode(self):
        self.parent_window.show_sign_mode()

class SignModePage(QWidget):
    def __init__(self, core, parent=None):
        super().__init__(parent)
        self.core = core
        self.parent_window = parent
        layout = QVBoxLayout(self)

        top = QHBoxLayout()
        back = QPushButton("retour")
        back.clicked.connect(self.parent_window.show_home)
        top.addWidget(back)
        layout.addLayout(top)

        self.video_label = QLabel("Chargement de la Caméra....")
        self.video_label.setMinimumSize(1020, 620)
        self.video_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.video_label)

        self.pred_label = QLabel("En attendant le signe...")
        self.pred_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.pred_label)

        self.conf_bar = QProgressBar()
        self.conf_bar.setRange(0, 100)
        layout.addWidget(self.conf_bar)

        self.gemini_label = QLabel("Pret à répondre")
        self.gemini_label.setWordWrap(True)
        self.gemini_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.gemini_label)

        self.status_label = QLabel("")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.status_label)

        controls = QHBoxLayout()
        speak_btn = QPushButton("Parler")
        speak_btn.clicked.connect(self.speak_current)
        controls.addWidget(speak_btn)
        stop_btn = QPushButton("Eteignez la Caméra")
        stop_btn.clicked.connect(self.stop_camera)
        controls.addWidget(stop_btn)
        layout.addLayout(controls)

        self.core.frame_ready.connect(self.update_video)
        self.core.prediction_ready.connect(self.update_prediction)
        self.core.sentence_ready.connect(self.update_gemini)
        self.core.confidence_update.connect(self.update_confidence)
        self.core.status_update.connect(self.status_label.setText)

    @pyqtSlot(np.ndarray)
    def update_video(self, frame: np.ndarray):
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        frame_resized = cv2.resize(frame_rgb, (1020, 620))
        h, w = frame_resized.shape[:2]
        q_img = QImage(frame_resized.data, w, h, 3 * w, QImage.Format.Format_RGB888)
        self.video_label.setPixmap(QPixmap.fromImage(q_img))

    @pyqtSlot(str, float)
    def update_prediction(self, pred: str, conf: float):
        self.pred_label.setText(pred)

    @pyqtSlot(float)
    def update_confidence(self, conf: float):
        self.conf_bar.setValue(int(conf * 100))

    @pyqtSlot(str)
    def update_gemini(self, sentence: str):
        self.gemini_label.setText(sentence)

    def speak_current(self):
        from voxsign.ai.speaker import speaker
        text = self.pred_label.text()
        if text and "انتظار" not in text:
            speaker.speak(text, "ar")

    def stop_camera(self):
        self.core.stop()
        self.video_label.setText("La caméra est éteinte")

class VoxSignApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.core = VoxSignCore()
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        self.stacked = QStackedWidget()
        layout.addWidget(self.stacked)

        self.home_page = HomePage(self)
        self.sign_page = SignModePage(self.core, self)

        self.stacked.addWidget(self.home_page)
        self.stacked.addWidget(self.sign_page)
        self.stacked.setCurrentWidget(self.home_page)

    def show_sign_mode(self):
        self.core.start()
        self.stacked.setCurrentWidget(self.sign_page)

    def show_home(self):
        self.core.stop()
        self.stacked.setCurrentWidget(self.home_page)

    def closeEvent(self, event):
        self.core.stop()
        event.accept()

def main():
    Config.validate()
    app = QApplication(sys.argv)
    window = VoxSignApp()
    window.setWindowTitle("VoxSign 🇲🇦")
    window.setGeometry(100, 50, 1500, 1000)
    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()