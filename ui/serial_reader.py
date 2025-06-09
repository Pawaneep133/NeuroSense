# i have set the code into the adrunio IDE for getting the data, so we are getting data into the serial
# Here, we just create bridge by getting all of the data of serial, here 

# Here we will be importing the serial, which will help in retireving the data from serial mointor 
import serial  # Import the serial module to read data from the USB port

try:
    # Try to connect to the ESP32 device through the USB port at 115200  rate
    ser = serial.Serial('/dev/tty.usbserial-0001', 115200, timeout=1)
    print("connected to the esp32 ")
except Exception as e:
    # If connection fails, print an error and set ser to None
    print("failed", e)
    ser = None

# Here, we will be making an Function to read sensor data from the serial port
def reading_sensors():
    if ser is None:  # If not connected, return default zero values
        return 0, 0, 0.0

    try:
        line = ser.readline().decode('utf-8').strip()  # Here, we will be Readingh and clean one line of data
        if not line or line.count(',') != 2:  # Make sure it has exactly 3 values
            return 0, 0, 0.0

        # and here we will be spliting the actual data into different and converting it 
        hr_str, gsr_str, temp_str = line.split(',')
        hr = int(float(hr_str))      # Convert heart rate to integer
        gsr = int(float(gsr_str))    # Convert GSR to integer
        temp = float(temp_str)       # Temperature as float
        return hr, gsr, temp         # Return the values
    
    except Exception as e:
        # If something goes wrong while reading or converting, print error and return zeros
        print("Error", e)
        return 0, 0, 0.0