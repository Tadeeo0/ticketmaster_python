import re
import threading
from PyQt5.QtWidgets import (
    QWidget, QLabel, QLineEdit, QPushButton, QVBoxLayout, QMessageBox, QFrame
)
from PyQt5.QtCore import Qt, pyqtSignal, QObject
from PyQt5.QtGui import QColor
from PyQt5.QtWidgets import QGraphicsDropShadowEffect
from menu import MenuPrincipal
from registro import RegistroWindow
import bcrypt
import sqlite3
import traceback
from styles import GLASS_STYLE


# ============================================================
#   CONEXIÓN A BD
# ============================================================
def conectar():
    try:
        conn = sqlite3.connect('ticketmaster.db')
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()

        cur.execute("""
            CREATE TABLE IF NOT EXISTS usuarios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                curp TEXT UNIQUE NOT NULL,
                correo TEXT UNIQUE NOT NULL,
                contrasena BLOB NOT NULL
            )
        """)

        cur.execute("SELECT COUNT(*) FROM usuarios WHERE curp='ABCD900101HDFRRLJ01'")
        if cur.fetchone()[0] == 0:
            hashed = bcrypt.hashpw("Abc123!@".encode(), bcrypt.gensalt())
            cur.execute(
                "INSERT INTO usuarios(nombre, curp, correo, contrasena) VALUES (?, ?, ?, ?)",
                ("Usuario Prueba", "ABCD900101HDFRRLJ01", "usuario@prueba.com", hashed)
            )
            conn.commit()

        return conn

    except Exception as e:
        print("Error DB:", e)
        print(traceback.format_exc())
        return None


# ============================================================
#   WORKER
# ============================================================
class DatabaseWorker(QObject):
    finished = pyqtSignal(object)
    error = pyqtSignal(str)

    def __init__(self, curp, password):
        super().__init__()
        self.curp = curp
        self.password = password
        

    def run(self):
        try:
            db = conectar()
            if not db:
                self.error.emit("Error al conectar con la base de datos")
                return

            cur = db.cursor()
            cur.execute("SELECT * FROM usuarios WHERE curp=?", (self.curp,))
            user = cur.fetchone()

            if not user:
                self.error.emit("Usuario no encontrado")
                return

            if not bcrypt.checkpw(self.password.encode(), user["contrasena"]):
                self.error.emit("Contraseña incorrecta")
                return

            self.finished.emit(dict(user))

        except Exception as e:
            self.error.emit(f"Error: {e}")


# ============================================================
#   LOGIN — GLASSMORPHISM BIG SUR
# ============================================================
class LoginWindow(QWidget):
    
    
    
    def __init__(self, app=None):
        super().__init__()
        
        

        self.intentos = 3
        self.setWindowTitle("Ticketmaster – Iniciar sesión")
        self.setFixedSize(600, 600)
        self.setStyleSheet(GLASS_STYLE)

        # ---------- TARJETA GLASS ----------
        card = QFrame()
        card.setObjectName("glassCard")

        sombra = QGraphicsDropShadowEffect()
        sombra.setBlurRadius(35)
        sombra.setXOffset(0)
        sombra.setYOffset(15)
        sombra.setColor(QColor(0, 0, 0, 90))
        card.setGraphicsEffect(sombra)

        # ---------- FORMULARIO ----------
        titulo = QLabel("Ticketmaster")
        titulo.setObjectName("titulo")
        titulo.setAlignment(Qt.AlignCenter)

        lblUser = QLabel("CURP:")
        self.inputUser = QLineEdit()

        lblPass = QLabel("Contraseña:")
        self.inputPass = QLineEdit()
        self.inputPass.setEchoMode(QLineEdit.Password)

        btnLogin = QPushButton("Iniciar sesión")
        btnLogin.clicked.connect(self.validar)

        btnCrear = QPushButton("Crear cuenta")
        btnCrear.clicked.connect(self.abrir_registro)

        cardLayout = QVBoxLayout()
        cardLayout.setContentsMargins(40, 40, 40, 40)
        cardLayout.setSpacing(18)

        cardLayout.addWidget(titulo)
        cardLayout.addSpacing(10)
        cardLayout.addWidget(lblUser)
        cardLayout.addWidget(self.inputUser)
        cardLayout.addWidget(lblPass)
        cardLayout.addWidget(self.inputPass)
        cardLayout.addSpacing(15)
        cardLayout.addWidget(btnLogin)
        cardLayout.addWidget(btnCrear)

        card.setLayout(cardLayout)

        layout = QVBoxLayout()
        layout.addStretch()
        layout.addWidget(card, alignment=Qt.AlignCenter)
        layout.addStretch()

        self.setLayout(layout)

        self.inputUser.returnPressed.connect(btnLogin.animateClick)
        self.inputPass.returnPressed.connect(btnLogin.animateClick)


    # ========== LÓGICA ==========
    
    def showEvent(self, event):
        super().showEvent(event)
        self.centrar_ventana()

    
    def abrir_registro(self):
        self.registro = RegistroWindow()
        self.registro.show()

    def validar(self):
        user = self.inputUser.text().strip()
        pw = self.inputPass.text().strip()

        if not user or not pw:
            QMessageBox.warning(self, "Error", "Complete todos los campos.")
            return

        pattern_curp = r"^[A-Z]{4}\d{6}[A-Z]{6}[A-Z0-9]{3}$"
        pattern_pw = r"^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[@#$%&!]).{8}$"

        if not re.fullmatch(pattern_curp, user):
            self.errorIntento("CURP inválida.")
            return

        if not re.fullmatch(pattern_pw, pw):
            self.errorIntento("Contraseña inválida.")
            return

        self.worker = DatabaseWorker(user, pw)
        self.worker.finished.connect(self.loginOK)
        self.worker.error.connect(self.loginFail)

        threading.Thread(target=self.worker.run, daemon=True).start()

    def errorIntento(self, msg):
        self.intentos -= 1
        QMessageBox.warning(self, "Error", f"{msg}\nIntentos restantes: {self.intentos}")
        if self.intentos <= 0:
            QMessageBox.critical(self, "Bloqueado", "Demasiados intentos.")
            self.close()

    def loginOK(self, data):
        QMessageBox.information(self, "Bienvenido", f"Hola {data['nombre']}!")
        self.menu = MenuPrincipal(usuario_actual=data)
        self.menu.show()
        self.hide()

    def loginFail(self, msg):
        self.errorIntento(msg)
        
    def centrar_ventana(self):
        qr = self.frameGeometry()
        cp = self.screen().availableGeometry().center()
        qr.moveCenter(cp)
        self.move(qr.topLeft())

    def verificar_credenciales(self, curp, password):
        try:
            db = conectar()
            if not db:
                return False

            cur = db.cursor()
            cur.execute("SELECT * FROM usuarios WHERE curp=?", (curp,))
            user = cur.fetchone()

            if not user:
                return False

            return bcrypt.checkpw(password.encode(), user["contrasena"])

        except Exception:
            return False
