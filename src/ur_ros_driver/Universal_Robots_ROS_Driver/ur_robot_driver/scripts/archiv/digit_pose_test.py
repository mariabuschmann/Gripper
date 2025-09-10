#!/usr/bin/env python3
import rospy
from std_msgs.msg import Bool
# from geometry_msgs.msg import Pose2D
import cv2
import time
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from skimage.color import rgb2gray
from skimage.feature import match_template
from skimage.feature import hog
import cv2 as cv
import numpy as np
import os
import math
from PIL import Image

from digit_interface.digit import Digit
from digit_interface.digit_handler import DigitHandler

from help_functions.position_direction import *
#from msg_pkg.msg import digit_msg




class GetDigitPose:
    def __init__(self):

        self.start_digit()


        
    
    def start_digit(self):
        # Print a list of connected DIGIT's

        # Connect to a Digit device with serial number
        digit_l = Digit("D20674", "left")
        digit_r = Digit("D20680", "right")

        digit_l.connect()
        digit_r.connect()
        
        # Change DIGIT resolution to QVGA
        
        qvga_res = Digit.STREAMS["QVGA"]
        digit_l.set_resolution(qvga_res)
        digit_r.set_resolution(qvga_res)
        
        # # Change DIGIT FPS to 30fps
        fps_30 = Digit.STREAMS["QVGA"]["fps"]["30fps"]
        digit_l.set_fps(fps_30)
        digit_r.set_fps(fps_30)
        # Maximum value for all channels is 15
        digit_l.set_intensity(15)
        digit_r.set_intensity(15)
        start_time = time.time()
        list_l = []
        list_r = []
        digit_l.show_view()
        digit_r.show_view()
        
        while time.time()-start_time <= 2.0:
            list_l.append( digit_l.get_frame() )
            list_r.append( digit_r.get_frame() )
        # index = len(list_l)
        # while time.time()-start_time <= 5.0:
        #     list_l.append( digit_l.get_diff(list_l[-1]) )
        #     list_r.append( digit_r.get_diff(list_r[-1]) )
        # print(len(list_l))
        self.frame_l = list_l[-1]
        self.frame_r = list_r[-1]
        image = Image.fromarray(self.frame_l)
        directory = os.path.dirname(os.path.abspath(__file__))
        image_path = os.path.join(directory, 'digit_left.jpg')
        image.save(image_path)
        cv2.imshow('right10', list_l[9])
        cv2.imshow('right25', list_l[24])
        cv2.imshow('right30', list_r[29])
        cv2.imshow('right80', list_r[4])
        cv2.waitKey(0)
        cv2.destroyAllWindows()
        # mittel = np.zeros(list_l[-1].shape)
        # for i in range(index, index + 60):
        #     mittel += list_l[i]
            
        # mittel = mittel / 60
            
        # print(mittel)
        # mittel = mittel.astype(np.uint8)
        # print(mittel)
        # print(mittel.shape)
        # cv2.imshow('mittel', mittel)
        # cv2.waitKey(0)
        # cv2.destroyAllWindows(mittel)
        # digit_l.show_view()
        # digit_r.show_view(self.frame_r)
        # cv2.imshow('right25', list_r[24])
        # cv2.waitKey(0)
        # cv2.destroyAllWindows()

        return 
        
    def find_symbol_frame(self, frame1, frame2):
        frame_symbol = 1
        frame = 2
        flip = False
        
        return frame_symbol, frame, flip
    
    


    def gripper_callback(self):
        frame_symbol, frame, flip = self.find_symbol_frame(self.frame_l, self.frame_r)
        x, y, theta1 = get_digit_pose(frame_symbol)
        theta2 = get_digit_pose(frame)
        theta = (theta1 - theta2) / 2
        print(theta)
        print(x)
        print(y)

if __name__ == '__main__':
    try:
        node = GetDigitPose()

    except rospy.ROSInterruptException:
        pass