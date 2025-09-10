import cv2
import numpy as np
import os


directory = os.path.dirname(os.path.abspath(__file__))
image_path = os.path.join(directory, 'template.jpg')
image = cv2.imread(image_path)
gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
def canny(gray):
    # grö0e des Operators
    kernel = np.ones((7, 7), np.uint8)
    # morphologische Operation Erosion+Dilatation
    gradient = cv2.morphologyEx(gray, cv2.MORPH_GRADIENT, kernel)
    # noise Filterung
    noise = cv2.fastNlMeansDenoising(gradient,h=3, templateWindowSize=3, searchWindowSize=21)
    # weitere Filterung und schwarz weiß Bild Erzeugung durch Thresholds 
    ret2,thrh = cv2.threshold(noise,0,255,cv2.THRESH_BINARY+cv2.THRESH_OTSU) # OTSU bestimmt die Threshild automatisch
    # Canny-Algorithmus um Kanten zu bestimmen
    dst = cv2.Canny(thrh, 15, 20, None, 3)
    return dst#thrh
gray = canny(gray)
edges = cv2.Canny(gray, threshold1=15, threshold2=25)
contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)


result = np.zeros_like(image)
color = [255, 255, 255]

for contour in contours:
    print(contour)
    epsilon = 0.5 * cv2.arcLength(contour, True)
    approx = cv2.approxPolyDP(contour, epsilon, True)
    cv2.drawContours(result, [approx], -1, color, thickness=cv2.FILLED)

# cv2.drawContours(result, contours, -1, color, thickness=cv2.FILLED)
cv2.fillPoly(result, contours, color)

# result = cv2.cvtColor(result, cv2.COLOR_BGR2GRAY)



cv2.imshow('Filled Contours', result)
cv2.waitKey(0)
cv2.destroyAllWindows()
