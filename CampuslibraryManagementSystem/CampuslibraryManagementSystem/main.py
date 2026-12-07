import sys
from PyQt6.QtWidgets import QApplication
from GUI.main_window import MainWindow


app = QApplication(sys.argv)

window = MainWindow()
window.show()

sys.exit(app.exec())