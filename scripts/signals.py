from PyQt5.QtCore import QObject, pyqtSignal

class RobotSignals(QObject):
    pid_updated = pyqtSignal(float, float, float, float, float)
    control_state = pyqtSignal(int)
    telemetry_updated = pyqtSignal(float, float)
    monitor_updated = pyqtSignal(object, object, object, object, object)
    calibration_updated = pyqtSignal()
    pid_clear = pyqtSignal()
    attribute_save = pyqtSignal(float, float, float, float, float, float, float)
    file_export = pyqtSignal(str)
    start_robot = pyqtSignal(str)
    stop_robot = pyqtSignal()
    reset_robot = pyqtSignal()