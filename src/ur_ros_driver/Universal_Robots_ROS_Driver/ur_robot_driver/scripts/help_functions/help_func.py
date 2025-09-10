#!/usr/bin/env python3

import os
import numpy as np
import matplotlib.pyplot as plt
import time
import cv2 as cv

# Kantenfilterung für Kamerabild
def canny_cam(image):
    gray = cv.cvtColor(image, cv.COLOR_BGR2GRAY)
    kernel = np.ones((3, 3), np.uint8)
    gradient = cv.morphologyEx(gray, cv.MORPH_GRADIENT, kernel)
    #erosion = cv.erode(gradient,kernel,iterations = 1)
    thrh = cv.threshold(gradient,0,255,cv.THRESH_BINARY+cv.THRESH_OTSU)[1]
    dst = cv.Canny(thrh, 1, 2, None, 3)
    return dst

# Farbfilterung nach grün und rot (im Bilder nach roten und grünen Farben der Referenzkreise filtern)
def farb_filtern(img):
    # Konvertieren in hsv Farbraum
    hsv = cv.cvtColor(img, cv.COLOR_RGB2HSV)
    # Maskeneinstellungen für die Farbe rot (entspricht Farbe des Referenzkreises)
    lower_red = np.array([149,60,60])
    upper_red = np.array([179,255,255])
    # grün
    lower_green = np.array([45,75,75])
    upper_green = np.array([75,255,255])
    # Maske erstellen für alles was nicht dem Farbraum entspricht
    mask1 = cv.inRange(hsv, lower_red, upper_red)
    mask2 = cv.inRange(hsv, lower_green, upper_green)
    # Foto mit Maske überlagern
    res1 = cv.bitwise_and(img,img, mask= mask1)
    res2 = cv.bitwise_and(img,img, mask= mask2)

    return res1, res2

# findet mittels HoughCircles Kreise, Parameter wenn nötig einstellen
def kreis_finden(image):
    gray = cv.cvtColor(image, cv.COLOR_BGR2GRAY)
    thresh = cv.threshold(gray, 0, 255, cv.THRESH_BINARY + cv.THRESH_OTSU)[1]

    # Parameter
    minDist = 100
    param1 = 100
    param2 = 12 
    # bei 480p
    minRadius = 10
    maxRadius = 15
    
    circles = cv.HoughCircles(thresh, cv.HOUGH_GRADIENT, 1, minDist, param1=param1, param2=param2, minRadius=minRadius, maxRadius=maxRadius)
    # Kreise einzeichnen
    if circles is not None:
        radius = np.uint16(np.around(circles))
        for i in radius[0,:]:
            cv.circle(image, (i[0], i[1]), i[2], (0, 0, 255), 2)

    return image, circles

