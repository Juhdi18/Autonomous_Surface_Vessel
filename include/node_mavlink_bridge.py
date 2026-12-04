#!/usr/bin/env python3

import rospy
import time
import threading
from sensor_msgs.msg import Imu, NavSatFix
from pymavlink import mavutil

class ROSToMavlinkBridge:
    def __init__(self):
        rospy.init_node('ros_to_mavlink_bridge', anonymous=True)
        
        # 1. Buka koneksi UDP (Berpasangan secara lokal dengan MAVROS)
        rospy.loginfo("Membuka koneksi UDP MAVLink...")
        self.mav_link = mavutil.mavlink_connection('udpin:127.0.0.1:14557', source_system=1, source_component=1)
        # Catatan: Kita ganti ke udpin 14557 agar serasi dengan target remote MAVROS
        
        self.home_set = False
        self.gps_counter = 0
        self.is_armed = False  
        
        # Subscriber Topik ROS
        rospy.Subscriber('/gps/fix', NavSatFix, self.gps_callback)
        rospy.Subscriber('/imu/data', Imu, self.imu_callback)
        
        # Timer untuk Mengirim Heartbeat (1 Hz)
        self.heartbeat_timer = rospy.Timer(rospy.Duration(1.0), self.send_heartbeat)
        
        # 2. SELESAIKAN PENYUMBATAN: Buat Thread khusus untuk mendengarkan QGC
        self.listen_thread = threading.Thread(target=self.continuous_listener)
        self.listen_thread.daemon = True
        self.listen_thread.start()
        
        rospy.loginfo("MAVLink Bridge V4 (Threaded Listener) Aktif.")

    def send_heartbeat(self, event):
        base_mode = mavutil.mavlink.MAV_MODE_FLAG_CUSTOM_MODE_ENABLED
        if self.is_armed:
            base_mode |= mavutil.mavlink.MAV_MODE_FLAG_SAFETY_ARMED
        
        self.mav_link.mav.heartbeat_send(
            mavutil.mavlink.MAV_TYPE_GROUND_ROVER, 
            mavutil.mavlink.MAV_AUTOPILOT_GENERIC,  
            base_mode, 
            0, 
            mavutil.mavlink.MAV_STATE_STANDBY if not self.is_armed else mavutil.mavlink.MAV_STATE_ACTIVE
        )

    def continuous_listener(self):
        """ Thread ini berjalan terus menerus di background untuk menangkap data masuk """
        rospy.loginfo("Thread Listener QGC dimulai...")
        while not rospy.is_shutdown():
            try:
                # Menunggu pesan masuk dari MAVROS/QGC
                msg = self.mav_link.recv_match(blocking=True, timeout=0.5)
                if msg is not None:
                    if msg.get_type() == 'COMMAND_LONG':
                        if msg.command == mavutil.mavlink.MAV_CMD_COMPONENT_ARM_DISARM:
                            arm_request = msg.param1
                            
                            if arm_request == 1.0:
                                self.is_armed = True
                                rospy.loginfo("======== VEHICLE ARMED ========")
                            else:
                                self.is_armed = False
                                rospy.loginfo("======== VEHICLE DISARMED ========")
                            
                            # Kirim ACK (Konfirmasi Sukses)
                            self.mav_link.mav.command_ack_send(
                                mavutil.mavlink.MAV_CMD_COMPONENT_ARM_DISARM,
                                mavutil.mavlink.MAV_RESULT_ACCEPTED
                            )
                            rospy.loginfo("ACK Terkirim ke QGC!")
            except Exception as e:
                rospy.logerr(f"Error di Listener Thread: {e}")
            time.sleep(0.01)

    def gps_callback(self, msg):
        lat_int = int(msg.latitude * 1e7)
        lon_int = int(msg.longitude * 1e7)
        alt_mm = int(msg.altitude * 1000) if not float('nan') else 0
        
        # Kirim data ke alamat MAVROS (127.0.0.1:14540)
        self.mav_link.mav.gps_raw_int_send(
            int(time.time() * 1e6), 3, lat_int, lon_int, alt_mm, 65535, 65535, 0, 0, 10                     
        )
        
        self.gps_counter += 1
        if not self.home_set and self.gps_counter > 5:
            self.mav_link.mav.home_position_send(
                lat_int, lon_int, alt_mm, 0, 0, 0, [1, 0, 0, 0], 0, 0, 0
            )
            self.home_set = True

    def imu_callback(self, msg):
        self.mav_link.mav.hil_sensor_send(
            int(time.time() * 1e6),             
            msg.linear_acceleration.x, msg.linear_acceleration.y, msg.linear_acceleration.z,         
            msg.angular_velocity.x, msg.angular_velocity.y, msg.angular_velocity.z,            
            0, 0, 0, 0, 0, 0, 0, 0                             
        )

if __name__ == '__main__':
    try:
        bridge = ROSToMavlinkBridge()
        rospy.spin()
    except rospy.ROSInterruptException:
        pass