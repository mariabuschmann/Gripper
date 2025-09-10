import numpy as np 
import math


def autoscale(index_usb):
    theta = math.pi
    scal = 2500
    trans_x = 0
    trans_y = 0
    # rotation = [[math.cos(theta), math.sin(theta)], [-math.sin(theta), math.cos(theta)]]
    base_x = index_usb[0] / 640 * scal + trans_x
    base_y = index_usb[1] / 480 * scal + trans_y
    
    return [base_y, base_x]
    
    
    
