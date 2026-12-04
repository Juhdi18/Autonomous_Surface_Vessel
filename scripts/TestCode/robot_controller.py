#!/usr/bin/env python3
import rospy
from mavros_msgs.msg import State, WaypointList
from mavros_msgs.srv import (CommandBool, SetMode,
                              WaypointPush, CommandLong)
from sensor_msgs.msg import NavSatFix

class RobotController:
    def __init__(self):
        rospy.init_node('robot_controller')
        self.current_state = State()
        self.current_gps   = NavSatFix()

        # Subscribers
        rospy.Subscriber('/mavros/state',
                          State, self.state_cb)
        rospy.Subscriber('/mavros/global_position/global',
                          NavSatFix, self.gps_cb)

        # Service proxies
        rospy.wait_for_service('/mavros/cmd/arming')
        rospy.wait_for_service('/mavros/set_mode')
        self.arm_srv     = rospy.ServiceProxy(
            '/mavros/cmd/arming', CommandBool)
        self.mode_srv    = rospy.ServiceProxy(
            '/mavros/set_mode', SetMode)
        self.wp_push_srv = rospy.ServiceProxy(
            '/mavros/mission/push', WaypointPush)

    def state_cb(self, msg):
        self.current_state = msg

    def gps_cb(self, msg):
        self.current_gps = msg

    def arm(self):
        resp = self.arm_srv(value=True)
        return resp.success

    def set_auto_mode(self):
        resp = self.mode_srv(custom_mode="AUTO")
        return resp.mode_sent

if __name__ == '__main__':
    ctrl = RobotController()
    rospy.spin()