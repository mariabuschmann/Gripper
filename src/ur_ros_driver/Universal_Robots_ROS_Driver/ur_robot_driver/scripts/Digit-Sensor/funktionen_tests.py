import logging
import pprint
import time
import matplotlib.pyplot as plt
from skimage.color import rgb2gray
from skimage import data, exposure
from skimage.feature import corner_harris, corner_subpix, corner_peaks, hog
from skimage.transform import warp, AffineTransform
from skimage.draw import ellipse
import skimage
import cv2
import numpy as np
import random as rng

# Funktionen
from digit_interface.digit import Digit
from digit_interface.digit_handler import DigitHandler

# Print a list of connected DIGIT's
digits = DigitHandler.list_digits()
#get the serial of the connected digit
serial = (digits[0]).get('serial')
# Connect to a Digit device with serial number
digit = Digit(serial)
digit.connect()
# Change DIGIT resolution to QVGA
qvga_res = Digit.STREAMS["QVGA"]
digit.set_resolution(qvga_res)
# # Change DIGIT FPS to 30fps
fps_30 = Digit.STREAMS["QVGA"]["fps"]["30fps"]
digit.set_fps(fps_30)
# Maximum value for all channels is 15
digit.set_intensity(15)

#
#
# Fix

def fix_frame():
    # min=15, max=45
    for i in range(30): 
        data = digit.get_frame()
    data = data[:,:,::-1]
    return data

# Daten normalisieren auf 0-255
def NormalizeData(data):
    return (data - np.min(data)) / (np.max(data) - np.min(data))*255

# Konturen zeichnen
def konturen(data):
    # Find contours
    contours, hierarchy = cv2.findContours(data, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
    # Draw contours
    drawing = np.zeros((data.shape[0], data.shape[1], 3), dtype=np.uint8)
    for i in range(len(contours)):
        cv2.drawContours(drawing, contours, i, (255,0,0), 2, cv2.LINE_8, hierarchy, 0)
    # Show in a window
    cv2.imshow('Contours', drawing)
    cv2.waitKey(0)
    return contours


# Matrizen iniatilisieren
data = np.zeros((320,240,3), dtype=np.uint8)
# gray = np.zeros((4,320,240), dtype=np.uint8)

digit.show_view()
# for i in range(2,9):
#     digit.show_view()
#     data = digit.get_frame()
#     cv2.imwrite(f"/home/vincent/digit/vincent/Frames/00{i}.jpg", data)

# # Bilder lesen
# data[0] = cv2.imread("/home/vincent/digit/vincent/002.jpg")
# data[1] = cv2.imread("/home/vincent/digit/vincent/001.jpg")

# # Grau
# gray[0] = cv2.cvtColor(data[0], cv2.COLOR_BGR2GRAY)
# gray[1] = cv2.cvtColor(data[1], cv2.COLOR_BGR2GRAY)

# # Grau skalieren auf [0,255]
# gray[2]= NormalizeData(gray[0])
# gray[3]= NormalizeData(gray[1])

# # Operator
# kernel = np.ones((5, 5), np.uint8)
# Dilatation, Erosion
# test_dilatation = cv2.dilate(gray[3], kernel, iterations=1)
# test_erosion = cv2.erode(gray[3], kernel, iterations=1)
# gradient = cv2.morphologyEx(gray[3], cv2.MORPH_GRADIENT, kernel)


# median = np.median(gray[1]).astype(dtype=np.uint8)   
# test = gray[1] - ((np.ones((320,240))*median).astype(dtype=np.uint8))
# test2 = gray[1]- (5*gray[0] + ((np.ones((320,240))*median).astype(dtype=np.uint8)))

# test = NormalizeData(gray[1].astype(dtype=np.int16)-gray[0].astype(dtype=np.int16)).astype(dtype=np.uint8)
# blur = cv2.medianBlur(test,5)
# test2 = cv2.Canny(test, 110,150)

# gray_inv= cv2.bitwise_not(gray[0])
# test = cv2.subtract(gray[1],gray_inv)
# test_inv = cv2.bitwise_not(cv2.GaussianBlur(test,(5,5),0))

#test2 =cv2.Canny(test, 12,17)

# Threshold
# ref, test2 = cv2.threshold(gradient,18,255,cv2.THRESH_BINARY)
# testabc = cv2.adaptiveThreshold(gradient,255,cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY,11,2)
# test3 = cv2.bitwise_not(testabc)
# test4 = cv2.adaptiveThreshold(gradient,255,cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY,11,2)

# Otsu's Binarization 
# ret2,test3 = cv2.threshold(test,1,255,cv2.THRESH_BINARY+cv2.THRESH_OTSU)
# blur = cv2.GaussianBlur(test,(7,7),0)
# ret3,test4 = cv2.threshold(test,0,255,cv2.THRESH_BINARY+cv2.THRESH_OTSU)

# contours, hierarchy = cv2.findContours(test2, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
# cv2.drawContours(test2, contours, -1, (0,255,0), 3)
#cv2.imshow('Contours', test2)

#harris corner
# coords = corner_peaks(corner_harris(gray[1]), min_distance=10)
# coords_subpix = corner_subpix(gray[1], coords, window_size=13)
# # Plots
# fig, ax = plt.subplots()
# ax.imshow(gray[1], interpolation='nearest', cmap=plt.cm.gray)
# ax.plot(coords[:, 1], coords[:, 0], '.b', markersize=3)
# ax.plot(coords_subpix[:, 1], coords_subpix[:, 0], '+r', markersize=15)
# plt.show()

# hog
# fd, hog_image = hog(test2, orientations=8, pixels_per_cell=(4, 4), cells_per_block=(1, 1), visualize=True)
# Rescale histogram for better display
# hog_image = exposure.rescale_intensity(hog_image, in_range=(0, 10))

# titles = ['Leeres Bild','Objekt', 'Leer Skaliert','Objekt Skaliert','Erosion + Dilatation','Test','Test_inv', 'hog','Test2','Test3','Test4']
# images = [gray[0], gray[1], gray[2], gray[3], gradient, test, test_inv, hog_image,test2, test3, test4]
# for i in range(len(titles)):
#     # [0,255]
#     plt.subplot(1,len(titles),i+1),plt.imshow(images[i],'gray')#, vmin=0,vmax=255)
#     # direkt skaliert
#     #plt.subplot(1,len(titles),i+1),plt.imshow(images[i],'gray')
#     plt.title(titles[i])
#     plt.xticks([]),plt.yticks([])
# plt.show()

# contours = konturen(test2)
# approx = cv2.approxPolyDP(contours,0.1*cv2.arcLength(contours,True),True)
# print(approx)