def scal_func(anzahl: int):

    print("foto aufnehmen")
    num_cameras = 0
    i = 0
    # for i in range(1):
    while num_cameras<=0:# Überprüfe die ersten 1 möglichen Kamera-IDs
        cap = cv.VideoCapture(i)
        if cap.isOpened():
            num_cameras += 1
            print(f"camera index: {i}")
            cap.release()
        i+=1
    # Überprüfe, ob eine externe Kamera angeschlossen ist
    if num_cameras == 0:
            print("Keine externe Kamera gefunden.")
    # Öffne die externe Kamera (falls mehrere angeschlossen sind, kann die Kamera-ID entsprechend geändert werden)
    video_capture = cv.VideoCapture(i-1)  # Verwende hier die entsprechende Kamera-ID der externen Kamera
    # Schließe die Kamera kurz, um sie zu initialisieren
    video_capture.release()
    video_capture.open(0)  # Verwende hier erneut die entsprechende Kamera-ID der externen Kamera
    if not video_capture.isOpened():
        print("Externe Kamera konnte nicht geöffnet werden.")
    time.sleep(3)

    # Foto aufnehmen
    ret, image = video_capture.read()

    print(image.shape)

    ret, frame = video_capture.read()

    if ret:
        # Speichere das aufgenommene Foto
        current_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        if anzahl == 0:
            img_path = os.path.join(current_dir, 'aufnahme_kamera1.jpg')
        else:
            img_path = os.path.join(current_dir, 'aufnahme_kamera2.jpg')
        cv.imwrite(img_path, frame)
        print("Foto wurde erfolgreich von der externen Kamera aufgenommen und als 'aufnahme.jpg' gespeichert.")

    # Schließe die Kamera
    video_capture.release()
    print("capture release")


    # Konvertierung in hsv Farbraum um roten Kreis herauszufiltern
    hsv_image = cv.imread(img_path)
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
        # Filtern nach Kreisen nach Gauß Filter
        blurred = cv.GaussianBlur(red, (9, 9), 2)
        circles = cv.HoughCircles(blurred, cv.HOUGH_GRADIENT, dp=1, minDist=20, param1=50, param2=30, minRadius=2, maxRadius=15)
        shape = circles.shape
        print(f'-----------------------------------------{shape}')
        print(circles)
        index -= 2
        
    # wenn Kreise gefunden werden werden die Koordinaten der Mittelpunkte zurürckgegeben
    if circles is not None:
        circles = np.uint16(np.around(circles))

        for circle in circles[0, :]:
            center_x, center_y = circle[0], circle[1]
            
        return(center_x, center_y)

    else:
        return None
    
# Funktion zum automatischen Skalieren von Pixeln in Bildern zur Strecke in ms
# Rückgabe: Skalierungsfaktor - pixel/m
###
### genutzt wird scal_func
### autoscale und autoscale alt sind outdated
### 
def autoscale(img, kreis_durchmesser = 0.019):
    # inputs: Farbbild der Kamera am Robotergreifer
    # optionale inputs: kreis_durchmesser - Durchmesser des Referenzobjektes (roter Kreis),
    # default - manuell einstellbarer Skalierungsfaktor (wird genutzt wenn Farberkennung fehlschlägt)

    # default Werte für verschiedene Bildgrößen, müssen kalibriert werden!
    if img.shape == (480, 640, 3):
        default = 1350
        tcp =np.array([340,397])

    # wird nicht genutzt
    if img.shape == (1080, 1920, 3):
        default = 3050
        tcp =np.array([1010,815])

    # filtert nach Farbe
    res1, res2 = farb_filtern(img)

    # findet Mittelpunkte und Radien
    img1, circle1 = kreis_finden(res1) # rot
    img2, circle2 = kreis_finden(res2) # grün

    plt.subplot(211),plt.imshow(img1)
    plt.subplot(212),plt.imshow(img2)
    plt.show()

    # Fallunterscheidung zum Bestimmen des TCPs im Bild und Skalierung
    if circle1 is None and circle2 is None:
        print("Fall 1 - default")
        true_scale = int(default)
        tcp_bild = tcp

    if circle1 is not None and circle2 is None:
        print("Fall 2 - rot")
        true_scale = (circle1[0, 0, 2]*2+1)/kreis_durchmesser
        tcp_bild = np.array(circle1[0, 0, 0], circle1[0, 0, 1])
    
    if circle1 is None and circle2 is not None:
        print("Fall 3 - grün")
        true_scale = (circle2[0, 0, 2]*2+1)/kreis_durchmesser
        tcp_bild = tcp

    if circle1 is not None and circle2 is not None:
        print("Fall 4 - beide")
        true_scale = ((circle1[0, 0, 2]+circle2[0, 0, 2])+1)/kreis_durchmesser
        tcp_bild = np.array([circle1[0, 0, 0], circle1[0, 0, 1]])

    if true_scale < 1250 or true_scale > 1500:
        print("Achtung! Default-Werte für Skalierung angenommen")
        true_scale = default

    print("Skalierfaktor:", true_scale, "; TCP-Bild:", tcp_bild)
    return true_scale, tcp_bild

