from PyQt5.QtWidgets import QWidget, QVBoxLayout, QLabel, QGroupBox, QGridLayout
from PyQt5.QtCore import Qt
import pyqtgraph as pg

class TabMonitor(QWidget):
    def __init__(self):
        super().__init__()

        self.time_data = []
        self.heading_data = []

        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        style_1 = "font-size: 20px; font-weight: bold; color: #2C3E50;"
        style_2 = "font-size: 12px; font-weight: bold; color: #2C3E50;"
        style_3 = "font-size: 12px; font-weight: bold; color: #2C3E50;"
        

        info_box = QGroupBox("Real-time Data")
        info_layout = QGridLayout(info_box)

        info_box_sensor = QGroupBox("Sensor")
        info_layout_sensor = QGridLayout(info_box_sensor)

        info_box_attribute = QGroupBox("Attribute")
        info_layout_attribute = QGridLayout(info_box_attribute)

        self.lbl_thrusters = []
        self.lbl_attribute = []
        self.lbl_cmd = []
        self.lbl_gps = []
        self.lbl_imu = []
        attribute = ["Robot Heading (deg)", "Target Heading (deg)", "Heading Error (deg)", "Mode",
                     "Cmd X (m/s)", "Cmd Y (m/s)", "Cmd Z (rad/s)", "Servo Right (deg)", "Servo Left (deg)",
                     "Error X (m)", "Error Y (m)", "Error Z (deg)", "Current Speed (m/s)"]
        cmd = ["Linear Velocity X (m/s)", "Linear Velocity Y (m/s)", "Angular Velocity Z (rad/s)"]
        gps = ["Latitude", "Longitude", "Altitude", "Satellites"]
        imu_Orientation = ["X (Roll)", "Y (Pitch)", "Z (Yaw)","W (Quaternion)"]
        imu_Angular_velocity = ["X (rad/s)", "Y (rad/s)", "Z (rad/s)"]
        imu_Linear_acceleration = ["X (m/s^2)", "Y (m/s^2)", "Z (m/s^2)"]
    
        for i in range(4):
            lbl_t = QLabel("0.00")
            lbl_t.setStyleSheet(style_1)
            self.lbl_thrusters.append(lbl_t)
            col_idx = i * 2
            info_layout.addWidget(QLabel(f"Thruster Output {i+1}: "), 0, col_idx)
            info_layout.addWidget(lbl_t, 0, col_idx + 1)

        for i in range(3):
            lbl_s = QLabel("0.00")
            lbl_s.setStyleSheet(style_1)
            self.lbl_cmd.append(lbl_s)
            col_idx = i * 2
            info_layout.addWidget(QLabel(f"{cmd[i]}: "), 1, col_idx)
            info_layout.addWidget(lbl_s, 1, col_idx + 1)

        for i in range(4):
            lbl_g = QLabel("0.00")
            lbl_g.setStyleSheet(style_2)
            self.lbl_gps.append(lbl_g)
            col_idx = i * 2
            info_layout_sensor.addWidget(QLabel(f"{gps[i]}: "), 2, col_idx)
            info_layout_sensor.addWidget(lbl_g, 2, col_idx + 1)

        for i in range(4):
            lbl_i = QLabel("0.00")
            lbl_i.setStyleSheet(style_2)
            self.lbl_imu.append(lbl_i)
            col_idx = i * 2
            info_layout_sensor.addWidget(QLabel(f"Orientation {imu_Orientation[i]}: "), 3, col_idx)
            info_layout_sensor.addWidget(self.lbl_imu[i], 3, col_idx + 1)

        for i in range(3):
            lbl_i = QLabel("0.00")
            lbl_i.setStyleSheet(style_2)
            self.lbl_imu.append(lbl_i)
            col_idx = i * 2
            info_layout_sensor.addWidget(QLabel(f"Angular Velocity {imu_Angular_velocity[i]}: "), 4, col_idx)
            info_layout_sensor.addWidget(self.lbl_imu[i+4], 4, col_idx + 1)

        for i in range(3):
            lbl_i = QLabel("0.00")
            lbl_i.setStyleSheet(style_2)
            self.lbl_imu.append(lbl_i)
            col_idx = i * 2
            info_layout_sensor.addWidget(QLabel(f"Linear Acceleration {imu_Linear_acceleration[i]}: "), 5, col_idx)
            info_layout_sensor.addWidget(self.lbl_imu[i+7], 5, col_idx + 1)

        for i in range(4):
            lbl_a = QLabel("0.00")
            lbl_a.setStyleSheet(style_1)
            self.lbl_attribute.append(lbl_a)
            col_idx = i * 2
            info_layout_attribute.addWidget(QLabel(f"{attribute[i]}: "), 6, col_idx)
            info_layout_attribute.addWidget(self.lbl_attribute[i], 6, col_idx + 1)

        for i in range(5):
            lbl_a = QLabel("0.00")
            lbl_a.setStyleSheet(style_1)
            self.lbl_attribute.append(lbl_a)
            col_idx = i * 2
            info_layout_attribute.addWidget(QLabel(f"{attribute[i+4]}: "), 7, col_idx)
            info_layout_attribute.addWidget(self.lbl_attribute[i+4], 7, col_idx + 1)

        for i in range(4):
            lbl_a = QLabel("0.00")
            lbl_a.setStyleSheet(style_1)
            self.lbl_attribute.append(lbl_a)
            col_idx = i * 2
            info_layout_attribute.addWidget(QLabel(f"{attribute[i+9]}: "), 9, col_idx)
            info_layout_attribute.addWidget(self.lbl_attribute[i+9], 9, col_idx + 1)


        layout.addWidget(info_box, stretch=1)
        layout.addWidget(info_box_sensor, stretch=1)
        layout.addWidget(info_box_attribute, stretch=1)

    def update_monitor(self, cmd_vel, gps, imu, attribute, robot_vel):
        for i in range(4):
            self.lbl_thrusters[i].setText(f"{robot_vel[i]:.2f}")

        for i in range(3):
            self.lbl_cmd[i].setText(f"{cmd_vel[i]:.2f}")

        for i in range(4):
            self.lbl_gps[i].setText(f"{gps[i]:.5f}")

        for i in range(10):
            self.lbl_imu[i].setText(f"{imu[i]:.5f}")

        for i in range(13):
            self.lbl_attribute[i].setText(f"{attribute[i]:.2f}")
