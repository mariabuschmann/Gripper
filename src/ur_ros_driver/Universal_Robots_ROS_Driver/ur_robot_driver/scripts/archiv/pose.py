import logging
import pprint
import time
import math
import numpy as np
import matplotlib.pyplot as plt
import cv2 as cv
from skimage import data
import matplotlib.pyplot as plt
import cv2 as cv
from skimage.color import rgb2gray
from skimage.feature import hog
from digit_interface.digit import Digit
from digit_interface.digit_handler import DigitHandler
import random

def r_count(x0, y0, x1, y1, x2, y2, x3, y3):
    k1 = (y0-y1)/(x0-x1)
    k2 = (y2-y3)/(x2-x3)
    b1 = y0 - k1 * x0
    b2 = y2 - k2 * x2
    r = abs(b1 - b2) * math.sqrt((k1**2 + 1))/(k1**2 + 1)
    return round(r,2)
    
def canny(gray, k = 7):
    # grö0e des Operator
    kernel = np.ones((k, k), np.uint8)
    # morphologische Operation Erosion+Dilatation

    print(f'the shape from gray is :{gray.shape}')
    gradient = cv.morphologyEx(gray, cv.MORPH_GRADIENT, kernel)
    # noise Filterung
    noise = cv.fastNlMeansDenoising(gradient,h=3, templateWindowSize=1, searchWindowSize=17)
    # weitere Filterung und schwarz weiß Bild Erzeugung durch Thresholds 
    ret2,thrh = cv.threshold(noise,0,255,cv.THRESH_BINARY+cv.THRESH_OTSU) # OTSU bestimmt die Threshild automatisch
    # Canny-Algorithmus um Kanten zu bestimmen
    dst = cv.Canny(thrh, 15, 20, None, 3)
    # gamma = 2
    # lookUpTable = np.empty((1,256), np.uint8)
    # for i in range(256):
    #     lookUpTable[0,i] = np.clip(pow(i / 255.0, gamma) * 255.0, 0, 255)
    # bild = cv.LUT(dst, lookUpTable)

    # bild[bild != 0] = 500
    # bild[bild == 0] = -1000

    return dst, thrh

