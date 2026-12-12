import os
import math
import time
import subprocess
import sys
import importlib

from pip_installer import pip_install

parent_folder = os.path.dirname(os.path.abspath(__file__))
os.chdir(parent_folder)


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

def angle_finger(p1, p2, unused, unused1):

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

class Setup:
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
                self.select_camera = False

            else:
                if int(self.select_camera) < 0 or (int(self.select_camera) > len(self.available_camera) - 1): 
                    print("Out of range!")
                    self.select_camera = False

                else:
                    self.select_camera = int(self.select_camera)
                    break


        self.camera = cv2.VideoCapture(self.select_camera)
    
    def mediapipe_setup(self):
        self.mp_hands = mp.solutions.hands
        self.mp_face = mp.solutions.face_mesh

        self.hands = self.mp_hands.Hands(max_num_hands=2, min_detection_confidence= 0.7)
        self.face = self.mp_face.FaceMesh(max_num_faces=2, refine_landmarks=True, min_detection_confidence=0.7)

    def file_check(self, character_list):
        try:
            from Nakano_Sisters.verify_file import verify
            verify(character_list)
        except (FileNotFoundError, ModuleNotFoundError):
            return "Missing file/folder: /Nakano_Sisters/"

class PoseTracker:
    def __init__(self,frame, rgb, setup, characters):        
        self.frame = frame
        self.RGB = rgb



    def solver(self, face_landmarks, hand_landmarks, *details, debug=-1):
        self.face_landmarks = face_landmarks
        self.hand_landmarks = hand_landmarks
        self.details = details

        self.val_dict = {
                'mouth_left' : face_landmarks.landmark[61],
                'left_y_cheek' : face_landmarks.landmark[212],
                'mouth_top_right' : face_landmarks.landmark[267],
                'mouth_right' : face_landmarks.landmark[291],
                'mouth_top' : face_landmarks.landmark[13],
                'mouth_down' : face_landmarks.landmark[14],
                'lowerright_jaw' : face_landmarks.landmark[379],
                'cheek_left' : face_landmarks.landmark[234],
                'cheek_right' : face_landmarks.landmark[425],
                'forehead' : face_landmarks.landmark[10],
                'chin' : face_landmarks.landmark[152],
                'index' : hand_landmarks.landmark[8],
                'middle' : hand_landmarks.landmark[12],
                'thumb' : hand_landmarks.landmark[4],
                'wrist' : hand_landmarks.landmark[0],
                'ring' : hand_landmarks.landmark[16],
                'ring_mid' : hand_landmarks.landmark[14],
                'index_base' : hand_landmarks.landmark[5],
                'pinky' : hand_landmarks.landmark[20] ,
                'pinky_base' : hand_landmarks.landmark[17],
                'mid_middle' : hand_landmarks.landmark[10],
                'mid_ring' : hand_landmarks.landmark[14],
                'mid_pinky' : hand_landmarks.landmark[18], 
                'mid_index' : hand_landmarks.landmark[6],
            }
        #[name, function, landmarks, operation, value]
        for specific in range(len(details)):
            self.assumption = True
            for even_more_specific in range(len(details[specific])):
                self.name = details[specific][even_more_specific][0]
                func = details[specific][even_more_specific][1]
                


                land_1 = self.val_dict[details[specific][even_more_specific][2]]
                land_2 = self.val_dict[details[specific][even_more_specific][3]]
                land_3 = self.val_dict[details[specific][even_more_specific][4]]
                land_4 = self.val_dict[details[specific][even_more_specific][5]]
                operation = details[specific][even_more_specific][6]

                value_max = details[specific][even_more_specific][7]
                value_min = details[specific][even_more_specific][8]

                if debug == specific:
                    print(self.name, func, details[specific][even_more_specific][2], details[specific][even_more_specific][3], func(land_1, land_2, land_3, land_4))

                if operation== ">":
                    if not func(land_1, land_2, land_3, land_4) > value_max:
                        self.assumption = False
        

                elif operation == "<":
                    if not value_min < func(land_1, land_2, land_3, land_4) < value_max:
                        self.assumption = False
             

                elif operation == "==":
                    if not func(land_1, land_2, land_3, land_4) == value_max:
                        self.assumption = False
         

                elif operation == ">=":
                    if not func(land_1, land_2, land_3, land_4) >= value_max:
                        self.assumption = False
          

                elif operation == "<=":
                    if not value_min <= func(land_1, land_2, land_3, land_4) <= value_max:
                        self.assumption = False

    def result(self, package, frame, name):
        if package[self.name][1] != name:
            print(package[self.name][1])
        
        image = cv2.imread(package[self.name][0])
        image_height, image_width = image.shape[:2]
        desired_width = 200
        current_ratio = desired_width/image_width
        desired_height = int(image_height * current_ratio)
        dimensions = (desired_width, desired_height)
        image = cv2.resize(image, dimensions, interpolation=cv2.INTER_AREA)

        frame[50:50 + desired_height, 50:50 + desired_width] = image
        
        return package[self.name][1]


