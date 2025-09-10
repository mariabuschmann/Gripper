import numpy as np
import matplotlib.pyplot as plt
import cv2 as cv
from skimage import data
from skimage.feature import match_template
def mapping(bild, template):
    x_t, y_t = template.shape
    x_b, y_b = bild.shape
    cor = [0,0]
    res = np.zeros((x_b-x_t, y_b-y_t))
    for i in range(x_b-x_t):
        for j in range(y_b-y_t):
            s = bild[i:i+x_t,j:j+y_t] * template
            #print(s.shape)
            res[i,j] = np.sum(s)
    maxi = np.max(res)
    x, y = np.where(res == maxi)
    cor[0] = x[0]
    cor[1] = y[0]
    print(x,y,cor)
    return res , cor
    # print(x_t,y_t)
    # print(x_b,y_b)
    # print(res.shape)
    return res, cor

def canny(gray):
    # grö0e des Operators
    kernel = np.ones((7, 7), np.uint8)
    # morphologische Operation Erosion+Dilatation
    gradient = cv.morphologyEx(gray, cv.MORPH_GRADIENT, kernel)
    # noise Filterung
    noise = cv.fastNlMeansDenoising(gradient,h=3, templateWindowSize=10, searchWindowSize=30)
    # weitere Filterung und schwarz weiß Bild Erzeugung durch Thresholds 
    ret2,thrh = cv.threshold(noise,0,255,cv.THRESH_BINARY+cv.THRESH_OTSU) # OTSU bestimmt die Threshild automatisch
    # Canny-Algorithmus um Kanten zu bestimmen
    dst = cv.Canny(thrh, 15, 20, None, 3)
    return thrh,dst

def rotate(image, angle, center=None, scale=1.0):
    # grab the dimensions of the image
    (h, w) = image.shape[:2]

    # if the center is None, initialize it as the center of
    # the image
    if center is None:
        center = (w // 2, h // 2)

    # perform the rotation
    M = cv.getRotationMatrix2D(center, angle, scale)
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
    M = cv.getRotationMatrix2D((cX, cY), -angle, 1.0)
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

path_symbol = '/home/xinyu/ur_ros_driver/src/Universal_Robots_ROS_Driver/ur_robot_driver/scripts/help_functions/template.jpg'
path = '/home/xinyu/ur_ros_driver/src/Universal_Robots_ROS_Driver/ur_robot_driver/scripts/help_functions/digit_left.jpg'
bild_ori = cv.imread(path, cv.IMREAD_GRAYSCALE)
bild_ori, _ = canny(bild_ori)
assert bild_ori is not None, "file could not be read, check with os.path.exists()"

template = cv.imread(path_symbol, cv.IMREAD_GRAYSCALE)
template, _ = canny(template)
assert template is not None, "file could not be read, check with os.path.exists()"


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
template = rotate_bound(template, -25)

bild = bild_ori.copy()
#print(bild.shape)
mea_image = np.mean(template)
bild_mea = np.mean(bild)

bild2 = np.zeros((bild.shape[0]+ 2* template.shape[0], bild.shape[1] + 2*template.shape[1]))
#print(bild2.shape)
bild2[template.shape[0]:-template.shape[0], template.shape[1]:-template.shape[1]] = bild_ori

template[template != 0] = 500
template[template == 0] = -1000


template = np.uint8(template)
cv.imshow('mask',template)
template = template #cv.resize(image, (90,190), interpolation = cv.INTER_AREA)
#print(resized.shape)
w, h = template.shape[::-1]
#methods = ['cv.TM_CCOEFF', 'cv.TM_CCOEFF_NORMED', 'cv.TM_CCORR',
# 'cv.TM_CCORR_NORMED', 'cv.TM_SQDIFF', 'cv.TM_SQDIFF_NORMED']


img2 = bild2.copy()

# Apply template Matching
#img2 = np.uint8(img2)
#res = cv.matchTemplate(img2,template,metho)
res, top_left = mapping(img2, template)
print(top_left)
bottom_right = (top_left[0] + w, top_left[1] + h)
cv.rectangle(img2, top_left, bottom_right, 255, 2)
plt.subplot(121),plt.imshow(res,cmap = 'gray'),plt.plot(top_left,marker = 'x', markersize = 10)
plt.title('Matching Result'), plt.xticks([]), plt.yticks([])
plt.subplot(122),plt.imshow(img2,cmap = 'gray')
plt.title('Detected Point'), plt.xticks([]), plt.yticks([])

plt.show()
