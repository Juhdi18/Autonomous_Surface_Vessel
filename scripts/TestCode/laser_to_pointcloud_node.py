#!/usr/bin/env python3
import rospy
from sensor_msgs.msg import LaserScan, PointCloud2
import laser_geometry.laser_geometry as lg

rospy.init_node('laser_to_pointcloud_node')
lp = lg.LaserProjection()
pub = rospy.Publisher('/filtered_cloud', PointCloud2, queue_size=1)

def callback(scan):
    cloud = lp.projectLaser(scan)
    pub.publish(cloud)

rospy.Subscriber('/scan_filtered', LaserScan, callback)
rospy.spin()
