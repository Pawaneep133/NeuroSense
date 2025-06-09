# This is the actual file which will be gesture 
# It will be doing gesture tracking 

# Here, i willl be impoting the opencv
import cv2  
# Here, i will be importing the mediapipe
import mediapipe as mp  


# Here , i will be creating the HandTrackerUser class which will be getting detecting the gesture
class HandTrackerUser:
    def __init__(self, max_hands=1):
        # Here, we have to load the pre-made hands model 
        self.mp_hands = mp.solutions.hands

        # Starting the hand detection 
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,         # Use continuous tracking 
            max_num_hands=max_hands,         # Detect up to max_handshands
            min_detection_confidence=0.7,    # Minimum confidence to detect a hand
            min_tracking_confidence=0.5      # Minimum confidence to keep tracking a hand
        )

        #  Here i will be setting up the landamrks for the gesture   
        self.mp_draw = mp.solutions.drawing_utils

        # Here, i will be storing the last gesture 
        self.last_gesture = ""

# Here, i will be making the detecting gesture 
    def detecting_gesture(self, frame):
        # If the frame is empty or invalid, return immediately
        if frame is None or frame.size == 0:
            return frame, None, "No input"

        # Converting 
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        # Here, i will be runing the landmarks 
        results = self.hands.process(rgb)

        # Default gesture info
        gesture = None
        statusHand = "No hand"

        # If any hand landmarks are found
        if results.multi_hand_landmarks:
            for hand_landmarks in results.multi_hand_landmarks:
                # Here, we will be Drawing the hand connections on the frame 
                self.mp_draw.draw_landmarks(frame, hand_landmarks, self.mp_hands.HAND_CONNECTIONS)


# i have used the external tools, google and stackoverflow to get the code 


                # List of all 21 landmark points (x, y, z) for the hand
                lm = hand_landmarks.landmark

            
                # Check vertical order of thumb joints and thumb tip is above other fingers
                thumb_up = lm[4].y < lm[3].y < lm[2].y and lm[4].y < lm[6].y

        
                # Count how many fingers are pointing up (tip.y < pip.y)
                fingers_up = 0
                for tip, pip in [(8, 6), (12, 10), (16, 14), (20, 18)]:
                    if lm[tip].y < lm[pip].y:
                        fingers_up += 1

         
                is_rock_sign = (
                    lm[8].y < lm[6].y and          # Index finger up
                    lm[20].y < lm[18].y and        # Pinky finger up
                    lm[12].y > lm[10].y and        # Middle finger down
                    lm[16].y > lm[14].y and        # Ring finger down
                    abs(lm[4].x - lm[3].x) < 0.05  # Thumb tucked in
                )

                # Decide which gesture is detected
                if is_rock_sign:
                    gesture = "Rock Sign"
                    statusHand = "Reset system"

                elif fingers_up >= 3:
                    gesture = "Open Palm"
                    statusHand = "Neutral / reset"

        # Only print if the gesture has changed
        if gesture != self.last_gesture:
            print("working")
            self.last_gesture = gesture

        # Return the annotated frame, detected gesture, and statusHand
        return frame, gesture, statusHand