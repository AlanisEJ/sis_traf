import cv2
import numpy as np

zona_trafico = []
punto_seleccionado = None


def mouse_callback(event,x,y,flags,param):

    global zona_trafico, punto_seleccionado

    if event == cv2.EVENT_LBUTTONDOWN:

        for i,p in enumerate(zona_trafico):

            if abs(p[0]-x)<15 and abs(p[1]-y)<15:

                punto_seleccionado = i
                return

        zona_trafico.append([x,y])

    elif event == cv2.EVENT_MOUSEMOVE:

        if punto_seleccionado is not None:

            zona_trafico[punto_seleccionado] = [x,y]

    elif event == cv2.EVENT_LBUTTONUP:

        punto_seleccionado = None