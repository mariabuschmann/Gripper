#!/usr/bin/env python3
import sys 
import rospy
from robot_srv_pkg.srv import position , positionResponse

def move_robot_request(x, y, z, roll, pitch, yaw):
    rospy.wait_for_service('move_the_robot')
    move = rospy.ServiceProxy('move_the_robot', position)
    respons_1 = move(x, y, z, roll, pitch, yaw)
    print(respons_1)

if __name__ == "__main__":
    x = float(sys.argv[1])
    y = float(sys.argv[2])
    z = float(sys.argv[3])
    roll = float(sys.argv[4])
    pitch = float(sys.argv[5])
    yaw = float(sys.argv[6])
    move_robot_request(x, y, z, roll, pitch, yaw)