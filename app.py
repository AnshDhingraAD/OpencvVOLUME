import cv2
import math
import mediapipe as mp
import numpy as np
from ctypes import cast,POINTER
from comtypes import CLSCTX_ALL
from pycaw.pycaw import  AudioUtilities,IAudioEndpointVolume

hands=mp.solutions.hands.Hands()
draw_utils=mp.solutions.drawing_utils
webcam=cv2.VideoCapture(0)
devices=AudioUtilities.GetSpeakers()
interface=devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL,None)
volume_ctrl = cast(interface, POINTER(IAudioEndpointVolume))

vol_min,vol_max=volume_ctrl.GetVolumeRange()[:2]

x1=x2=y1=y2=0
while True:
    _,image=webcam.read()
    FRAME_HEIGHT,FRAME_WIDTH,_=image.shape
    image=cv2.flip(image,1)
    rgb_image=cv2.cvtColor(image,cv2.COLOR_BGR2RGB)
    results=hands.process(rgb_image)
    captured_hands=results.multi_hand_landmarks
    if captured_hands:
        for hand in captured_hands:
            draw_utils.draw_landmarks(image,hand)
            landmarks=hand.landmark
            for id ,landmark in enumerate(landmarks):
                x=int(landmark.x*FRAME_WIDTH)
                y=int(landmark.y*FRAME_HEIGHT)
                if id==8:
                    cv2.circle(image,(x,y),7,(0,255,0),-1)
                    x1=x
                    y1=y
                if id==4:
                    cv2.circle(image,(x,y),7,(0,255,0),-1)
                    x2=x
                    y2=y
        cv2.line(image,(x1,y1),(x2,y2),(255,0,0),5)
        distance=math.sqrt((x2-x1)**2+(y2-y1)**2)
        volume=int(np.interp(distance,[15,200],[vol_min,vol_max]))
        volume_ctrl.SetMasterVolumeLevel(volume,None)
        vol_percent=np.interp(distance,[15,200],[0,100])
        cv2.putText(image,f'Volume:{int(vol_percent)}',(10,50),cv2.FONT_HERSHEY_SIMPLEX,1,(0,255,0),2)
    cv2.imshow('webcam',image)
    if cv2.waitKey(1) == ord('q'):
        break
webcam.release()
cv2.destroyAllWindows()
