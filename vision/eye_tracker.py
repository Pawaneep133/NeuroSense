# This is the actual file which will be extracting the eye
# It will be doing eye tracking

# Here, we have imported the opencv for the actual image processing
import cv2
# Here, we will be using MediaPipe for face and eye landmark detection
import mediapipe as mp

# Here, i will be making class and i will setting up the fatigue level everuything 
class EyeTrackerUser:
    def __init__(self):
         # Initialize MediaPipe's FaceMesh module for detecting facial landmarks
        self.mp_face_mesh = mp.solutions.face_mesh
        self.face_mesh = self.mp_face_mesh.FaceMesh(
            max_num_faces=1,
            refine_landmarks=True,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )
         # setting up how many consecutive frames eyes are closed
        self.fatigue_counter = 0
        # Threshold for declaring fatigue (e.g. eyes closed for 15 frames)
        self.fatigue_threshold = 15 
 
#  Here we will be making Method to detect fatigue based on eye openness
    def detect_fatigueUser(self, frame):
         # Return False if the frame is empty or invalid
        if frame is None or frame.size == 0:
            return False
          # Converting the image 
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.face_mesh.process(rgb)
   # If no face is detected, reset the fatigue counter and return False
        if not results.multi_face_landmarks:
            self.fatigue_counter = 0
            return False
      
        # Here, we will be setting up Loop over the detected face landmarks
        # Here i have to use the googlr to underdstand it and use some of the code 
        for face_landmarks in results.multi_face_landmarks:
            # Eye landmarks (upper/lower lids)
             
        # Extrating the left eye top
            left_eye_top = face_landmarks.landmark[159]
        # Extrating the left eye bottom
            left_eye_bottom = face_landmarks.landmark[145]
         # Extracting the right eye top
            right_eye_top = face_landmarks.landmark[386]
         # Extracting the left eye bottom
            right_eye_bottom = face_landmarks.landmark[374]

            # Here, we will be calculating vertical distances between eyelids 
            left_eye_open = abs(left_eye_top.y - left_eye_bottom.y)
            right_eye_open = abs(right_eye_top.y - right_eye_bottom.y)

         # Here we will be settig up teh if statment if the eye is too close then fatigueb
            if left_eye_open < 0.025 and right_eye_open < 0.025:
                self.fatigue_counter += 1
            else:
                # Reset counter if eyes are open again
                self.fatigue_counter = 0

            # If eyes have been closed for too many consecutive frames, declare fatigue
            if self.fatigue_counter >= self.fatigue_threshold:
                print("Fatigued.")
                return True  # Fatigue detected
        return False