def autoscale_alt(img, kreis_durchmesser = 0.019, default=1350,tcp =np.array([0,0])):
    # inputs: Farbbild der Kamera am Robotergreifer
    # optionale inputs: kreis_durchmesser - Durchmesser des Referenzobjektes (roter Kreis),
    # default - manuell einstellbarer Skalierungsfaktor (wird genutzt wenn Farberkennung fehlschlägt)

    # default Werte für verschiedene Bildgrößen, müssen kalibriert werden!
    if img.shape == (480, 640, 3):
        default = 1350
        tcp =np.array([342,363])
    if img.shape == (1080, 1920, 3):
        default = 3050
        tcp =np.array([1010,815])

    res1, res2 = farb_filtern(img)

    img1, circle1 = kreis_finden(res1) # rot
    img2, circle2 = kreis_finden(res2) # grün  
    
    # Kantenerkennung des gefilterten Bilder (Kanten der Kreise werden bestimmt)
    # Kantenfilterung
    data = canny_cam(res1)
    data2 = canny_cam(res2)

    #print(circles, circles2)

    # plt.subplot(211),plt.imshow(data)
    # plt.subplot(212),plt.imshow(data2)
    # plt.show()

    # Schwerpunkt der Kanten bestimmen (Mittelpunkt der Kreise),
    # mit Abstand vom Mittelpunkt zur Kanten kann der Durchmesser bestimmt werden
    # Durchmesser (in Pixel) kann mit bekannter Größe (in m) verrechnet werden,
    # um den Skalierungsfaktor pixel/m zu bestimmen

    # Variablen zur einfacheren Verarbeitung
    fdata = [data, data2]
    scale = np.zeros(2,)
    tcp_bild = tcp
    empty = np.zeros(2,)

    # Schleifedurchläufe für roten und grünen Kreis
    for i,j in enumerate(fdata):
        fehler = False
        # Orte der Punkte wo Kanten liegen
        mass_y, mass_x = np.where(j >= 255)
        # überprüft, ob die Orte von x nicht NaN sind (ist x NaN dann ist y auch NaN)
        if np.all(np.isnan(mass_x)) == False:
            # bestimmt die Schwerpunkte der Kreise (Mittelpunkte) anhand des Durchschnittes der Orte
            cent_x = int(round(np.mean(mass_x),0))
            cent_y = int(round(np.mean(mass_y),0))

            # filtert die Kanten in einer Spalte/Zeile (x bzw. y) raus
            # speichert minimalen und maximalen Werte (Randpixel)
            x_middle = np.where(j[:,cent_x] >= 1)
            # if-Bedingung für schlechte Farbwerte
            if len(*x_middle) != 0:
                x_edge = np.array([np.min(x_middle),np.max(x_middle)])
            if len(*x_middle) == 0:
                if i == 0:
                    print("Fehler! - Kamera-Belichtung und Maske überprüfen bzw. rote Gegenstände aus Bild entfernen")
                if i == 1:
                    print("Fehler! - Kamera-Belichtung und Maske überprüfen bzw. grüne Gegenstände aus Bild entfernen")
                fehler = True

            y_middle = np.where(j[cent_y,:] >= 1)
            if len(*x_middle) != 0:
                y_edge = np.array([np.min(y_middle),np.max(y_middle)])
            else:
                fehler = True

            if fehler == False:
                # berechnet Durchmesser in x und y Richtung mit maximalen Abstand der Randpixel
                x_durchmesser = np.abs(x_edge[1]-x_edge[0]) - 1.5 # kernel größe
                y_durchmesser = np.abs(y_edge[1]-y_edge[0]) - 1.5 # kernel größe
                # berechnet Durchschnitt des Durchmesser und den Pixel/m Skalierungsfaktor
                durchmesser = (x_durchmesser+y_durchmesser)/2
                skalierfaktor = durchmesser/kreis_durchmesser
                scale[i] = skalierfaktor

                if i == 0:
                    tcp_bild[0] = cent_x
                    tcp_bild[1] = cent_y
            if fehler == True:
                empty[i] = 1
 
        # wenn x NaN ist, dann auch y
        # nimmt default Werte an und speichert, dass diese angenommen wurden
        if np.all(np.isnan(mass_x)) or np.all(np.isnan(mass_y)) == True:
            empty[i] = 1
            if i == 0:
                scale[0] = default
            if i == 1:
                scale[1] = default
            print("Achtung! Default-Wert wurde angenommen")


    # wenn nur rot erkannt, nimm Skalierung davon
    if empty[0] == 0 and empty[1] == 1:
        true_scale = int(scale[0])
        print("Fall 1 - nur rot")
    # wenn grün erkannt, nimm Skalierung davon
    if empty[0] == 1 and empty[1] == 0:
        true_scale = int(scale[1])
        print("Fall 2 - nur grün")
    # wenn beide nicht erkannt, nimm default
    if empty[0] == 1 and empty[1] == 1:
        true_scale = int(default)
        print("Fall 3 - default")
    # wenn beide erkannt, nimm durchschnittliche Skalierung von beiden  
    if empty[0] == 0 and empty[1] == 0:    
        true_scale = int(np.average(scale))
        print("Fall 4 - beide erkannt")
    print("Skalierfaktor:", true_scale, "; TCP-Bild:", tcp_bild)
    return true_scale, tcp_bild, res1, res2


