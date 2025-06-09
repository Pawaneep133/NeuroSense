from PyQt5.QtWidgets import QApplication
import sys
from ui.main_window import EmotionInterfaceNeuroSense

def main():
    app = QApplication(sys.argv)
    window = EmotionInterfaceNeuroSense()
    window.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()