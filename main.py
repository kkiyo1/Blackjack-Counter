import sys
import traceback
from PyQt6.QtWidgets import QApplication
from ui.main_window import MainWindow
from utils.license import LicenseManager

def main():
    app = QApplication(sys.argv)

    if not LicenseManager.verify_license():
        sys.exit(0)

    window = MainWindow()
    window.show()
    sys.exit(app.exec())

if __name__ == '__main__':
    try:
        main()
    except Exception as e:
        with open("crash.txt", "w", encoding="utf-8") as f:
            f.write(traceback.format_exc())
        input("Программа упала. Нажми Enter для выхода...")