####
# Debugging outdated
####

# video_capture = cv.VideoCapture(0, cv.CAP_DSHOW)  # Verwende hier die entsprechende Kamera-ID der externen Kamera

# # Schließe die Kamera kurz, um sie zu initialisieren
# video_capture.release()

# # Warte, um sicherzustellen, dass die Kamera initialisiert wurde
# cv.waitKey(500)

# # Öffne die Kamera erneut, um das Foto aufzunehmen
# video_capture.open(0)  # Verwende hier erneut die entsprechende Kamera-ID der externen Kamera

# # set resolution
# # video_capture.set(cv.CAP_PROP_FRAME_WIDTH, 1920)
# # video_capture.set(cv.CAP_PROP_FRAME_HEIGHT, 1080)

# # Foto aufnehmen
# ret, frame = video_capture.read()

# if ret:
#     # Speichere das aufgenommene Foto
#     current_dir = os.path.dirname(os.path.abspath(__file__))
#     img_path = os.path.join(current_dir, 'test.jpg')
#     cv.imwrite(img_path, frame)
#     print("Foto wurde erfolgreich von der externen Kamera aufgenommen und als 'aufnahme.jpg' gespeichert.")

# # Schließe die Kamera
# video_capture.release()
# cv.destroyAllWindows()

# current_dir = os.path.dirname(os.path.abspath(__file__))
# img_path = os.path.join(current_dir, 'test.jpg')

# img = cv.imread(img_path)
# img = cv.cvtColor(img, cv.COLOR_BGR2RGB)

# scale, tcp= autoscale(img)

# plt.imshow(image, cmap="gray")
# plt.show()

# usb_middlepoint_bild = np.array([449, 319])
# skalierungsfaktor = 1421
# tcp_bild = np.array([342,363])

# #
# abstand_bild = usb_middlepoint_bild - tcp_bild
# abstand_bild_skaliert = abstand_bild / skalierungsfaktor
# translation = np.array([round(abstand_bild_skaliert[1],3), round(abstand_bild_skaliert[0],3)])
# usb_middlepoint_base = np.array([-0.53,-0.23]) + translation
# print(translation, usb_middlepoint_base)

#richtig ist x = -0.56 und y = -0.155 (zum grünen Punkt)