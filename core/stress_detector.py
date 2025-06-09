# Here, this is simple script which will be dectecting emotional if the person is stress, FATIGUED or normal

# Here we will be making te classs and pass it 
class StressDetector:
    def __init__(self):
        pass


# Here, we will be setting out the function
    def analyze(self, heart_rate, gsr, temperature):
        # if heart rate gsr and temapture less then this 
        if heart_rate > 100 and gsr > 0.7 and temperature < 36:
            # return STRESSED
            return "STRESSED"
        elif heart_rate < 60 and temperature > 37:
            # return FATIGUED
            return "FATIGUED"
        else:
            
            return "NORMAL"