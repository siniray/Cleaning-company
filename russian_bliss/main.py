import sys
import os
from PyQt6.QtWidgets import QApplication
from db_manager import DBManager
from gui.main_window import MainWindow

def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    db = DBManager()
    win = MainWindow(db)
    win.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()