def MAIN_LOOP(refresh, characters, thresold, roster, store):
    while INITIALIZE.camera.isOpened():
        refresh.tick(30)

        success, frame = INITIALIZE.camera.read()
        if not success:
            print("\n???")
            break
        frame = cv2.flip(frame, 1)
        RGB = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        hand_results = INITIALIZE.hands.process(RGB)
        face_results = INITIALIZE.face.process(RGB)

        if hand_results.multi_hand_landmarks and face_results.multi_face_landmarks:
            for hand_landmarks in hand_results.multi_hand_landmarks:
                for face_landmarks in face_results.multi_face_landmarks:  
                    MAIN = PoseTracker(frame, RGB, INITIALIZE, roster)

                    for values in thresold:
                        MAIN.solver(face_landmarks, hand_landmarks, values)

                        if MAIN.assumption:
                            store = MAIN.result(characters, frame, store)

                            

        cv2.imshow("The Quintessential Quintuplets Pose Project", frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            INITIALIZE.camera.release()
            cv2.destroyAllWindows()


RefreshRate = pygame.time.Clock()



THRESHOLD_ID = [[["ITSUKI", distance, "pinky", "mouth_down", "forehead", "mouth_down", "<=", 0.35, 0],
                    ["ITSUKI", distance, "mouth_top", "mouth_down", "forehead", "chin", ">=", 0.01, 0],
                    ["ITSUKI", angle_finger, "ring", "mid_ring", "forehead", "mouth_down", ">=", 150, 0],
                    ["ITSUKI", angle_finger, "pinky", "wrist", "forehead", "mouth_down", "<=", 5, 0]
                ],

                [["MIKU", distance, "mouth_down", "mouth_top", "forehead", "chin", ">=", 0.015, 0],
                    ["MIKU", distance, "thumb", "index", "index", "wrist", "<=", 0.45, 0.35],
                    ["MIKU", angle_finger, "index", "wrist", "forehead", "chin", "<=", 20, 0],
                    ["MIKU", angle_finger, "ring", "ring_mid", "forehead", "chin", "<", 160, 0],
                ],

                [["YOTSUBA", distance, "mouth_left", "mouth_right", "cheek_left", "cheek_right", ">=", 0.42, 0],
                    ["YOTSUBA", distance, "ring", "mouth_right", "ring", "wrist", "<=", 0.3, 0],
                    ["YOTSUBA", distance, "mouth_top", "mouth_down", "ring", "wrist", ">=", 0.05, 0],
                    ["YOTSUBA", distance, "mouth_top_right", "left_y_cheek", "ring", "wrist", "<=", 0.55, 0.1],
                    ["YOTSUBA", angle_finger, "ring", "wrist", "forehead", "chin", ">=", 55, 0],
                ],

                [["NINO", angle_finger, "forehead", "chin", "cheek_left", "cheek_right", ">=", 3, 0],
                    ["NINO", distance, "index", "lowerright_jaw", "forehead", "chin", "<=", 1, 0],
                    ["NINO", angle_finger, "index", "wrist", "ring", "wrist", ">=", 3, 0],
                    ["NINO", distance, "index", "thumb", "wrist", "index", "<=", 0.67, 0.50],
                    ["NINO", angle_finger, "middle", "mid_middle", "forehead", "chin", "<=", 180, 155],
                    ["NINO", angle_finger, "ring", "mid_ring", "forehead", "chin", "<=", 180, 150],
                    ["NINO", angle_finger, "pinky", "mid_pinky", "forehead", "chin", "<=", 180, 150],
                ],

                [["ICHIKA", angle_finger, "middle", "wrist", "cheek_left", "cheek_right", "<=", 85, 75],
                    ["ICHIKA", angle_finger, "thumb", "index", "forehead", "chin", "<=", 70, 50],
                    ["ICHIKA", angle_finger, "forehead", "chin", "ring", "wrist", "<=", 7, 0],
                    ["ICHIKA", distance, "mouth_down", "mouth_top", "forehead", "chin", "<=", 0.03, 0.01],
                    ["ICHIKA", distance, "middle", "index", "wrist", "thumb", "<=", 0.45, 0.30],
                    ["ICHIKA", angle_finger, "index", "index_base", "forehead", "chin", "<=", 100, 83],
                    ["ICHIKA", distance, "thumb", "mouth_down", "wrist", "forehead", "<=", 0.2, 0],
                    ["ICHIKA", distance, "thumb", "index", "index", "wrist", "<=", 0.85, 0.50],
                ],

                


]

PACKAGE = {
    "MIKU":['Nakano_Sisters/Miku.jpg', 'MIKU MY BELOVED'],
    "ITSUKI":['Nakano_Sisters/Itsuki.jpg', 'EATSUKIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIII I BET YOUR A BIGBACK'],
    "YOTSUBA":['Nakano_Sisters/Yotsuba.jpg', 'Genuinely why do we flame yotsuba?? LET FUUTAROU BE GUYS HE WON AND YOU DIDNT'],
    "ICHIKA":['Nakano_Sisters/Ichika.jpg', 'ONEE-CHANNN'],
    "NINO":['Nakano_Sisters/Nino.jpg', 'watch your drinks guys']
}

CHARACTERS = [
    "Miku",
    "Yotsuba",
    "Itsuki",
    "Nino",
    "Ichika",
]

INITIALIZE = Setup()
TEXT_CACHE = ''
BOOT = ['camera_test', 'camera_list', 'mediapipe_setup', 'file_check']
for function in BOOT:
    if function == 'file_check':
        getattr(INITIALIZE, function)(CHARACTERS)
        continue
    getattr(INITIALIZE, function)()

MAIN_LOOP(RefreshRate, PACKAGE, THRESHOLD_ID, CHARACTERS, TEXT_CACHE)
#i am going to work on the camera output soon haha
