#!/usr/bin/env python3

# =========================
#   IMPORT
# =========================
import rospy
import sys
import rospy
from geometry_msgs.msg import Twist
from std_msgs.msg import Float32
from nav_msgs.msg import Odometry
from std_msgs.msg import Float32MultiArray, Int32MultiArray
from sensor_msgs.msg import NavSatFix, Imu

from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import QObject, pyqtSignal, QTimer

from GUI.main_window import RobotGUI
from PIDAlgorithm import PID
from Logger import RobotLogger
from rosGeneric import GenericListener, GenericPublisher


# =========================
#   ROBOT CONTROLLER
# =========================

class RobotController(QObject):

    telemetry = pyqtSignal(float, float)
    monitor_signal = pyqtSignal(object, object, object, object, object)

    def __init__(self):
        super().__init__()
        self.mode = 0

        # ---------- COMMAND ARRAY ----------
        self.command_array_value = Int32MultiArray()
        self.command_array_value.data = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]

        self.attribute_monitor_value = Float32MultiArray()
        self.attribute_monitor_value.data = [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]

        # ---------- PID ----------
        self.pid = PID(0.0, 0.0, 0.0)
        self.pid.SetPoint = 0.0

        self.feedback = 180.0
        self.control = 0.0
        self.t = 0.0
        self.pid_monitor_value = Float32MultiArray()
        self.pid_monitor_value.data = [0.0, 0.0, 0.0, 0.0, 0.0]
        self.control_state = 0
        self.distance = 0.0 # Initialize distance

        # ---------- ROS ----------
        rospy.init_node('robot_gui_node', anonymous=True)
        self.cmd_pub = rospy.Publisher('/monitor/pid_cmd', Twist, queue_size=10)
        self.attribute_monitor_pub = rospy.Publisher('/monitor/attribute', Float32MultiArray, queue_size=10)
        self.command_pub = rospy.Publisher('/monitor/command_array',Int32MultiArray, queue_size=10)
        self.pid_monitor_pub = rospy.Publisher('/monitor/pid', Float32MultiArray, queue_size=10)

        self.listener = GenericListener()
        topics = [
            ("/camera_angle", Twist),
            ("/robot/thruster_speed_monitor", Float32MultiArray),
            ("/robot/gps", NavSatFix),
            ("/robot/imu", Imu),
            ("/robot/attribute", Float32MultiArray),
            ("/robot/velocity", Float32MultiArray)
        ]
        for topic, msg_type in topics:
            self.listener.subscribe(topic, msg_type)

    # ===== SLOT DARI GUI =====
    def update_pid(self, kp, ki, kd, windup, sample_time):
        self.pid.setKp(kp)
        self.pid.setKi(ki)
        self.pid.setKd(kd)
        self.pid.setWindup(windup)
        self.pid.setSampleTime(sample_time)

        self.pid_monitor_value.data = [float(kp), float(ki), float(kd), float(windup), float(sample_time)]
        rospy.loginfo(f"PID updated → Kp={kp}, Ki={ki}, Kd={kd}, Windup={windup}, SampleTime={sample_time}")

    def update_state(self, state):
        self.control_state = state
        rospy.loginfo(f"State updated → {state}")

    def save_attribute(self, speed_x, speed_y, max_speed_x, max_speed_y, max_speed_yaw, heading_offset, mode):
        self.attribute_monitor_value.data = [
            float(speed_x), 
            float(speed_y), 
            float(max_speed_x), 
            float(max_speed_y), 
            float(max_speed_yaw), 
            float(heading_offset), 
            float(mode)
        ]
        rospy.loginfo(f"Attribute updated → Max Speed X={max_speed_x}, Max Speed Y={max_speed_y}, Max Speed Yaw={max_speed_yaw}, Heading Offset={heading_offset}, Mode={mode}")

    def clear_pid(self):
        self.pid.clear()
        rospy.loginfo("PID cleared")

    # ===== RESET =====
    def reset_robot(self):
        self.t = 0.0
        self.feedback = 180.0
        self.control = 0.0
        self.distance = 0.0
        rospy.loginfo("Robot reset")

    # ===== LOOP KONTROL (10 Hz) =====
    def control_step(self):
        cmd_pub_value = Twist()

        self.command_array_value.data[0] = int(self.control_state)
        
        msg_angle = self.listener.get('/camera_angle')
        msg_thruster_speed_monitor = self.listener.get('/robot/thruster_speed_monitor')
        msg_gps = self.listener.get('/robot/gps')
        msg_imu = self.listener.get('/robot/imu')
        msg_robot_attr = self.listener.get('/robot/attribute')
        msg_robot_vel = self.listener.get('/robot/velocity')

        current_angle_val = 0.0
        if msg_angle is not None:
            current_angle_val = float(msg_angle.angular.z)
        else :
            current_angle_val = 0.0

        if self.control_state == 1:
            self.pid.update(current_angle_val)
            self.control = self.pid.output
            self.t += 0.1

            # PID → cmd_vel
            cmd_pub_value.linear.x = max(min(self.control, 300), -300)
            cmd_pub_value.linear.y = self.pid.PTerm
            cmd_pub_value.linear.z = self.pid.ITerm * self.pid.Ki
            cmd_pub_value.angular.x = self.pid.DTerm * self.pid.Kd
            cmd_pub_value.angular.y = 0.0
            cmd_pub_value.angular.z = 0.0
        
        elif self.control_state == 2:
            self.t = 0.0

        # Publish ke ROS
        self.attribute_monitor_pub.publish(self.attribute_monitor_value)
        self.command_pub.publish(self.command_array_value)
        self.pid_monitor_pub.publish(self.pid_monitor_value)
        self.cmd_pub.publish(cmd_pub_value)

        # ==========================================
        # KIRIM MONITOR
        # ==========================================
        if msg_robot_vel is not None and hasattr(msg_robot_vel, 'data'):
            robot_vel_data = [float(x) for x in msg_robot_vel.data]
        else:
            robot_vel_data = [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]

        if msg_robot_attr is not None and hasattr(msg_robot_attr, 'data'):
            robot_attr_data = [float(x) for x in msg_robot_attr.data]
        else:
            robot_attr_data = [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]

        if msg_thruster_speed_monitor is not None and hasattr(msg_thruster_speed_monitor, 'data'):
            thruster_data = [float(x) for x in msg_thruster_speed_monitor.data]
        else:
            thruster_data = [0.0, 0.0, 0.0, 0.0]
        cmd_data = [float(cmd_pub_value.linear.x), float(cmd_pub_value.linear.y), float(cmd_pub_value.angular.z)]
        
        gps_data = [0.0, 0.0, 0.0, 0.0]
        if msg_gps is not None:
            gps_data = [
                float(msg_gps.latitude),    
                float(msg_gps.longitude),   
                float(msg_gps.altitude),    
                10.0                        
            ]

        imu_data = [0.0] * 10
        if msg_imu is not None:
            imu_data[0] = float(msg_imu.orientation.x)
            imu_data[1] = float(msg_imu.orientation.y)
            imu_data[2] = float(msg_imu.orientation.z)
            imu_data[3] = float(msg_imu.orientation.w)

            imu_data[4] = float(msg_imu.angular_velocity.x)
            imu_data[5] = float(msg_imu.angular_velocity.y)
            imu_data[6] = float(msg_imu.angular_velocity.z)

            imu_data[7] = float(msg_imu.linear_acceleration.x)
            imu_data[8] = float(msg_imu.linear_acceleration.y)
            imu_data[9] = float(msg_imu.linear_acceleration.z)

        self.telemetry.emit(self.t, current_angle_val)

        self.monitor_signal.emit(
            cmd_data,
            gps_data,
            imu_data,
            robot_attr_data,
            robot_vel_data
        )

# =========================
#   MAIN
# =========================
def main():
    app = QApplication(sys.argv)

    gui = RobotGUI()
    robot = RobotController()
    logger = RobotLogger()

    # ---------- CONNECT SIGNAL ----------
    gui.signals.pid_updated.connect(robot.update_pid)
    gui.signals.attribute_save.connect(robot.save_attribute)
    gui.signals.pid_clear.connect(robot.clear_pid)
    gui.signals.control_state.connect(robot.update_state)
    gui.signals.reset_robot.connect(robot.reset_robot)
    gui.signals.file_export.connect(logger.convert_to_csv)
    gui.signals.start_robot.connect(logger.start_recording)
    gui.signals.stop_robot.connect(logger.stop_recording)
    gui.signals.reset_robot.connect(logger.reset_recording)

    robot.telemetry.connect(gui.signals.telemetry_updated)
    robot.monitor_signal.connect(gui.signals.monitor_updated)

    # ---------- TIMER 10 Hz ----------
    timer = QTimer()
    timer.timeout.connect(robot.control_step)
    timer.start(100)  # ms

    gui.show()
    sys.exit(app.exec_())


if __name__ == '__main__':
    main()
