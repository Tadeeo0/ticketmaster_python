import warnings
import logging
from PyQt5.QtWidgets import QMainWindow, QWidget, QVBoxLayout, QPushButton, QMessageBox, QLabel
from PyQt5.QtCore import Qt, QUrl
from PyQt5.QtGui import QFont
from PyQt5.QtWebEngineWidgets import QWebEngineView  
from teatro import TeatroWindow
from cine import CineWindow
from museo import MuseoWindow
from styles import GLASS_STYLE
from PyQt5.QtWidgets import QFrame


# Configurar logging
logging.basicConfig(level=logging.DEBUG, format="%(levelname)s: %(message)s")

class MenuPrincipal(QMainWindow):
    def __init__(self, usuario_actual=None):
        super().__init__()
        self.setStyleSheet(GLASS_STYLE)
        self.usuario_actual = usuario_actual  # <- Guardar el usuario logeado
        self.setWindowTitle("Sistema Ticketmaster")
        self.setFixedSize(400, 650)
        
        # Mostrar información del usuario
        self.labelTitulo = QLabel("Ticketmaster")
        self.labelTitulo.setObjectName("titulo")
        
        self.labelTitulo.setAlignment(Qt.AlignCenter)
        
        # Label para mostrar usuario actual
        if usuario_actual:
            self.labelUsuario = QLabel(f"Bienvenido: {usuario_actual['nombre']}")
            self.labelUsuario.setAlignment(Qt.AlignCenter)
        else:
            self.labelUsuario = QLabel("No hay usuario logeado")
            self.labelUsuario.setAlignment(Qt.AlignCenter)

        # Botones
        self.btnTeatro = QPushButton("Teatro")
        self.btnCine = QPushButton("Cine")
        self.btnMuseo = QPushButton("Museo")
        self.btnCreditos = QPushButton("Créditos")
        self.btnUbicaciones = QPushButton("Ubicaciones")
        self.btnAtencion = QPushButton("Atención a Clientes")
        self.btnSalir = QPushButton("Salir")

        # Layout principal
        central = QFrame()
        central.setObjectName("glassCard")
        layout = QVBoxLayout()
        layout.setSpacing(14)
        layout.setAlignment(Qt.AlignTop | Qt.AlignHCenter)
        
        layout.addWidget(self.labelTitulo)
        layout.addWidget(self.labelUsuario)  
        layout.addWidget(self.btnTeatro)
        layout.addWidget(self.btnCine)
        layout.addWidget(self.btnMuseo)
        layout.addWidget(self.btnCreditos)
        layout.addWidget(self.btnUbicaciones)
        layout.addWidget(self.btnAtencion)
        layout.addWidget(self.btnSalir)
        
        central.setLayout(layout)
        self.setCentralWidget(central)

        # Conexiones
        self.btnTeatro.clicked.connect(self.abrirTeatro)
        self.btnCine.clicked.connect(self.abrirCine)
        self.btnMuseo.clicked.connect(self.abrirMuseo)
        self.btnCreditos.clicked.connect(self.mostrarCreditos)
        self.btnUbicaciones.clicked.connect(self.mostrarUbicaciones)
        self.btnAtencion.clicked.connect(self.atencionClientes)
        self.btnSalir.clicked.connect(self.confirmarSalida)
        
        print("MenuPrincipal init - Usuario:", usuario_actual['nombre'] if usuario_actual else "None")
        self.show()

    # --- FUNCIONES PRINCIPALES ACTUALIZADAS ---

    def abrirTeatro(self):
        try:
            if not self.usuario_actual:
                QMessageBox.warning(self, "Error", "Debes iniciar sesión para acceder al teatro.")
                return
                
            logging.debug("Intentando abrir ventana de Teatro...")
            # Pasar el usuario actual al teatro
            self.teatro = TeatroWindow(
                nombre="Teatro Colón", 
                capacidad_total=2500, 
                obras=["Hamlet", "Romeo y Julieta", "La Traviata"],
                ventana_anterior=self,
                usuario_actual=self.usuario_actual  # <- Pasar usuario
            )
            self.teatro.show()
            self.hide()  # Ocultar menú principal
            logging.info("Ventana de Teatro abierta correctamente.")
        except Exception as e:
            warnings.warn("Error al abrir ventana de Teatro.")
            logging.error(f"Excepción capturada: {e}")

    def abrirCine(self):
        try:
            if not self.usuario_actual:
                QMessageBox.warning(self, "Error", "Debes iniciar sesión para acceder al cine.")
                return
                
            logging.debug("Intentando abrir ventana de Cine...")
            # Pasar el usuario actual al cine (necesitarás adaptar CineWindow)
            self.cine = CineWindow(ventana_anterior=self, usuario_actual=self.usuario_actual)  # <- Pasar usuario
            self.cine.show()
            self.hide()  # Ocultar menú principal
            logging.info("Ventana de Cine abierta correctamente.")
        except Exception as e:
            warnings.warn("Error al abrir ventana de Cine.")
            logging.error(f"Excepción capturada: {e}")

    def abrirMuseo(self):
        try:
            if not self.usuario_actual:
                QMessageBox.warning(self, "Error", "Debes iniciar sesión para acceder al museo.")
                return
                
            logging.debug("Intentando abrir ventana de Museo...")
            # Pasar el usuario actual al museo (necesitarás adaptar MuseoWindow)
            self.museo = MuseoWindow(ventana_anterior=self, usuario_actual=self.usuario_actual)  # <- Pasar usuario
            self.museo.show()
            self.hide()  # Ocultar menú principal
            logging.info("Ventana de Museo abierta correctamente.")
        except Exception as e:
            warnings.warn("Error al abrir ventana de Museo.")
            logging.error(f"Excepción capturada: {e}")

    def mostrarUbicaciones(self):
        try:
            logging.debug("Mostrando mapa de ubicaciones...")
            self.mapa = QMainWindow()
            self.mapa.setWindowTitle("Ubicaciones de sucursales")
            self.mapa.setFixedSize(800, 600)
            url = "https://www.google.com/maps/d/u/0/embed?mid=1ZuUWpuoF7xAj3n3R0st_r8rznTl1tL8&ehbc=2E312F"
            web = QWebEngineView()  # <- Ahora QWebEngineView ya está importado
            web.setUrl(QUrl(url))
            self.mapa.setCentralWidget(web)
            self.mapa.show()
            logging.info("Mapa mostrado correctamente.")
        except Exception as e:
            warnings.warn("Error al mostrar ubicaciones.")
            logging.error(f"Excepción capturada: {e}")

    def atencionClientes(self):
        try:
            logging.debug("Mostrando información de atención a clientes...")
            QMessageBox.information(
                self,
                "Atención a Clientes",
                "Teatro Colón: +54 11 5555-5555 / contacto@colon.com.ar\n"
                "Teatro de la Scala: +39 02 1234-5678 / info@scala.it\n"
                "Teatro Metropólitan: +52 55 1234-5678 / contacto@metropolitan.com.mx\n"
                "Cine: +52 55 8765-4321 / cine@ticketmaster.com\n"
                "Museo: +52 55 1122-3344 / museo@ticketmaster.com"
            )
            logging.info("Información de atención a clientes mostrada correctamente.")
        except Exception as e:
            warnings.warn("Error al mostrar atención a clientes.")
            logging.error(f"Excepción capturada: {e}")

    def confirmarSalida(self):
        logging.debug("Usuario intenta salir de la aplicación.")
        try:
            respuesta = QMessageBox.question(
                self,
                "Confirmar salida",
                "¿Deseas salir?",
                QMessageBox.Yes | QMessageBox.No
            )
            if respuesta == QMessageBox.Yes:
                logging.info("Usuario confirmó salida.")
                self.close()
            else:
                warnings.warn("El usuario canceló la salida.")
                logging.debug("Operación cancelada por el usuario.")
        except Exception as e:
            warnings.warn("Error al intentar cerrar la aplicación.")
            logging.error(f"Excepción capturada: {e}")

    def mostrarCreditos(self):
        try:
            logging.debug("Mostrando créditos del sistema...")
            QMessageBox.information(
                self,
                "Créditos",
                "Tadeo Pérez Diego\n218492296\nOctavo Semestre\nPruebas de Software"
            )
            logging.info("Créditos mostrados correctamente.")
        except Exception as e:
            warnings.warn("Error al mostrar créditos.")
            logging.error(f"Excepción capturada: {e}")