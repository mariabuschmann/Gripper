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
from tf.transformations import quaternion_from_euler

import cv2 as cv

from std_msgs.msg import Bool

from help_functions.help_func import *

# Compatibility for python2 and python3
if sys.version_info[0] < 3:
    input = raw_input



class CameraDetection:
    """Small trajectory client to test a joint trajectory"""

    def __init__(self, name:str):
        rospy.init_node("camera_detection")

        rospy.Subscriber("/kamera_reached_position", Bool, self.foto_aufnehmen)

        self.pub = rospy.Publisher('/CameraDetection', geometry_msgs.Pose, queue_size=1)

        current_dir = os.path.dirname(os.path.abspath(__file__))
        model_path = os.path.join(current_dir, 'best_high_z.pt')
        self.model = torch.hub.load('ultralytics/yolov5','custom', path = model_path)
        #matplotlib.use('TkAgg')

        print("CameraDetection")

    def foto_aufnehmen(self,msg):
    #def foto_aufnehmen(self):
        if msg.data:
            print("foto aufnehmen")
            #Finde die Anzahl der angeschlossenen Kameras
            num_cameras = 0
            i = 0
            # for i in range(1):
            while num_cameras<=1:# Überprüfe die ersten 1 möglichen Kamera-IDs
                cap = cv.VideoCapture(i)
                if cap.isOpened():
                    num_cameras += 1
                    print(f"camera index: {i}")
                    cap.release()
                i+=1
                

            # Überprüfe, ob eine externe Kamera angeschlossen ist
            if num_cameras == 0:
                print("Keine externe Kamera gefunden.")
                return
            # Öffne die externe Kamera (falls mehrere angeschlossen sind, kann die Kamera-ID entsprechend geändert werden)
            video_capture = cv.VideoCapture(i-1)  # Verwende hier die entsprechende Kamera-ID der externen Kamera
            # Schließe die Kamera kurz, um sie zu initialisieren
            video_capture.release()
            # Warte, um sicherzustellen, dass die Kamera initialisiert wurde
            cv.waitKey(500)
            # Öffne die Kamera erneut, um das Foto aufzunehmen
            video_capture.open(i-1)  # Verwende hier erneut die entsprechende Kamera-ID der externen Kamera

            # für 1080p Aufnahmen
            # video_capture = cv.VideoCapture(0, cv.CAP_DSHOW)
            # video_capture.release()
            # cv.waitKey(500)
            # video_capture.open(0)
            # video_capture.set(cv.CAP_PROP_FRAME_WIDTH, 1920)
            # video_capture.set(cv.CAP_PROP_FRAME_HEIGHT, 1080)

            # Prüfe, ob die Kamera erfolgreich geöffnet wurde
            if not video_capture.isOpened():
                print("Externe Kamera konnte nicht geöffnet werden.")
                return
            
            time.sleep(3)

            # Foto aufnehmen
            ret, frame = video_capture.read()

            if ret:
                # Speichere das aufgenommene Foto
                current_dir = os.path.dirname(os.path.abspath(__file__))
                img_path = os.path.join(current_dir, 'aufnahme.jpg')
                cv.imwrite(img_path, frame)
                print("Foto wurde erfolgreich von der externen Kamera aufgenommen und als 'aufnahme.jpg' gespeichert.")

            # Schließe die Kamera
            video_capture.release()
            print("capture release")
            cv.destroyAllWindows()
            print("destroy")
            self.detect_pose()

    def tf_callback(self,tf_message):
        for transform in tf_message.transforms:
            translation = transform.transform.translation
            self.position = geometry_msgs.Vector3(translation.x-0.1, translation.y-0.1, translation.z-0.1)
        # print(self.position)
        # tf_message.transform.translation

    def detect_pose(self):
        print("detect pose")
        current_dir = os.path.dirname(os.path.abspath(__file__))
        img_path = os.path.join(current_dir, 'aufnahme.jpg')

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
    
        # Skalierungsfaktor der Kamera um pixel in m umzurechnen
        skalierungsfaktor, tcp_bild = autoscale(aufnahme_data)
        #usb_middlepoint_bild = ([404, 184]) # Mittelpunkt des grünen Kreises zum Testen bei 480p

        # Anstamd zwischen USB und TCP in Pixeln bestimmen
        abstand_bild = usb_middlepoint_bild[0] - tcp_bild
        # Abstand skalieren in Pixel/m
        abstand_bild_skaliert = abstand_bild / skalierungsfaktor
        # bilden der Translation durch umwandeln von Bild-KOS zu Base-KOS
        translation = np.array([np.round(abstand_bild_skaliert[1],3), np.round(abstand_bild_skaliert[0],3)])
        # Berechnen der neuen Base-Koordinaten nach Bewegung
        usb_middlepoint_base = np.array([-0.547, -0.233]) + translation
        
        print(translation, usb_middlepoint_base)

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
    #node.foto_aufnehmen()
    #node.detect_pose()
    
    rospy.spin()

if __name__ == "__main__":
    main()



