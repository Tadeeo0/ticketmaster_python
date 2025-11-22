import re
import bcrypt
import traceback
from PyQt5.QtWidgets import (
    QWidget, QLabel, QLineEdit, QPushButton, QVBoxLayout, QMessageBox, QFrame
)
from PyQt5.QtGui import QColor
from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QGraphicsDropShadowEffect
import sqlite3
from styles import GLASS_STYLE


# ============================================================
#   CONEXIÓN A BD
# ============================================================
def conectar():
    try:
        conn = sqlite3.connect('ticketmaster.db')
        conn.row_factory = sqlite3.Row
        return conn
    except Exception as e:
        print(f"DEBUG: Error conectando a SQLite: {e}")
        return None


# ============================================================
#   REGISTRO — GLASSMORPHISM
# ============================================================
class RegistroWindow(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Ticketmaster – Crear cuenta")
        self.setFixedSize(700, 890)
        self.setStyleSheet(GLASS_STYLE)

        # ----------- TARJETA GLASS -----------
        card = QFrame()
        card.setObjectName("glassCard")

        sombra = QGraphicsDropShadowEffect()
        sombra.setBlurRadius(30)
        sombra.setXOffset(0)
        sombra.setYOffset(12)
        sombra.setColor(QColor(0, 0, 0, 110))
        card.setGraphicsEffect(sombra)

        # ----------- FORMULARIO -----------
        titulo = QLabel("Crear cuenta")
        titulo.setMinimumHeight(50)
        titulo.setObjectName("titulo")
        titulo.setAlignment(Qt.AlignCenter)
        titulo.setStyleSheet("""
            min-height: 30px;
            font-size: 26px;
            padding: 10px;
                """)

        lblNombre = QLabel("Nombre completo:")
        self.inputNombre = QLineEdit()
        self.inputNombre.setPlaceholderText("Ej: Juan Pérez")

        lblCurp = QLabel("CURP:")
        self.inputCurp = QLineEdit()
        self.inputCurp.setPlaceholderText("Ej: ABCD900101HDFRRLJ01")

        lblCorreo = QLabel("Correo electrónico:")
        self.inputCorreo = QLineEdit()
        self.inputCorreo.setPlaceholderText("ejemplo@correo.com")

        lblPass = QLabel("Contraseña:")
        self.inputPass = QLineEdit()
        self.inputPass.setEchoMode(QLineEdit.Password)
        self.inputPass.setPlaceholderText("8 caracteres: may., min., número, especial")
        
        lblPassConfirm = QLabel("Confirmar contraseña:")
        self.inputPassConfirm = QLineEdit()
        self.inputPassConfirm.setEchoMode(QLineEdit.Password)
        self.inputPassConfirm.setPlaceholderText("Repite la contraseña")
        
        self.btnAyuda = QPushButton("Ayuda")
        self.btnAyuda.clicked.connect(self.mostrar_ayuda)

        btnRegistrar = QPushButton("Crear cuenta")
        btnRegistrar.clicked.connect(self.registrar_usuario)

        # ----------- LAYOUT DEL CARD -----------
        cardLayout = QVBoxLayout()
        cardLayout.setContentsMargins(50, 45, 50, 45)
        cardLayout.setSpacing(20)

        cardLayout.addWidget(titulo)
        cardLayout.addSpacing(10)
        cardLayout.addWidget(lblNombre)
        cardLayout.addWidget(self.inputNombre)
        cardLayout.addWidget(lblCurp)
        cardLayout.addWidget(self.inputCurp)
        cardLayout.addWidget(lblCorreo)
        cardLayout.addWidget(self.inputCorreo)
        cardLayout.addWidget(lblPass)
        cardLayout.addWidget(self.inputPass)
        cardLayout.addWidget(lblPassConfirm)
        cardLayout.addWidget(self.inputPassConfirm)
        cardLayout.addSpacing(20)
        cardLayout.addWidget(btnRegistrar)
        cardLayout.addWidget(self.btnAyuda)

        card.setLayout(cardLayout)

        # ----------- LAYOUT PRINCIPAL -----------
        layout = QVBoxLayout()
        layout.addStretch()
        layout.addWidget(card, alignment=Qt.AlignCenter)
        layout.addStretch()

        self.setLayout(layout)

    # ============================================================
    #   PROCESO DE REGISTRO
    # ============================================================
    def registrar_usuario(self):
        nombre = self.inputNombre.text().strip()
        curp = self.inputCurp.text().strip().upper()
        correo = self.inputCorreo.text().strip()
        password = self.inputPass.text().strip()

        print(f"DEBUG: Intentando registrar - CURP: {curp}, Email: {correo}")

        if not all([nombre, curp, correo, password]):
            QMessageBox.warning(self, "Campos vacíos", "Por favor completa todos los campos.")
            return

        # Validación CURP
        curp_regex = r"^[A-Z]{4}\d{6}[A-Z]{6}[A-Z0-9]{1,3}$"
        if not re.fullmatch(curp_regex, curp):
            QMessageBox.warning(
                self,
                "Error en CURP",
                "La CURP ingresada no tiene un formato válido.\n"
                "Formato esperado: 4 letras + 6 números + 6 letras + 1-3 caracteres"
            )
            return

        # Validación contraseña
        pass_regex = r"^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[@#$%&!]).{8}$"
        if not re.fullmatch(pass_regex, password):
            QMessageBox.warning(
                self, "Contraseña inválida",
                "Debe contener exactamente 8 caracteres con:\n"
                "• 1 mayúscula\n• 1 minúscula\n• 1 número\n• 1 símbolo (@#$%&!)"
            )
            return

        pass_confirm = self.inputPassConfirm.text().strip()
        
        if password != pass_confirm:
            QMessageBox.warning(self, "Contraseñas diferentes", "Las contraseñas no coinciden.\nAsegúrate de escribirlas igual.")
            return
        
        hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt())

        conn = conectar()
        if not conn:
            QMessageBox.critical(self, "Error", "No se pudo conectar a la base de datos.")
            return

        cursor = conn.cursor()
        try:
            # validar CURP repetida
            cursor.execute("SELECT id FROM usuarios WHERE curp = ?", (curp,))
            if cursor.fetchone():
                QMessageBox.warning(self, "Error", "Esta CURP ya está registrada.")
                return

            # validar correo repetido
            cursor.execute("SELECT id FROM usuarios WHERE correo = ?", (correo,))
            if cursor.fetchone():
                QMessageBox.warning(self, "Error", "Este correo ya está registrado.")
                return

            cursor.execute(
                "INSERT INTO usuarios (nombre, curp, correo, contrasena) VALUES (?, ?, ?, ?)",
                (nombre, curp, correo, hashed)
            )
            conn.commit()

            print(f"DEBUG: Usuario registrado exitosamente: {curp}")
            QMessageBox.information(self, "Registro exitoso", "Usuario registrado correctamente.")
            self.close()

        except Exception as e:
            print("DEBUG:", traceback.format_exc())
            QMessageBox.critical(self, "Error", f"No se pudo registrar al usuario.\n{e}")

        finally:
            cursor.close()
            conn.close()

    def mostrar_ayuda(self):
            mensaje = (
                "🔍 *Requisitos del CURP:*\n"
                "• Debe tener exactamente 19 caracteres\n"
                "• Solo letras mayúsculas y números\n"
                "• ormato esperado: 4 letras + 6 números + 6 letras + 1-3 caracteres"
            
                "🔐 *Requisitos de la contraseña:*\n"
                "• Debe contener exactamente 8 caracteres\n"
                "• Al menos:\n"
                "   - 1 mayúscula\n"
                "   - 1 minúscula\n"
                "   - 1 número\n"
                "   - 1 símbolo (@#$%&!)\n"
                "• Sin espacios"
            )

            QMessageBox.information(
                self,
                "Ayuda de Registro",
                mensaje
            )
