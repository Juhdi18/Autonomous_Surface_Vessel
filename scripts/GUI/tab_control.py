from PyQt5.QtWidgets import QCheckBox
from PyQt5.QtWidgets import *
import pyqtgraph as pg

class TabControl(QWidget):
    def __init__(self, signals):
        super().__init__()
        self.signals = signals

        self.time_data = []
        self.heading_data = []

        self._build_ui()

    def _build_ui(self):
        main_layout = QHBoxLayout(self)

        # ================= LEFT PANEL =================
        left_panel = QVBoxLayout()

        # ---- File Export ----
        file_box = QGroupBox("File Export")
        file_layout = QVBoxLayout(file_box)

        self.file_edit = QLineEdit("robot_log")
        file_layout.addWidget(QLabel("Enter filename:"))
        file_layout.addWidget(self.file_edit)

        file_export_btns = QPushButton("Export")
        file_export_btns.clicked.connect(self.export_file)
        file_layout.addWidget(file_export_btns)

        left_panel.addWidget(file_box)

        # ---- PID ----
        pid_box = QGroupBox("PID Control")
        pid_layout = QGridLayout(pid_box)

        self.kp = QDoubleSpinBox()
        self.kp.setRange(-1000, 1000)
        self.kp.setValue(6.0)
        self.ki = QDoubleSpinBox()
        self.ki.setRange(-1000, 1000)
        self.ki.setValue(0.0)
        self.kd = QDoubleSpinBox()
        self.kd.setRange(-1000, 1000)
        self.kd.setValue(0.0)
        self.windup = QDoubleSpinBox()
        self.windup.setRange(-1000, 1000)
        self.windup.setValue(20.0)
        self.sample_time = QDoubleSpinBox()
        self.sample_time.setRange(0, 1000)
        self.sample_time.setValue(0.0)

        pid_layout.addWidget(QLabel("Kp"), 0, 0)
        pid_layout.addWidget(self.kp, 0, 1)
        pid_layout.addWidget(QLabel("Ki"), 1, 0)
        pid_layout.addWidget(self.ki, 1, 1)
        pid_layout.addWidget(QLabel("Kd"), 2, 0)
        pid_layout.addWidget(self.kd, 2, 1)
        pid_layout.addWidget(QLabel("Windup"), 3, 0)
        pid_layout.addWidget(self.windup, 3, 1)
        pid_layout.addWidget(QLabel("Sample Time"), 4, 0)
        pid_layout.addWidget(self.sample_time, 4, 1)

        btn_save = QPushButton("Save PID")
        btn_save.clicked.connect(self.save_pid)
        pid_layout.addWidget(btn_save, 5, 0, 1, 2)

        btn_clear = QPushButton("Clear PID")
        btn_clear.clicked.connect(self.clear_pid)
        pid_layout.addWidget(btn_clear, 6, 0, 1, 2)

        left_panel.addWidget(pid_box)

        # ---- Robot Attributes ----
        attr_box = QGroupBox("Robot Attributes")
        attr_layout = QGridLayout(attr_box)

        self.speed_x = QDoubleSpinBox()
        self.speed_x.setRange(0.0, 500.0)
        self.speed_x.setValue(0.0)
        self.speed_y = QDoubleSpinBox()
        self.speed_y.setRange(0.0, 500.0)
        self.speed_y.setValue(0.0)
        self.max_speed_x = QDoubleSpinBox()
        self.max_speed_x.setRange(0.0, 500.0)
        self.max_speed_x.setValue(150.0)
        self.max_speed_y = QDoubleSpinBox()
        self.max_speed_y.setRange(0.0, 500.0)
        self.max_speed_y.setValue(150.0)
        self.max_speed_yaw = QDoubleSpinBox()
        self.max_speed_yaw.setRange(0.0, 200.0)
        self.max_speed_yaw.setValue(150.0)
        self.heading_offset = QDoubleSpinBox()
        self.heading_offset.setRange(-180.0, 180.0)
        self.heading_offset.setValue(0.0)
        self.mode = QComboBox()
        self.mode.addItems(["Manual", "Auto", "Calibrate"])

        attr_layout.addWidget(QLabel("Speed X"), 0, 0)
        attr_layout.addWidget(self.speed_x, 0, 1)
        attr_layout.addWidget(QLabel("Speed Y"), 1, 0)
        attr_layout.addWidget(self.speed_y, 1, 1)
        attr_layout.addWidget(QLabel("Max Speed X"), 2, 0)
        attr_layout.addWidget(self.max_speed_x, 2, 1)
        attr_layout.addWidget(QLabel("Max Speed Y"), 3, 0)
        attr_layout.addWidget(self.max_speed_y, 3, 1)
        attr_layout.addWidget(QLabel("Max Speed Yaw"), 4, 0)
        attr_layout.addWidget(self.max_speed_yaw, 4, 1)
        attr_layout.addWidget(QLabel("Heading Offset"), 5, 0)
        attr_layout.addWidget(self.heading_offset, 5, 1)
        attr_layout.addWidget(QLabel("Control"), 6, 0)
        attr_layout.addWidget(self.mode, 6, 1)

        btn_save_attribute = QPushButton("Save Attribute")
        btn_save_attribute.clicked.connect(self.attribute_save)
        attr_layout.addWidget(btn_save_attribute, 7, 0, 1, 2)

        left_panel.addWidget(attr_box)

        # ---- Robot Control ----
        ctrl_box = QGroupBox("Robot Control")
        ctrl_layout = QGridLayout(ctrl_box)

        btn_start = QPushButton("GO")
        btn_stop = QPushButton("STOP")
        btn_reset = QPushButton("RESET")

        btn_start.clicked.connect(self.start_robot)
        btn_stop.clicked.connect(self.stop_robot)
        btn_reset.clicked.connect(self.reset_robot)

        ctrl_layout.addWidget(btn_start, 0, 0)
        ctrl_layout.addWidget(btn_stop, 0, 1)
        ctrl_layout.addWidget(btn_reset, 0, 2)

        left_panel.addWidget(ctrl_box)
        left_panel.addStretch()

        main_layout.addLayout(left_panel, 1)

        # ================= RIGHT PANEL =================
        right_panel = QVBoxLayout()

        self.plot = pg.PlotWidget(title="Robot Heading")
        self.plot.setLabel('left', 'Heading (deg)')
        self.plot.setLabel('bottom', 'Time (s)')
        self.plot.showGrid(x=True, y=True)

        self.heading_curve = self.plot.plot([], [], pen='y')

        right_panel.addWidget(self.plot)
        main_layout.addLayout(right_panel, 3)

    def update_telemetry(self, time, heading):
        self.time_data.append(time)
        self.heading_data.append(heading)

        # if len(self.time_data) > 200:
        #     self.time_data.pop(0)
        #     self.heading_data.pop(0)

        self.heading_curve.setData(self.time_data, self.heading_data)

    def save_pid(self):
        try:
            kp = float(self.kp.value())
            ki = float(self.ki.value())
            kd = float(self.kd.value())
            windup = float(self.windup.value())
            sample_time = float(self.sample_time.value())
            self.signals.pid_updated.emit(kp, ki, kd, windup, sample_time)
        except ValueError:
            QMessageBox.warning(self, "Error", "PID harus angka")

    def clear_pid(self):
        self.kp.setValue(0.0)
        self.ki.setValue(0.0)
        self.kd.setValue(0.0)
        self.windup.setValue(0.0)
        self.sample_time.setValue(0.0)
        self.signals.pid_clear.emit()
    
    def attribute_save(self):
        try:
            speed_x = float(self.speed_x.value())
            speed_y = float(self.speed_y.value())
            max_speed_x = float(self.max_speed_x.value())
            max_speed_y = float(self.max_speed_y.value())
            max_speed_yaw = float(self.max_speed_yaw.value())
            heading_offset = float(self.heading_offset.value())
            mode = float(self.mode.currentIndex())
            self.signals.attribute_save.emit(speed_x, speed_y, max_speed_x, max_speed_y, max_speed_yaw, heading_offset, mode)
        except ValueError:
            QMessageBox.warning(self, "Error", "Attribute harus angka")

    
    def start_robot(self):
        self.signals.control_state.emit(1)
        self.signals.start_robot.emit(self.file_edit.text())

    def stop_robot(self):
        self.signals.control_state.emit(0)

    def reset_robot(self):
        self.t = 0.0
        self.feedback = 0.0
        self.control = 0.0
        self.time_data.clear()
        self.heading_data.clear()
        self.heading_curve.setData(self.time_data, self.heading_data)
        self.signals.control_state.emit(2)

    def export_file(self):
        try:
            filename = self.file_edit.text()
            self.signals.file_export.emit(filename)
        except ValueError:
            QMessageBox.warning(self, "Error", "Filename harus diisi")


