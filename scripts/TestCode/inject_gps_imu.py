#!/usr/bin/env python3
import rospy
from sensor_msgs.msg import NavSatFix, Imu

# Publisher ke topik MAVROS
gps_pub  = None
imu_pub  = None

def gps_callback(data):
    """Forward GPS sensor fisik ke plugin Fake GPS MAVROS"""
    fix = NavSatFix()
    fix.header    = data.header
    fix.header.stamp = rospy.Time.now() # Gunakan waktu ROS saat ini agar tidak dianggap data usang
    fix.latitude  = data.latitude
    fix.longitude = data.longitude
    fix.altitude  = data.altitude
    fix.status    = data.status
    fix.position_covariance = data.position_covariance
    fix.position_covariance_type = data.position_covariance_type
    gps_pub.publish(fix)

def imu_callback(data):
    """Forward IMU sensor ke MAVROS"""
    # Pastikan timestamp selalu diperbarui agar EKF ArduPilot tidak menolak data
    data.header.stamp = rospy.Time.now()
    imu_pub.publish(data)

def main():
    global gps_pub, imu_pub
    rospy.init_node('sensor_bridge', anonymous=True)

    # Subscribe dari sensor hardware asli Anda
    rospy.Subscriber('/gps/fix', NavSatFix, gps_callback)
    rospy.Subscriber('/imu/data', Imu, imu_callback)

    # UBAH DISINI: Publish ke plugin fake_gps agar diterjemahkan jadi HIL_GPS ke SITL
    gps_pub = rospy.Publisher(
        '/mavros/mocap/fake_gps/fix',
        NavSatFix, queue_size=10)
        
    imu_pub = rospy.Publisher(
        '/mavros/imu/data_raw',
        Imu, queue_size=10)

    rospy.spin()

if __name__ == '__main__':
    main()