# This is the actual code which will be running to pick the camera stream 
# Code to pick the live stream 


# Import the OpenCV library, which is used into the actual computer vision 
import cv2  

# Here, i have define the actual class, which will be picking up the camera stream or handling it 
class CameraStream:
    def __init__(self, camera_index=0):
        # Starting the video capture object with the given camera index (0 )
        self.cap = cv2.VideoCapture(camera_index)
        
        # Here i will be setting if it is connnected, if not then errro will message will be sent 
        if not self.cap.isOpened():
            raise Exception("Camera not connected.")

    # Here, it i have created a function which  retrieve a single frame from the video stream
    def get_frame(self):
        # Read a frame from the video capture
        ret, frame = self.cap.read()
        
        # Here, i have set up if and else was read successfully and is valid
        if not ret or frame is None or frame.size == 0:
            return None  # Return None 
        
        return frame  # Return the captured frame if valid

    # Here, i have method to release the camera resource when done
    def release(self):
        self.cap.release()  # Release the video capture object to free the camera