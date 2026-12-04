from PyQt5.QtWidgets import *
from PyQt5.QtCore import Qt

# pyrefly: ignore [missing-import]
from rviz.librviz_sip import rviz as librviz
import rospkg


class TabVisualization(QWidget):
    def __init__(self, signals):
        super().__init__()
        self.signals = signals

        self.rviz_frame = None

        self._build_ui()

    def _build_ui(self):

        layout = QGridLayout()

        # =====================================================
        # CAMERA VIEW
        # =====================================================
        self.camera1 = QLabel("Camera View")
        self.camera1.setAlignment(Qt.AlignCenter)
        self.camera1.setStyleSheet(
            """
            background-color: black;
            color: white;
            font-size: 20px;
            """
        )

        # =====================================================
        # RVIZ VIEW
        # =====================================================
        self.rviz_frame = self.create_rviz_widget()

        # =====================================================
        # LAYOUT
        # =====================================================
        layout.addWidget(self.camera1, 0, 0, 1, 2)
        layout.addWidget(self.rviz_frame, 1, 0, 1, 2)

        layout.setRowStretch(0, 1)
        layout.setRowStretch(1, 2)

        layout.setColumnStretch(0, 1)
        layout.setColumnStretch(1, 1)

        self.setLayout(layout)

    def create_rviz_widget(self):

        rospack = rospkg.RosPack()

        rviz_config = (
            rospack.get_path("asv_description")
            + "/rviz/default.rviz"
        )

        print("Loading RViz config:")
        print(rviz_config)

        frame = librviz.VisualizationFrame()

        frame.setSplashPath("")
        frame.initialize()

        reader = librviz.YamlConfigReader()
        config = librviz.Config()

        reader.readFile(config, rviz_config)

        frame.load(config)

        frame.setMenuBar(None)
        frame.setStatusBar(None)

        return frame

    def update_calibration(self):
        pass