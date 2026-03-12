import cv2

def simplificar_contorno(mask):

    epsilon = 0.01 * cv2.arcLength(mask, True)

    return cv2.approxPolyDP(mask, epsilon, True)