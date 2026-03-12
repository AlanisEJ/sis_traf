import cv2
import numpy as np

def crear_kalman(x,y):

    kf = cv2.KalmanFilter(4,2)

    kf.measurementMatrix = np.array([
        [1,0,0,0],
        [0,1,0,0]
    ], np.float32)

    kf.transitionMatrix = np.array([
        [1,0,1,0],
        [0,1,0,1],
        [0,0,1,0],
        [0,0,0,1]
    ], np.float32)

    kf.processNoiseCov = np.eye(4,dtype=np.float32) * 0.03

    kf.statePre = np.array([[x],[y],[0],[0]],np.float32)

    return kf