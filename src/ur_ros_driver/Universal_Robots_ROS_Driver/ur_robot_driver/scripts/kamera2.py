#!/usr/bin/env python3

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
#
#
# ---------------------------------------------------------------------
import sys

import rospy
import geometry_msgs.msg as geometry_msgs
from std_msgs.msg import Bool
from tf2_msgs.msg import TFMessage
import geometry_msgs.msg as geometry_msgs
from typing import Any
import torch
import os
import time
import matplotlib
import numpy as np  
import math
from tf.transformations import euler_from_quaternion, quaternion_from_euler
from robot_srv_pkg.srv import position , positionResponse
from geometry_msgs.msg import PoseStamped

import cv2 as cv

from std_msgs.msg import Bool

from help_functions.help_func import *

from icecream import ic

# Compatibility for python2 and python3
if sys.version_info[0] < 3:
    input = raw_input



class CameraDetection:
    """Small trajectory client to test a joint trajectory"""

    def __init__(self, name:str):
        rospy.init_node("camera_detection")

        rospy.Subscriber("/kamera_reached_position", Bool, self.foto_aufnehmen)

        self.pub = rospy.Publisher('/CameraDetection', geometry_msgs.Pose, queue_size=1)

        # load trainierte yolov5 model
        current_dir = os.path.dirname(os.path.abspath(__file__))
        model_path = os.path.join(current_dir, 'best_high_z.pt')
        self.model = torch.hub.load('ultralytics/yolov5','custom', path = model_path)

        print("CameraDetection")
    
    # Client request function um den Roboter zu bewegen
    def move_robot_request(self, x, y, z, roll, pitch, yaw, duration):
        rospy.wait_for_service('move_the_robot')
        move = rospy.ServiceProxy('move_the_robot', position)
        respons_1 = move(x, y, z, roll, pitch, yaw, duration)
        print(respons_1)
        
    # Skalierungsfunktion
    def scal(self, v_c, v_r):
        abs_r = math.sqrt(v_r[0] * v_r[0] + v_r[1] * v_r[1])
        abs_c = math.sqrt(v_c[0] * v_c[0] + v_c[1] * v_c[1])
        scal = abs_r / abs_c
        return scal
        

    def foto_aufnehmen(self,msg):
        if msg.data:
            rospy.sleep(2)
            # erste Aufnahme, x,y Position von dem roten Kreis berechnen
            x1, y1 = scal_func(0)

            # beweg roboter um 5cm von der ersten Kamera-Position, um eine zweite Aufnahme zu machen
            orientation = euler_from_quaternion([0,1,0,0])
            self.move_robot_request(-0.547 - 0.05, -0.233 - 0.05, 0.35, orientation[0], orientation[1], orientation[2], 2)
            
            # zweite Aufnahme nach der 5cm Bewegung und neue x,y Position von dem roten Kreis berechnen
            x2, y2 = scal_func(1)

            # Skalierungsfaktor aus den zwei x,y Positionen berechnen
            scal = self.scal([x2-x1, y2-y1], [-0.05, -0.05])
            print(f"scal: {scal}")
            
            self.detect_pose(scal, x1, y1)

    def detect_pose(self, scal, x, y):
        print("detect pose")

        '''YOLO Detektion'''
        current_dir = os.path.dirname(os.path.abspath(__file__))
        img_path = os.path.join(current_dir, 'aufnahme_kamera1.jpg')

        results = self.model(img_path)
        results.show()
        results.save()

        if (results.pandas().xyxy[0].name == "usbA").any():
            print("results panda")
            usb_middlepoint_bild= np.array(
                [
                    (results.pandas().xyxy[0].xmin + results.pandas().xyxy[0].xmax)/2,
                    (results.pandas().xyxy[0].ymin + results.pandas().xyxy[0].ymax)/2
                ]
            ).T

            print("results.pandas().xyxy[0]")    
            print(results.pandas().xyxy[0])
            print(usb_middlepoint_bild, "usb-punkt")
            
        aufnahme_data =cv.imread(img_path)
        aufnahme_data = cv.cvtColor(aufnahme_data, cv.COLOR_BGR2RGB)

        '''Koordinatentransformation und USB Position in Welt-KS publishen'''

        usb_to_rot_bild = usb_middlepoint_bild[0] - np.array([x,y])
        ic(usb_to_rot_bild)

        usb_to_rot_skaliert = usb_to_rot_bild * scal
        usb_to_rot_base = np.array([usb_to_rot_skaliert[1],usb_to_rot_skaliert[0]])
        ic(usb_to_rot_base)

        rot_base = np.array([-0.549, -0.235])
        ic(rot_base)

        usb_middlepoint_base = usb_to_rot_base + rot_base
        ic(usb_middlepoint_base)

        pose_msg = geometry_msgs.Pose()
        pose_msg.position.x = float(usb_middlepoint_base[0])
        pose_msg.position.y = float(usb_middlepoint_base[1])
        pose_msg.position.z = -0.138    
        pose_msg.orientation.x = 0.0
        pose_msg.orientation.y = 1.0
        pose_msg.orientation.z = 0.0
        pose_msg.orientation.w = 0.0

        self.pub.publish(pose_msg)

        print("detected pose from camera wurde gepublished")

        # else:
        #     print("Camera has no detection")


def main() -> None:

    node = CameraDetection("CameraDetectionNode")
    
    rospy.spin()

if __name__ == "__main__":
    main()
