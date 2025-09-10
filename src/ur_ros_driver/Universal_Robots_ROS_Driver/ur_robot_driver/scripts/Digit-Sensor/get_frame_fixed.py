#
#
# Fix ist als Funktion gespeichert
# get.frame() funktioniert nur in einer while Schleife vernüftig
# bzw. wenn viele Bilder nacheinander angefordert werden
#
#

import numpy as np
import matplotlib.pyplot as plt
import time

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
    for i in range(45): 
        data = digit.get_frame()
    data = data[:,:,::-1]
    return data

# Fix
#
# 

# get_frame_fixed macht zwei Dinge:
# 1. Korrigiert die Ausgabematrix für plt.imshow():
#       plt.imshow() vertauscht im Gegensatz zu digit.show_view() rot und blau
# 2. Farbkorrektur:
#       digit.get_frame() erzeugt sehr grüne Bilder bei einmaliger Abfrage im Gegensatz zu digit.show_view()
#       durch mehrfache Wiederholung von get_frame() kann das verhindert werden

# Livefeed + Bildaufnahme
digit.show_view()
a = digit.get_frame()

# Frame aktualsieren
digit.disconnect()
digit.connect()

# Schleife für Farbkorrektur
j = 25 # <- hier 1 probieren um zu sehen wie grün das Bild im Vergleich ist
# mindestens j > 15, besser j = 30, bei j = 45 keine Unterschiede erkennbar
for i in range(j):
    b = digit.get_frame()

# imshow ohne tauschen von R und B
plt.subplot(131),plt.imshow(a)
plt.title("a - Normal")

# R und B tauschen
a = a[:,:,::-1]
if j != 1:
    b = b[:,:,::-1]

# plotten
plt.subplot(132),plt.imshow(a)
plt.title("a - Soll (wie View)")
plt.subplot(133),plt.imshow(b)
plt.title(f"b - bei {j}-Iterationen")
plt.show()






