# This is the main script file where we will be creating the boxes, setting up all hand tracking ect 

# Here, we will be importing the OpenCV
import cv2
# Here, i will be importing the graphs. The graphs of the sensors, this will help in producing it 
import pyqtgraph as pg
pg.setConfigOptions(useOpenGL=True)


# Here we will be importing the Widgets of PyQt
# These are all stuff which i will be using for interface 
from PyQt5.QtWidgets import QMainWindow, QLabel, QWidget, QVBoxLayout, QHBoxLayout
from PyQt5.QtCore import QTimer, Qt, QSize
from PyQt5.QtGui import QImage, QPixmap, QFont, QMovie
from PyQt5.QtMultimedia import QSound



# Here we will be importing the script which we wrote into other foldfer 
# Importing the camera stream 
from vision.camera_stream import CameraStream
# Importing the EyeTrackerUser
from vision.eye_tracker import EyeTrackerUser
# Importing the HandTrackerUser
from vision.hand_tracker import HandTrackerUser
# Importing the StressDetector 
from core.stress_detector import StressDetector
# Importing the StateManagerUser
from core.state_manager import StateManagerUser
# Importing the RobotInterface
from robotics.robot_interface import RobotInterface
from .serial_reader import reading_sensors



# Here i will be creating the function 
def create_card(widget):
    card = QWidget() # Container widget to hold content with styling
    layout = QVBoxLayout(card) # Vertical layout inside the card
    layout.setContentsMargins(20, 12, 20, 12)  # Inner padding for neat spacing
    layout.addWidget(widget) # Add the passed widget to the card
    card.setStyleSheet("""
        background-color: #0F0F0F;
        border: 1px solid #2A3B5C;
        border-radius: 16px;
    """) # Dark themed card with rounded corners and border
    return card # Return the styled container



