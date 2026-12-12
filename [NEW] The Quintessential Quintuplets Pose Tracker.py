import os
import math
import time
import subprocess
import sys
import importlib

from pip_installer import pip_install

parent_folder = os.path.dirname(os.path.abspath(__file__))
os.chdir(parent_folder)

image_folder = os.path.join(parent_folder, "Nakano Sisters")

if sys.version_info.major != 3 or not(9 <=sys.version_info.minor <= 12):
    print(f"Sorry lil bro, your Python version {sys.version_info.major}.{sys.version_info.minor} cannot support the needed modules. Please install Python 3.9 or 3.10 or 3.11 or 3.12 until I patch for the current Python version you are using. Might as well say goodbye to The Quintessential Quintuplets 💔💔")
    sys.exit(1)


try:
    import cv2 
except ImportError:
    pip_install("cv2", "opencv-python")
    pip_install("cv2_enumerate_cameras", "cv2-enumerate-cameras")
    import cv2 
    from cv2_enumerate_cameras import enumerate_cameras

try:
    import mediapipe as mp
except ImportError:
    pip_install("mediapipe", "mediapipe==0.10.21")
    import mediapipe as mp

try:
    import numpy as np
except ImportError:
    pip_install("numpy", "numpy<2")
    import numpy as np

try:
    import pygame
except ImportError:
    pip_install("pygame", "pygame-ce")
    import pygame

### FUNCTIONS ###

def distance(p1, p2, p3, p4):

    ax = p1.x
    ay = p1.y
    az = p1.z
    bx = p2.x
    by = p2.y
    bz = p2.z


    #reference points
    cx = p3.x
    cy = p3.y
    cz = p3.z
    dx = p4.x
    dy = p4.y
    dz = p4.z

    return round(math.sqrt((ax - bx)**2+(ay - by)**2+(az-bz)**2) / math.sqrt((cx-dx)**2 + (cy-dy)**2 + (cz-dz)**2), 2)

def angle_finger(p1, p2):

    ax = p1.x
    ay = p1.y

    bx = p2.x
    by = p2.y

    dx = ax - bx
    dy = by - ay

    finger_angle = math.degrees(math.atan2(dy, dx))
    wrist_angle = abs(finger_angle - 90)

    if wrist_angle > 180:
        wrist_angle = 360 - wrist_angle

    return wrist_angle


### CLASSES ###

class SETUP:
    def __init__(self):
        self.available_camera = []

    def camera_test(self, max=10):
        self.permission = False
        
        while not self.permission:
            self.permission = input("\nPermission to turn on camera? [Y/N]: ")
            if self.permission.lower() == 'y':
                break
            elif self.permission.lower() == 'n':
                sys.exit("Cannot initialize camera")
            else:
                print("Invalid Input")
                self.permission = False

        for index in range(max):
            if cv2.VideoCapture(index).isOpened():
                self.available_camera.append(index)
                cv2.VideoCapture(index).release() 
        return self.available_camera

    def camera_list(self):
        print(f"\nList of cameras:"
            "\n--------------------")

        for camera in self.available_camera:
            print(camera)
            
        self.select_camera = False

        while not self.select_camera:
            self.select_camera = input("\nWhich camera number will you use?: ")

            if not self.select_camera.isdigit():
                print("Invalid input")
            
            else:
                if int(self.select_camera) < 0 or (int(self.select_camera) > len(self.available_camera) - 1): 
                    print("Out of range!")
                else:
                    self.select_camera = int(self.select_camera)
                    break


        self.camera = cv2.VideoCapture(self.select_camera)
    
    def mediapipe_setup(self):
        self.mp_hands = mp.solutions.hands
        self.mp_face = mp.solutions.face_mesh

        self.hands = self.mp_hands.Hands(max_num_hands=2, min_detection_confidence= 0.7)
        self.face = self.mp_face.FaceMesh(max_num_faces=2, refine_landmarks=True, min_detection_confidence=0.7)

    def file_check(self):
        try:
            from Nakano_Sisters.verify_file import verify
            return verify()
        except (FileNotFoundError, ModuleNotFoundError):
            return "Missing file/folder: /Nakano_Sisters/"

class PoseTracker:
    def __init__(self,frame, rgb, setup):        
        self.frame = frame
        self.RGB = rgb

        self.hand_results = setup.hands.process(self.RGB)
        self.face_results = setup.face.process(self.RGB)

    def assign(self, *details):
        pass

INITIALIZE = SETUP()
BOOT = ['camera_test', 'camera_list', 'mediapipe_setup', 'file_check']
for function in BOOT:
    getattr(INITIALIZE, function)()

def MAIN_LOOP(refresh):
    while INITIALIZE.camera.isOpened():
        refresh.tick(30)

        success, FRAME = INITIALIZE.camera.read()
        if not success:
            print("\n???")
            continue
        
        RGB = cv2.cvtColor(frame, cv2.COLOR_BG2BGR)

        hand_results = INITIALIZE.hands.process(RGB)
        face_results = INITIALIZE.face.process(RGB)

        if hand_results.multi_hand_landmarks and face_results.multi_face_landmarks:
            for hand_landmarks in hand_results.multi_hand_landmarks:
                    for face_landmarks in face_results.multi_face_landmarks:  
                        MAIN = PoseTracker(FRAME, RGB, INITIALIZE)
        