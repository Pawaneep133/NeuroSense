# This is the script, it is made for the marker 
# The main role of this file, is to install all relevant package
# start the window, make the process much easy. 

# Just run the file, you can see a window poping up and that set.

# Here we are importing some of the, it is external comand 
import subprocess  
# acess to current python path 
import sys         
# checks if the current package is installed or not
import importlib.util  
import os

# List of required packages_installing for your out interface 
packages_installing = ["opencv-python", "pyqt5", "pyqtgraph"]

# Here we will be Looping through each package and installing it if it's missing
for pkg in packages_installing:
    # This part of code, i have to use Reference - google and stackoverflow in order to understand
    # Check if the package is installed by looking
    if importlib.util.find_spec(pkg.split("-")[0]) is None:
        # If not installed, it will be using pip to install it.
        # Pip need to installed in your computer
        subprocess.check_call([sys.executable, "-m", "pip", "install", pkg])

    # reference - Google, here we just finding main.py and running it 
    # you can copy path from man.py if it don't recognise 
    # So here just copy Path from main.py and place into this,like below it 
    main_RunningFile = "/Users/pawandeepsingh/Desktop/multimodal-emotion-system/main.py"
    main_path = os.path.join(os.path.dirname(__file__), "..", main_RunningFile)
    main_path = os.path.abspath(main_path)

# After it is done it automtically run the main.py where interface will be.
subprocess.run([sys.executable, main_path])