# Main UI class controlling the emotional awareness interface and logic
class EmotionInterfaceNeuroSense(QMainWindow):
    def __init__(self):
        super().__init__()
        # Window title and size setup
        self.setWindowTitle("Emotion aware system - NeuroSense")
        self.setGeometry(100, 100, 1280, 720)
        # Set background color and font for entire window
        self.setStyleSheet("background-color: #0F0F0F; font-family: 'Segoe UI';")

        # Session and gesture tracking flags
        self.fatigue_active = False # Whether fatigue alert is currently active
        self.latest_fatigue = False # Latest fatigue detection status
        self.session_started = False # Whether biometric session has started
        self.open_palm_counter = 0 # Counter for consecutive open palm frames
        self.required_palm_frames = 45 # Frames required to confirm open palm gesture (~1.5s)

        # Initialize hardware and processing modules
        self.camera = CameraStream() # Webcam stream for capturing frames
        self.eye_tracker = EyeTrackerUser() # Detects eye fatigue from frames
        self.hand_tracker = HandTrackerUser() # Detects hand gestures from frames
        self.stress_detector = StressDetector() # Analyzes sensor data for stress
        self.state_manager = StateManagerUser() # Tracks current emotional state
        self.robot = RobotInterface() # Interface to robot hardware or simulation

        # Audio feedback sounds for meditation and alerts
        self.meditation_sound = QSound("assets/meditation.wav")
        self.alert_sound = QSound("assets/alert.wav")

        # Build the user interface layout and widgets
        self._init_ui()

        # Timer to update camera frames and gaze detection ~30 FPS (33ms interval)
        self.frame_timer = QTimer()
        self.frame_timer.timeout.connect(self.updating_camera_and_eye)
        self.frame_timer.start(33)

        # Timer to update sensor readings every 3 seconds (due to sensor data lag)
        self.sensor_timer = QTimer()
        self.sensor_timer.timeout.connect(self.updating_sensorUser_data)
        self.sensor_timer.start(3000)

    # Setup all UI components and layout
    def _init_ui(self):
        # Fatigue alert label with emoji and message, initially hidden
        self.fatigue_alert_label = self._styled_label(
            "\U0001F634 Fatigue Detected\n\U0001F9D8 Start a calming breath or reset with \U0001F918",
            15, "#FFEB3B", bold=True
        )
        self.fatigue_alert_label.setAlignment(Qt.AlignCenter) # Center text alignment
        self.fatigue_alert_label.setVisible(False) # Hidden until fatigue detected

        # Camera feed display label with fixed size
        self.camera_label = QLabel()
        self.camera_label.setFixedSize(480, 320)
        camera_card = create_card(self.camera_label) # Styled container for camera

        # Instruction label prompting user to start session with open palm gesture
        self.start_prompt = QLabel("\u270B Hold open palm for 1.5 seconds to start system")
        self.start_prompt.setAlignment(Qt.AlignCenter)
        self.start_prompt.setStyleSheet("color: #CCCCCC; font-size: 14px;")
        start_card = create_card(self.start_prompt) # Styled container for prompt

        # Fatigue alert card container
        fatigue_card = create_card(self.fatigue_alert_label)

        # Left panel layout: camera feed, start prompt, and fatigue alert stacked vertically
        left_layout = QVBoxLayout()
        left_layout.addWidget(camera_card)
        left_layout.addWidget(start_card)
        left_layout.addWidget(fatigue_card)

        left_panel = QWidget()
        left_panel.setLayout(left_layout)


        # Here we will be importing Robot avatar animation using a GIF
        self.robot_Image = QLabel()
        self.robot_movie = QMovie("assets/robot_idle.gif")
        # setting the size of the avatar 
        self.robot_movie.setScaledSize(QSize(240, 240))
        self.robot_Image.setMovie(self.robot_movie)
        # setting the alignment 
        self.robot_Image.setAlignment(Qt.AlignCenter)
        # starting the actual animation 
        self.robot_movie.start()

        # Labeling for displaying emotional state, fatigue status, sensor data, and robot messages
        # i have used exteral tools such as stack overflow in getting coloiur s labels 
        self.stateMind_label = self._styled_label("\U0001F9E0 Emotional State: NORMAL", 15, "#4CAF50", bold=True)
        self.fatigue_label = self._styled_label("\U0001F634 Fatigue: Not detected", 13, "#FFB74D")
        self.data_label = self._styled_label("\U0001F4CA HR: -- bpm | GSR: -- | Temp: -- \u00b0C", 12, "#B0BEC5")
        self.robot_message = self._styled_label("\U0001F50A Monitoring fatigue and sensor data...", 13, "#90CAF9", italic=True)
        self.robot_message.setWordWrap(True) # Allow multi-line messages

        # Here, we will be using to list to get the data and stored to get thing for ploting
        self.hr_values, self.gsr_values, self.temp_values, self.timestamps = [], [], [], []

        # Setting up plots for heart rate, GSR, and temperature with custom colors and styles
        # plotting the first graph
        self.hr_plot = pg.PlotWidget(title="Heart Rate")
        # Setting up the colour, which is red as it is heart
        self.hr_curve = self.hr_plot.plot(pen=pg.mkPen('#FF5252', width=2))
        # setting up the GSR
        self.gsr_plot = pg.PlotWidget(title="GSR")
         # setting up the GSR colour 
        self.gsr_curve = self.gsr_plot.plot(pen=pg.mkPen('#40C4FF', width=2))
          # setting up the Tempature 
        self.temp_plot = pg.PlotWidget(title="Temperature")
          # setting up the colour of temoature graph
        self.temp_curve = self.temp_plot.plot(pen=pg.mkPen('#FFD740', width=2))

        # Configuring plot backgrounds, grid, axis colors, and fixed height together     
        for plot in [self.hr_plot, self.gsr_plot, self.temp_plot]:
            plot.setBackground("#0F0F0F")
            plot.showGrid(x=True, y=True)
            plot.setFixedHeight(90)
            plot.getAxis('left').setPen('gray')
            plot.getAxis('bottom').setPen('gray')
            plot.getAxis('left').setTextPen('gray')
            plot.getAxis('bottom').setTextPen('gray')

        # Vertical layout to stack the three sensor plots.
        # This will be done into the system where widget will be placed on the different location 
        graph_layout = QVBoxLayout()
        graph_layout.addWidget(self.hr_plot)
        graph_layout.addWidget(self.gsr_plot)
        graph_layout.addWidget(self.temp_plot)

        graph_container = QWidget()
        graph_container.setLayout(graph_layout)
        graph_container.setFixedHeight(270)
        graph_container.setStyleSheet("background-color: #0F0F0F; border: 1px solid #2E3A59; border-radius: 14px;")

        # Here we will be placing Right panel layout: robot avatar, state labels, messages
        right_layout = QVBoxLayout()
        for w in [self.robot_Image, self.stateMind_label, self.fatigue_label,
                  self.data_label, self.robot_message, graph_container]:
            right_layout.addWidget(create_card(w)) # wraping  each widget in a styled card

        right_panel = QWidget()
        right_panel.setLayout(right_layout)
        right_panel.setFixedWidth(520) # Here, we will be fixing the widget to stay consitent 

        # Main horizontal layout
        main_layout = QHBoxLayout()
        main_layout.addWidget(left_panel)
        main_layout.addWidget(right_panel)

        container = QWidget()
        container.setLayout(main_layout)
        self.setCentralWidget(container) # Set main window content here 

    #  function to create styled QLabel with specified font and color for it 
    def _styled_label(self, text, size=13, color="#0F0F0F", bold=False, italic=False): # setting up colour etc 
        label = QLabel(text)
        font = QFont("Segoe UI", size)
        font.setBold(bold) # Making it bold 
        font.setItalic(italic) # setting up the italic 
        label.setFont(font) # setting up the font size 
        label.setStyleSheet(f"color: {color};")
        return label # returning the label 

    # Here, we will be creating function which will Update camera frame, detect gestures, and update fatigue status
    def updating_camera_and_eye(self):
        frame = self.camera.get_frame()
        if frame is None or frame.size == 0:
            return # Skip if no frame available

        frame = cv2.resize(frame, (480, 320)) # Here we will be Resizing frame to fit display label

        # Here we will be getting detecting gestire and using rock sign 
        try:
            _, gesture, _ = self.hand_tracker.detecting_gesture(frame)
           # if rock sign 
            if gesture == "Rock Sign":
                # Reset session and UI states on Rock Sign gesture
                self.session_started = False # off the sesion
                self.fatigue_active = False
                self.latest_fatigue = False
                self.open_palm_counter = 0
                self.start_prompt.setVisible(True)
                self.start_prompt.setText("\u270B Hold open palm for 1.5 seconds to start system")
                self.robot_message.setText("\U0001F50A System reset")
                self.fatigue_alert_label.setVisible(False)
                self.meditation_sound.stop()
                print("Interface back to main menu.")
                self.showing_camera_frameUser(frame)
                return

        except Exception:
            pass # Ignore errors in gesture detection

        # If session not started, detect open palm gesture to start session
        if not self.session_started:
            try:
                _, gesture, _ = self.hand_tracker.detecting_gesture(frame)
                if gesture == "Open Palm":
                    self.open_palm_counter += 1 # Increment counter for consecutive frames
                    self.start_prompt.setText(f"\u270B Hold steady... ({self.open_palm_counter}/{self.required_palm_frames})")
                    if self.open_palm_counter >= self.required_palm_frames:
                        # Open palm held steady long enough, start session
                        self.session_started = True
                        self.start_prompt.setVisible(False)
                        self.robot_message.setText("\U0001F50A Biometric session is now active.")
                else:
                    # Reset counter if gesture not detected continuously
                    self.open_palm_counter = 0
                    self.start_prompt.setText("\u270B Hold open palm for 1.5 seconds to start system")
            except Exception:
                # Reset prompt text on detection error
                self.start_prompt.setText("\u270B Hold open palm for 1.5 seconds to start system")
            self.showing_camera_frameUser(frame)
            return

        # Once session started has been, perform fatigue detection via eye tracker
        is_fatigued = self.eye_tracker.detect_fatigueUser(frame)
        self.latest_fatigue = is_fatigued

        # Herem we will be updating teh label of the detected or no detected 
        fatigue_text = "Detected" if is_fatigued else "Not detected"
        #setting up the size 
        self.fatigue_label.setText(f"\U0001F634 Fatigue: {fatigue_text}")

        # Here we will be trigging the noise once it is trigger 
        if is_fatigued and not self.fatigue_active:
            self.fatigue_active = True
            self.meditation_sound.play() # Play calming sound
            self.alert_sound.play() # Play alert sound
            self.fatigue_alert_label.setVisible(True) # Show fatigue alert
        elif not is_fatigued and self.fatigue_active:
            self.fatigue_active = False
            self.meditation_sound.stop() # Stop meditation sound
            self.fatigue_alert_label.setVisible(False) # Hide fatigue alert

        # Display the processed camera frame in UI
        self.showing_camera_frameUser(frame)

    # Here we have created a function which Update sensor data display and analyze emotional state
    def updating_sensorUser_data(self):
        if not self.session_started:
            return # Skip updates if session not started

        # Reading sensor values from serial interface
        hr, gsr, temp = reading_sensors()
        # Updating sensor data label with latest readings
        self.data_label.setText(f"\U0001F4CA HR: {hr} bpm | GSR: {gsr} | Temp: {temp:.1f} \u00b0C")

        # Connected to list which we created before 
        self.hr_values.append(hr)
        self.gsr_values.append(gsr)
        self.temp_values.append(temp)
        self.timestamps.append(len(self.timestamps)) # Use index as timestamp

        # Here we will be keeoping all only 100 items of data 
        self.hr_values = self.hr_values[-100:]
        self.gsr_values = self.gsr_values[-100:]
        self.temp_values = self.temp_values[-100:]
        self.timestamps = self.timestamps[-100:]

        # Update sensor plots with new data
        self.hr_curve.setData(self.timestamps, self.hr_values)
        self.gsr_curve.setData(self.timestamps, self.gsr_values)
        self.temp_curve.setData(self.timestamps, self.temp_values)

        # Determine new emotional state: fatigue takes  over stress analysis
        new_state = "FATIGUED" if self.latest_fatigue else self.stress_detector.analyze(hr, gsr, temp)
        old_state = self.state_manager.get_state()
        self.state_manager.update_state(new_state)

        # Update UI if emotional state changed
        if new_state != old_state:
            color_map = {
                "NORMAL": "#4CAF50",
                "STRESSED": "#EF5350",
                "FATIGUED": "#FFA726"
            }
            color = color_map.get(new_state, "#4CAF50")
            self.stateMind_label.setText(f"\U0001F9E0 Emotional State: {new_state}")
            self.stateMind_label.setStyleSheet(f"color: {color}; font-weight: bold;")
            # Updating robot message based on state like stress fatigued or normal
            self.robot_message.setText({
                "STRESSED": "\U0001F50A Emergency protocol activated.",
                "FATIGUED": "\U0001F50A You look tired bro. Please take a break bro .",
                "NORMAL": "\U0001F50A  All good."
            }.get(new_state, "\U0001F50A i am Monitoring you"))

    # Converting OpenCV frame to QImage and display in camera QLabel
    def showing_camera_frameUser(self, frame):
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB) # Convert BGR to RGB color space
        qt_img = QImage(rgb.data, frame.shape[1], frame.shape[0], frame.strides[0], QImage.Format_RGB888)
        self.camera_label.setPixmap(QPixmap.fromImage(qt_img))

    # Here we will be creating fuunction to close as it can lag afterwards 
    def closingwindowEvent(self, event):
        self.camera.release() # stoping camera resource
        cv2.destroyAllWindows() # closig all of   OpenCV windows
        event.accept() #  close event
