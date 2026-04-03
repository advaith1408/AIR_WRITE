import cv2
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

class HandTracker:
    def __init__(self, mode=False, maxHands=1, detectionCon=0.7, trackCon=0.5):
        # MediaPipe 0.10+ uses the new Tasks API. We load the local model.
        base_options = python.BaseOptions(model_asset_path='hand_landmarker.task')
        options = vision.HandLandmarkerOptions(
            base_options=base_options,
            running_mode=vision.RunningMode.VIDEO,
            num_hands=maxHands,
            min_hand_detection_confidence=detectionCon,
            min_hand_presence_confidence=trackCon,
            min_tracking_confidence=trackCon)
        self.detector = vision.HandLandmarker.create_from_options(options)
        self.tipIds = [4, 8, 12, 16, 20] # Thumb, Index, Middle, Ring, Pinky
        self.results = None
        self.frame_timestamp_ms = 0

    def findHands(self, img, draw=True):
        imgRGB = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=imgRGB)
        
        # Use VIDEO mode to analyze the current frame smoothly
        self.results = self.detector.detect_for_video(mp_image, self.frame_timestamp_ms)
        self.frame_timestamp_ms += 33
        
        if self.results.hand_landmarks:
            for handLms in self.results.hand_landmarks:
                if draw:
                    h, w, c = img.shape
                    for lm in handLms:
                        cx, cy = int(lm.x * w), int(lm.y * h)
                        # Draw circles manually since drawing_utils is removed from mp.solutions
                        cv2.circle(img, (cx, cy), 4, (200, 100, 255), cv2.FILLED)
        return img

    def findPosition(self, img, handNo=0):
        lmList = []
        if self.results and self.results.hand_landmarks:
            if handNo < len(self.results.hand_landmarks):
                myHand = self.results.hand_landmarks[handNo]
                for id, lm in enumerate(myHand):
                    h, w, c = img.shape
                    cx, cy = int(lm.x * w), int(lm.y * h)
                    lmList.append([id, cx, cy])
        return lmList

    def fingersUp(self, lmList):
        fingers = []
        if len(lmList) > 0:
            # Thumb (checking x difference depending on right/left hand varies, simple approach)
            if lmList[self.tipIds[0]][1] > lmList[self.tipIds[0] - 1][1]:
                fingers.append(1)
            else:
                fingers.append(0)
            
            # Other 4 Fingers (checking Y axis difference compared to lower joint)
            for id in range(1, 5):
                if lmList[self.tipIds[id]][2] < lmList[self.tipIds[id] - 2][2]:
                    fingers.append(1)
                else:
                    fingers.append(0)
        return fingers
