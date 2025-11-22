import sys
import logging
from PyQt5.QtWidgets import QApplication
from login import LoginWindow  

if __name__ == "__main__":
    logging.basicConfig(level=logging.DEBUG, format="%(levelname)s: %(message)s")
    logging.debug("Iniciando aplicación...")

    app = QApplication(sys.argv)

    login_window = LoginWindow(app)
    login_window.show()
    logging.debug("Ventana Login creada, mostrando...")

    app.exec_()