def rotate(image, angle, center=None, scale=1.0):
    # grab the dimensions of the image
    (h, w) = image.shape[:2]

    # if the center is None, initialize it as the center of
    # the image
    if center is None:
        center = (w // 2, h // 2)

    # perform the rotation
    M = cv.getRotationMatrix2D(center, -angle, scale)
    rotated = cv.warpAffine(image, M, (w, h))

    # return the rotated image
    return rotated


def rotate_bound(image, angle):
    # grab the dimensions of the image and then determine the
    # center
    if angle > 0:
        angle = -(180 - angle)
    (h, w) = image.shape[:2]
    (cX, cY) = (w / 2, h / 2)


    # grab the rotation matrix (applying the negative of the
    # angle to rotate clockwise), then grab the sine and cosine
    # (i.e., the rotation components of the matrix)
    M = cv.getRotationMatrix2D((cX, cY), angle, 1.0)
    cos = np.abs(M[0, 0])
    sin = np.abs(M[0, 1])

    # compute the new bounding dimensions of the image
    nW = int((h * sin) + (w * cos))
    nH = int((h * cos) + (w * sin))

    # adjust the rotation matrix to take into account translation
    M[0, 2] += (nW / 2) - cX
    M[1, 2] += (nH / 2) - cY

    # perform the actual rotation and return the image
    return cv.warpAffine(image, M, (nW, nH))


def get_digit_pose(ccc):
    # filename = '/home/xinyu/ur_ros_driver/src/Universal_Robots_ROS_Driver/ur_robot_driver/scripts/help_functions/digit_left.jpg'
    # f = ['/home/xinyu/Schreibtisch/DIGIT/digit/Frames/USB-A/USB-30-1.jpg']
    # f.append('/home/xinyu/Schreibtisch/DIGIT/digit/Frames/USB-A/USB-90-2.jpg')
    # f.append('/home/xinyu/Schreibtisch/DIGIT/digit/Frames/USB-A/USB-135-2.jpg')
    # filename = f[2]
    # Loads an image
    # src = cv.imread(cv.samples.findFile(filename), cv.IMREAD_GRAYSCALE)
    # Check if image is loaded fine


    # src = cv.cvtColor(src, cv.COLOR_BGR2GRAY)
    dst, ret = canny(ccc, k=7)



    # Copy edges to the images that will display the results in BGR
    # cdst = cv.cvtColor(dst, cv.COLOR_GRAY2BGR)
    cdst = dst
    cdstP = np.copy(cdst)

    lines = cv.HoughLines(dst, 1, np.pi / 180, 150, None, 0, 0)
    winkel = []
    rho = []

    # if lines is not None:
    #     for i in range(0, len(lines)):
    #         rho = lines[i][0][0]
    #         theta = lines[i][0][1]
    #         print(rho,theta)
    #         a = math.cos(theta)
    #         b = math.sin(theta)
    #         x0 = a * rho
    #         y0 = b * rho
    #         pt1 = (int(x0 + 1000*(-b)), int(y0 + 1000*(a)))
    #         pt2 = (int(x0 - 1000*(-b)), int(y0 - 1000*(a)))
    #         print(f'line of theta is {theta} rho is  {rho}')
    #         cv.line(cdst, pt1, pt2, (0,0,255), 10, cv.LINE_AA)


    linesP = cv.HoughLinesP(dst, 1, np.pi / 180, 50, None, 50, 10)
    print(f'&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&{linesP}')

    if linesP is None :
        print('something wrong')
        return None, None, None, None, None, None
    
    delta_t = 0.5
    for i in linesP:
        j = i[0]
        # delta_x = max(j[2], j[3]) - min(j[2], j[3])
        # delta_y = max(j[0], j[1]) - min(j[0], j[1])
        t = math.atan((j[2]-j[0])/(j[3]-j[1])) * 180 / math.pi
        winkel.append(round(t, 2))
    for p,i in enumerate(linesP):
        k = i[0]
        for q, j in enumerate(linesP):
            l = j[0]
            if p > q and abs(winkel[p]-winkel[q]) < delta_t:
                r = r_count(l[0], l[1], l[2], l[3], k[0], k[1], k[2], k[3])
                rho.append(r)
    print(winkel)
    print('-'*30)
    print(rho)

    theta_eps = 0.5
    l = len(winkel)
    w = []
    w_l = []
    for i in range(l):
        t_curr = [winkel[i]]
        for j in range(l):
            if i!=j and abs(winkel[i] - winkel[j]) <= theta_eps:
                t_curr.append(winkel[j])
        w.append(t_curr)
        w_l.append(len(t_curr))
    idx = w_l.index(max(w_l))
    theta_final = sum(w[idx]) / len(w[idx])
                

    #print(f'lineP is : {linesP} with length :{len(linesP)}')
    if linesP is not None:
        for i in range(0, len(linesP)):
            l = linesP[i][0]
            cv.line(cdstP, (l[0], l[1]), (l[2], l[3]), (0,0,255), 3, cv.LINE_AA)
    # cv.line(cdst, (40,40), (200, 300), (0,0,255), 3, cv.LINE_AA)

    # t = 5
    # res = []
    # res_r = []
    # for i, j in enumerate(winkel):
    #     for i2, k in enumerate(winkel):
    #         if abs(j-k) < t and i2 > i:
    #             res.append(round(abs(j-k)/2,1))
    #             res_r.append(round(abs(rho[i2]- rho[i]),1))
    # richtung = res
    # pos = res_r
    #print(pos)

    # fd, hog_image = hog(cv.imread(filename), orientations=10, pixels_per_cell=(12, 12),
    #                     cells_per_block=(2, 2), visualize=True, channel_axis=-1)


    path_symbol = "/home/vincent/ur_ros_driver/src/Universal_Robots_ROS_Driver/ur_robot_driver/scripts/help_functions/template.jpg"
    #path = filename
    # bild_ori = cv.imread(path, cv.IMREAD_GRAYSCALE)
    bild_ori = ccc.copy()
    ret, bild_ori = canny(bild_ori, k = 5)


    template = cv.imread(path_symbol, cv.IMREAD_GRAYSCALE)
    ret, template = canny(template, k = 5)



    gamma = 2
    gamma2 = 2
    lookUpTable = np.empty((1,256), np.uint8)
    lookUpTable2 = np.empty((1,256), np.uint8)
    for i in range(256):
        lookUpTable[0,i] = np.clip(pow(i / 255.0, gamma) * 255.0, 0, 255)
    for i in range(256):
        lookUpTable2[0,i] = np.clip(pow(i / 255.0, gamma2) * 255.0, 0, 255)


    template = cv.LUT(template, lookUpTable)
    bild_ori = cv.LUT(bild_ori, lookUpTable2)
    template = rotate_bound(template, theta_final)
    # template_um = rotate_bound(template, -theta_final)

    bild = bild_ori.copy()
    print(bild.shape)
    mea_image = np.mean(template)
    # bild_mea = np.mean(bild)

    bild2 = np.zeros((bild.shape[0]+ 2* template.shape[0], bild.shape[1] + 2*template.shape[1]))
    # bild2_um = np.zeros((bild.shape[0]+ 2* template_um.shape[0], bild.shape[1] + 2*template_um.shape[1]))
    # print(bild2.shape)
    # bild2_um[template_um.shape[0]:-template_um.shape[0], template_um.shape[1]:-template_um.shape[1]] = bild_ori


    template[template == 0] = mea_image
    # template_um[template_um == 0] = mea_image

    template = np.uint8(template)
    # template_um = np.uint8(template_um)

    
    # cv.imshow('mask',template)
    # cv.imshow('mask2',template_um)
    template = template #cv.resize(image, (90,190), interpolation = cv.INTER_AREA)
    #print(resized.shape)
    w, h = template.shape[::-1]
    methods = ['cv.TM_CCOEFF', 'cv.TM_CCOEFF_NORMED', 'cv.TM_CCORR',
    'cv.TM_CCORR_NORMED', 'cv.TM_SQDIFF', 'cv.TM_SQDIFF_NORMED']

    # for meth in methods:
    meth = methods[0]
    img2 = bild2.copy()
    # img2_um = bild2_um.copy()
    method = eval(meth)
    # Apply template Matching
    img2 = np.uint8(img2)
    # img2_um = np.uint8(img2_um)
    res = cv.matchTemplate(img2,template,method)
    # res_um = cv.matchTemplate(img2_um,template_um,method)

    min_val, max_val, min_loc, max_loc = cv.minMaxLoc(res)
    # min_val_um, max_val_um, min_loc_um, max_loc_um = cv.minMaxLoc(res_um)

    # If the method is TM_SQDIFF or TM_SQDIFF_NORMED, take minimum
    # if method in [cv.TM_SQDIFF, cv.TM_SQDIFF_NORMED]:
    #     top_left = min_loc
    # else:
    #     top_left = max_loc
    if  theta_final < 0:
        print(f'direction wird angepasst++++++++++++++++++++++++++++++++++')
        theta_return = 180 + theta_final
        x = max_loc[1] - template.shape[1]
        y = max_loc[0] - template.shape[0]
    else:
        print("direction is ok_________________________________________________")
        theta_return = theta_final
        x = max_loc[1] - template.shape[1]
        y = max_loc[0] - template.shape[0]
    #bottom_right = (top_left[0] + w, top_left[1] + h)
    print(f'__________________linke SENSOR :     the max location is :{[x,y]} with the direction : {theta_final}')
    print(ccc.shape)
    print(template.shape)

    #cv.rectangle(img2,top_left, bottom_right, 255, 2)




    return x, y, theta_return, res, [res, img2, template, cdstP], winkel
