#!/usr/bin/env python

# -- BEGIN LICENSE BLOCK ----------------------------------------------
# Copyright 2021 FZI Forschungszentrum Informatik
# Created on behalf of Universal Robots A/S
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
# -- END LICENSE BLOCK ------------------------------------------------
#
# ---------------------------------------------------------------------
# !\file
#
# \author  Felix Exner mauch@fzi.de
# \date    2021-08-05
# abc
#
# ---------------------------------------------------------------------
import sys
from weiss_gripper_ieg76.srv import gripper, gripperResponse
import rospy
import geometry_msgs.msg as geometry_msgs
from tf2_msgs.msg import TFMessage
from std_msgs.msg import Bool
import math
import numpy as np
from tf.transformations import euler_from_quaternion, quaternion_from_euler

from robot_srv_pkg.srv import position , positionResponse
from msg_pkg.msg import digit_msg
from icecream import ic


def anpassung(pitch):
    y_kor = 0.0227 * (math.sin(pitch))        #0.0105, 0.0227
    z_kor = 0.0227 - math.cos(pitch)*0.0227
    return y_kor, z_kor



class Roboter:

    def __init__(self):
        rospy.init_node("roboter")

        self.kamera_reached_pos_pub = rospy.Publisher("/kamera_reached_position", Bool, queue_size=1)
        rospy.Subscriber('/CameraDetection', geometry_msgs.Pose, self.usb_move_no_digit_info)
        
        self.digit_pub = rospy.Publisher('statusGripper_topic', Bool, queue_size=1)

        
        rospy.Subscriber('pose2d_digit', digit_msg, self.usb_move_with_digit_info)
        self.gripper_zu = 53.5

    def move_robot_request(self, x, y, z, roll, pitch, yaw, duration):
        rospy.wait_for_service('move_the_robot')
        move = rospy.ServiceProxy('move_the_robot', position)
        respons_1 = move(x, y, z, roll, pitch, yaw, duration)
        print(respons_1)

    def gripper_client(self, position, force, relativ):
        rospy.wait_for_service('gripper_srv')
        try:
            gripper_set = rospy.ServiceProxy('gripper_srv', gripper)
            resp1 = gripper_set(position, force, relativ)
            return resp1
        except rospy.ServiceException as e:
            print("Service call failed: %s"%e)

    '''beweg die Kamera zu der Aufnahme Position'''
    def kamera_trajectory(self):

        euler = euler_from_quaternion([0,1,0,0])

        # TCP auf Höhe für Kameradetektion
        self.move_robot_request(-0.547, -0.233, 0.35, euler[0], euler[1], euler[2], 3.0)
        
        # open the gripper
        self.gripper_client(80.0 , 100, False)

    '''alle Bewegungen vor der DIGIT-Detektion'''
    def usb_move_no_digit_info(self,msg):

        euler = euler_from_quaternion([0,1,0,0])

        # move gripper to usb
        self.move_robot_request(msg.position.x - 0.005, msg.position.y, msg.position.z,
                                euler[0], euler[1], euler[2], 
                                5.0)
        
        # usb greifen
        self.gripper_client(62 , 100, False)

        # hochfahren
        self.move_robot_request(msg.position.x, msg.position.y - 0.1, 0.1,
                                euler[0], euler[1], euler[2], 
                                3.0)
        
        # usb auf die Halterung ablegen
        self.move_robot_request(-0.561, -0.306, -0.05,
                                euler[0], euler[1], euler[2], 
                                3.0)
        
        # greifer aufmachen und usb rutscht in die Halterung rein
        self.gripper_client(85.0, 100, False)

        # hochfahren
        self.move_robot_request(-0.561, -0.375, 0.15,
                                euler[0], euler[1], euler[2], 
                                2.0)
        
        # den Greifer um die x-Achse 90Grad drehen und die USB Halterung annaehern
        self.move_robot_request(-0.563, -0.376, 0.055,
                                math.pi*1.48, 0, math.pi, 
                                5.0)
        
        # zu usb fahren
        self.move_robot_request(-0.563, -0.426, 0.045,
                                math.pi*1.48, 0, math.pi, 
                                2.0)
        
        # usb greifen
        self.gripper_client(self.gripper_zu, 100, False)

        rospy.sleep(5)

        # ROS Message schicken an Digit_Node, dass die Digit_Sensoren anfangen zu arbeiten muessen
        self.digit_pub.publish(Bool(True))
         
    '''Bewegungen anhand der DIGIT Informationen'''
    def usb_move_with_digit_info(self,msg):
        # success means DIGIT Detektion erfolgreich, usb kann mit dem Roboter in die Buchse eingesteckt werden
        if (msg.success == True):
            # True means das USB Stick muss um 180 Grad gedreht werden
            if (msg.flipflop == False):

                self.gripper_client(self.gripper_zu, 100, False)

                # weg von der USB Halterung
                self.move_robot_request(-0.565, -0.425, 0.10,
                                    math.pi*1.48, 0, math.pi, 
                                    2.0)
                self.move_robot_request(-0.565, -0.350, 0.20,
                                    math.pi*1.48, 0, math.pi, 
                                    2.0)
                
                # Minus90 Grad Drehung um die TCP X-Achse, Greifer zeigt dann nach unten
                self.move_robot_request(-0.565, -0.350, 0.20,
                                    math.pi, 0, math.pi, 
                                    5.0)
                
                # # Minus90 Grad Drehung um die TCP Z-Achse
                # self.move_robot_request(-0.338, -0.250, 0.03,
                #                     math.pi, 0, math.pi*1.5, 
                #                     10.0)
                
                # # # usbHub anfahren
                # # self.move_robot_request(-0.338, -0.330, 0.03,
                # #                     math.pi, 0, math.pi*1.5, 
                # #                     10.0)
                
                # # Plus90 Grad Drehung um die TCP Z-Achse
                self.move_robot_request(-0.333, -0.250, 0.03,
                                    math.pi, 0, math.pi*0.5, 
                                    5.0)
                ic(msg)
                y_kor, z_kor = anpassung(msg.pitch)
                ic(y_kor, z_kor)
                # usbHub anfahren            
                self.move_robot_request(-0.333, -0.30, 0.03455 - msg.z + z_kor,
                                    math.pi, 0.0-msg.pitch, math.pi*0.5, 
                                    2.0)
                ic("usbHub anfahren fertig")

                # usb eingesteckt
                y_var = -0.355+y_kor
                if -0.345+y_kor < -0.35:
                    y_var = -0.35
                self.move_robot_request(-0.333, y_var, 0.03455 - msg.z + z_kor,
                                    math.pi, 0.0 - msg.pitch, math.pi*0.5, 
                                    5.0)
                
            else:
                # usb loslassen
                self.gripper_client(57.0, 50, False)

                # # weg von usb
                # self.move_robot_request(-0.565, -0.325, 0.05,
                #                     math.pi*1.48, 0, math.pi, 
                #                     10.0)
                
                # # greifer 180Grad drehen um die TCP Z-Achse 
                # self.move_robot_request(-0.565, -0.325, 0.05,
                #                     math.pi*1.48, 0, 0, 
                #                     5.0)
        else:
            self.gripper_client(54.5, 60, False)
            rospy.sleep(3)
            self.gripper_client(53.2, 100, False)

            self.digit_pub.publish(Bool(True))



if __name__ == "__main__":
    node = Roboter()

    node.kamera_trajectory()
    node.kamera_reached_pos_pub.publish(Bool(True))

    rospy.spin()

 
