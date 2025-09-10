import cv2 
import numpy as np
import time
import os

print("foto aufnehmen")
num_cameras = 0
i = 0
# for i in range(1):
while num_cameras<=1:# Überprüfe die ersten 1 möglichen Kamera-IDs
    cap = cv2.VideoCapture(i)
    if cap.isOpened():
        num_cameras += 1
        print(f"camera index: {i}")
        cap.release()
    i+=1
# Überprüfe, ob eine externe Kamera angeschlossen ist
if num_cameras == 0:
        print("Keine externe Kamera gefunden.")
# Öffne die externe Kamera (falls mehrere angeschlossen sind, kann die Kamera-ID entsprechend geändert werden)
video_capture = cv2.VideoCapture(i-1)  # Verwende hier die entsprechende Kamera-ID der externen Kamera
# Schließe die Kamera kurz, um sie zu initialisieren
video_capture.release()
video_capture.open(i-1)  # Verwende hier erneut die entsprechende Kamera-ID der externen Kamera
if not video_capture.isOpened():
    print("Externe Kamera konnte nicht geöffnet werden.")
time.sleep(3)

# Foto aufnehmen
ret, image = video_capture.read()

print(image.shape)

ret, frame = video_capture.read()

if ret:
    # Speichere das aufgenommene Foto
    current_dir = os.path.dirname(os.path.abspath(__file__))
    img_path = os.path.join(current_dir, 'aufnahme.jpg')
    cv2.imwrite(img_path, frame)
    print("Foto wurde erfolgreich von der externen Kamera aufgenommen und als 'aufnahme.jpg' gespeichert.")

# Schließe die Kamera
video_capture.release()
print("capture release")



hsv_image = cv2.imread(img_path)
lower_red = np.array([0, 100, 0])
upper_red = np.array([10, 255, 255])
red_image = hsv_image[:,:,1]
# gre = hsv_image[:,:,0]
index = 150
shape = [2,3]
while shape[1] > 1:
    red = red_image.copy()
    red[red>index] = 255
    # cv2.imshow('gefundene Kreis', red)
    # cv2.waitKey(0)
    # cv2.destroyAllWindows()
    blurred = cv2.GaussianBlur(red, (9, 9), 2)


    circles = cv2.HoughCircles(blurred, cv2.HOUGH_GRADIENT, dp=1, minDist=20, param1=50, param2=30, minRadius=0, maxRadius=0)
    shape = circles.shape
    print(f'-----------------------------------------{shape}')
    print(circles)
    index -= 5
    
if circles is not None:
    circles = np.uint16(np.around(circles))

    for circle in circles[0, :]:
        center_x, center_y = circle[0], circle[1]
        radius = circle[2]
        print('===================================================')


        cv2.circle(red, (center_x, center_y), radius, (0, 255, 0), 2)

        cv2.circle(red, (center_x, center_y), 2, (0, 0, 255), 3)
        cv2.imshow('gefundene Kreis', red)
        cv2.waitKey(0)
        cv2.destroyAllWindows()

        print(f"Mittelpunkt von roten Kreis: ({center_x}, {center_y})")
else:
    print("Fehler")

