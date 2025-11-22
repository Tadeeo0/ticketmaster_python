from PyQt5.QtWidgets import (
    QWidget, QLabel, QComboBox, QSpinBox, QLineEdit, QPushButton, 
    QVBoxLayout, QMessageBox, QInputDialog
)
import re
import sqlite3
from datetime import datetime, timedelta
from whatsapp_sender import enviar_boleto_whatsapp
from gestion_asientos import GestionAsientos  # IMPORTAR EL SISTEMA DE ASIENTOS
from styles import GLASS_STYLE
from PyQt5.QtWidgets import QFrame


# ==================== SISTEMA DE TRANSACCIONES ====================
def conectar():
    try:
        conn = sqlite3.connect('ticketmaster.db')
        conn.row_factory = sqlite3.Row
        return conn
    except Exception as e:
        print(f"DEBUG: Error conectando a SQLite: {e}")
        return None

class GestionCompras:
    @staticmethod
    def registrar_transaccion(usuario_id, tipo_evento, nombre_evento, ubicacion, cantidad_boletos, 
                             metodo_pago, total_pagado, detalles, estado="confirmado"):
        """Registra una nueva transacción en la base de datos"""
        try:
            conn = conectar()
            if not conn:
                return False, "Error de conexión a la BD"
            
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO transacciones 
                (usuario_id, tipo_evento, nombre_evento, ubicacion, cantidad_boletos, 
                 metodo_pago, total_pagado, estado, detalles)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (usuario_id, tipo_evento, nombre_evento, ubicacion, cantidad_boletos, 
                  metodo_pago, total_pagado, estado, detalles))
            
            transaccion_id = cursor.lastrowid
            conn.commit()
            cursor.close()
            conn.close()
            
            return True, f"Transacción registrada exitosamente. ID: {transaccion_id}"
            
        except Exception as e:
            return False, f"Error al registrar transacción: {e}"

class MuseoWindow(QWidget):
    def __init__(self, ventana_anterior=None, usuario_actual=None):
        super().__init__()
        self.setWindowTitle("Museo - Ticketmaster")
        self.setFixedSize(450, 700)
        self.setStyleSheet(GLASS_STYLE)


        self.ventana_anterior = ventana_anterior
        self.usuario_actual = usuario_actual

        fondo = QFrame()
        fondo.setObjectName("glassCard")

        layout_principal = QVBoxLayout()
        fondo.setLayout(layout_principal)

        main_layout = QVBoxLayout(self)
        main_layout.addWidget(fondo)
        main_layout.setContentsMargins(0, 0, 0, 0)

        layout = layout_principal

        # Mostrar usuario actual
        if self.usuario_actual:
            lbl_usuario = QLabel(f"Usuario: {self.usuario_actual['nombre']}")
            lbl_usuario.setStyleSheet("font-weight: bold; color: #0078D7;")
            layout.addWidget(lbl_usuario)

        # Museos existentes
        layout.addWidget(QLabel("Seleccione el museo:"))
        self.comboMuseo = QComboBox()
        self.museos = [
            ("Museo del Louvre (Paris)", 5000, 25),
            ("Museo Metropolitano (NY)", 4000, 30),
            ("Museo Vaticano (Roma)", 3000, 35),
            ("Museo Nacional de Antropología (CDMX)", 3500, 100),
            ("Museu Nacional d'Art de Catalunya (Barcelona)", 2500, 20)
        ]
        for museo, _, precio in self.museos:
            self.comboMuseo.addItem(f"{museo} - ${precio}", museo)
        layout.addWidget(self.comboMuseo)

        # Etiqueta para mostrar precio base actual
        self.lblPrecioBase = QLabel("Precio base: $25")
        self.lblPrecioBase.setStyleSheet("font-weight: bold; color: #2E8B57; padding: 5px;")
        layout.addWidget(self.lblPrecioBase)

        # Tipo de entrada
        layout.addWidget(QLabel("Tipo de entrada:"))
        self.comboEntrada = QComboBox()
        self.entradas = {
            "General": 0,
            "Visita Guiada": 15,
            "Tour Especial": 25,
            "Acceso a Exposiciones Temporales": 20,
            "Experiencia VIP": 50
        }
        for entrada, extra in self.entradas.items():
            self.comboEntrada.addItem(f"{entrada} (+${extra})" if extra > 0 else f"{entrada} (+$0)", entrada)
        layout.addWidget(self.comboEntrada)

        # FECHAS - EXCLUYENDO DOMINGOS Y LUNES
        layout.addWidget(QLabel("Seleccione la fecha:"))
        self.comboFecha = QComboBox()
        
        # Generar fechas disponibles (próximos 7 días, EXCLUYENDO DOMINGOS Y LUNES)
        hoy = datetime.now()
        fechas_disponibles = []
        for i in range(1, 8):
            fecha = hoy + timedelta(days=i)
            if fecha.weekday() not in [0, 6]:  # Excluir domingos (6) y lunes (0)
                fecha_str = fecha.strftime("%d/%m/%Y")
                dia_semana = fecha.strftime("%A")
                fechas_disponibles.append(f"{fecha_str} ({dia_semana})")
        
        self.comboFecha.addItems(fechas_disponibles)
        layout.addWidget(self.comboFecha)

        # Horario
        layout.addWidget(QLabel("Seleccione el horario:"))
        self.comboHora = QComboBox()
        horarios = [f"{h}:00" for h in range(9, 18)]  # 9am a 5pm
        for hora in horarios:
            self.comboHora.addItem(hora)
        layout.addWidget(self.comboHora)

        # Cantidad de boletos
        layout.addWidget(QLabel("Cantidad de boletos (max 6):"))
        self.spinBoletos = QSpinBox()
        self.spinBoletos.setRange(1, 6)
        layout.addWidget(self.spinBoletos)

        # Etiqueta para mostrar precio total estimado
        self.lblPrecioTotal = QLabel("Total estimado: $0")
        self.lblPrecioTotal.setStyleSheet("font-weight: bold; color: #FF6B35; padding: 5px;")
        layout.addWidget(self.lblPrecioTotal)

        # Botón Comprar
        self.btnComprar = QPushButton("Comprar")
        self.btnComprar.clicked.connect(self.comprar)
        layout.addWidget(self.btnComprar)

        # Botón Regresar
        self.btnRegresar = QPushButton("Regresar")
        self.btnRegresar.clicked.connect(self.regresar)
        layout.addWidget(self.btnRegresar)

        self.setLayout(layout)

        # Conectar señales para actualizar precios en tiempo real
        self.comboMuseo.currentIndexChanged.connect(self.actualizar_precio_base)
        self.comboEntrada.currentIndexChanged.connect(self.actualizar_precio_total)
        self.spinBoletos.valueChanged.connect(self.actualizar_precio_total)
        self.comboFecha.currentTextChanged.connect(self.verificar_disponibilidad)

        # Inicializar precios
        self.actualizar_precio_base()
        self.actualizar_precio_total()

    def obtener_fecha_hora_actual(self):
        """Obtiene la fecha y hora actuales en formato para la BD"""
        fecha_texto = self.comboFecha.currentText()
        fecha_evento = fecha_texto.split(" ")[0]  # Extraer solo la fecha (DD/MM/YYYY)
        hora_evento = self.comboHora.currentText()
        
        return fecha_evento, hora_evento

    def es_dia_cerrado(self, fecha_texto):
        """Verifica si la fecha seleccionada es domingo o lunes"""
        try:
            # Extraer la fecha del texto (formato: "DD/MM/YYYY (DíaSemana)")
            fecha_str = fecha_texto.split(" ")[0]
            dia = datetime.strptime(fecha_str, "%d/%m/%Y")
            return dia.weekday() in [0, 6]  # 0 = Lunes, 6 = Domingo
        except:
            return False

    def validar_paypal(self):
        """Valida los datos para PayPal"""
        correo, ok = QInputDialog.getText(self, "PayPal", "Correo electrónico de PayPal:")
        if not ok or not correo:
            return False, None, "Debe ingresar un correo electrónico"
        
        # Validación de correo
        if "@" not in correo or "." not in correo:
            return False, None, "Formato de correo inválido"
        
        codigo, ok = QInputDialog.getText(self, "PayPal", "Código de confirmación (6 dígitos):")
        if not ok or not codigo.isdigit() or len(codigo) != 6:
            return False, None, "El código debe tener exactamente 6 dígitos"
        
        detalles_pago = f"PayPal - Correo: {correo} - Código: {codigo}"
        return True, detalles_pago, ""

    def validar_tarjeta(self, metodo):
        """Valida los datos para tarjeta de credito/debito"""
        numero_tarjeta, ok = QInputDialog.getText(self, metodo, "Número de tarjeta (16 dígitos):")
        if not ok or not numero_tarjeta.isdigit() or len(numero_tarjeta) != 16:
            return False, None, "El número de tarjeta debe tener exactamente 16 dígitos"
        
        # Enmascarar número de tarjeta para mostrar solo ultimos 4 dígitos
        tarjeta_enmascarada = f"**** **** **** {numero_tarjeta[-4:]}"
        
        cvv, ok = QInputDialog.getText(self, metodo, "CVV (3 dígitos):")
        if not ok or not cvv.isdigit() or len(cvv) != 3:
            return False, None, "El CVV debe tener exactamente 3 dígitos"
        
        fecha_vencimiento, ok = QInputDialog.getText(self, metodo, "Fecha de vencimiento (MM/YY):")
        if not ok:
            return False, None, "Debe ingresar la fecha de vencimiento"
        
        # Validar formato de fecha MM/YY
        if not re.match(r'^\d{2}/\d{2}$', fecha_vencimiento):
            return False, None, "Formato de fecha inválido. Use MM/YY"
        
        # Validar que el mes esté entre 01 y 12
        mes, año = fecha_vencimiento.split('/')
        if not (1 <= int(mes) <= 12):
            return False, None, "Mes inválido. Debe ser entre 01 y 12"
        
        detalles_pago = f"{metodo} - Tarjeta: {tarjeta_enmascarada} - Vence: {fecha_vencimiento}"
        return True, detalles_pago, ""

    def procesar_pago(self, metodo):
        """Procesa el pago según el método seleccionado"""
        if metodo == "PayPal":
            return self.validar_paypal()
        else:  # Tarjeta de débito o crédito
            return self.validar_tarjeta(metodo)

    def obtener_boletos_vendidos(self, nombre_museo, fecha_evento):
        """Obtiene la cantidad de boletos vendidos para un museo y fecha específicos desde transacciones"""
        try:
            conn = conectar()
            if not conn:
                return 0
            
            cursor = conn.cursor()
            
            # Buscar transacciones para este museo y fecha
            cursor.execute('''
                SELECT SUM(cantidad_boletos) as total_vendidos
                FROM transacciones 
                WHERE nombre_evento LIKE ? 
                AND detalles LIKE ?
                AND estado = 'confirmado'
            ''', (f'%{nombre_museo}%', f'%Fecha: {fecha_evento}%'))
            
            resultado = cursor.fetchone()
            total_vendidos = resultado['total_vendidos'] if resultado['total_vendidos'] else 0
            
            cursor.close()
            conn.close()
            
            return total_vendidos
            
        except Exception as e:
            print(f"Error al obtener boletos vendidos: {e}")
            return 0

    def verificar_disponibilidad(self):
        """Verifica y muestra la disponibilidad actual"""
        museo_index = self.comboMuseo.currentIndex()
        if museo_index < 0:
            return
            
        nombre_museo, capacidad_total, _ = self.museos[museo_index]
        fecha_evento, _ = self.obtener_fecha_hora_actual()
        
        boletos_vendidos = self.obtener_boletos_vendidos(nombre_museo, fecha_evento)
        boletos_disponibles = capacidad_total - boletos_vendidos
        
        # Actualizar el máximo de boletos que se pueden comprar
        self.spinBoletos.setMaximum(min(6, boletos_disponibles))
        
        # Mostrar disponibilidad en la etiqueta de precio total
        if boletos_disponibles <= 0:
            self.lblPrecioTotal.setText(f"❌ AGOTADO para {fecha_evento}")
            self.lblPrecioTotal.setStyleSheet("font-weight: bold; color: #FF0000; padding: 5px;")
            self.btnComprar.setEnabled(False)
        else:
            self.lblPrecioTotal.setText(f"Total estimado: $0 | Disponibles: {boletos_disponibles}")
            self.lblPrecioTotal.setStyleSheet("font-weight: bold; color: #FF6B35; padding: 5px;")
            self.btnComprar.setEnabled(True)
            self.actualizar_precio_total()

    def actualizar_precio_base(self):
        """Actualiza la etiqueta del precio base cuando se cambia de museo"""
        museo_index = self.comboMuseo.currentIndex()
        _, _, precio_base = self.museos[museo_index]
        self.lblPrecioBase.setText(f"Precio base: ${precio_base}")
        self.verificar_disponibilidad()
        self.actualizar_precio_total()

    def actualizar_precio_total(self):
        """Actualiza la etiqueta del precio total estimado"""
        museo_index = self.comboMuseo.currentIndex()
        tipo_entrada = self.comboEntrada.currentData()
        boletos = self.spinBoletos.value()

        _, _, precio_base = self.museos[museo_index]
        extra_entrada = self.entradas[tipo_entrada]
        precio_unitario = precio_base + extra_entrada
        total = boletos * precio_unitario

        # Actualizar etiqueta manteniendo información de disponibilidad
        texto_actual = self.lblPrecioTotal.text()
        if "Disponibles:" in texto_actual:
            disponible_texto = texto_actual.split("|")[1] if "|" in texto_actual else ""
            self.lblPrecioTotal.setText(f"Total estimado: ${total} | {disponible_texto}")
        else:
            self.lblPrecioTotal.setText(f"Total estimado: ${total}")

    def comprar(self):
        # Validar que hay usuario logeado
        if not self.usuario_actual:
            QMessageBox.critical(self, "Error", "No hay usuario logeado")
            return

        museo_index = self.comboMuseo.currentIndex()
        fecha_evento, hora_evento = self.obtener_fecha_hora_actual()
        fecha_texto = self.comboFecha.currentText()
        tipo_entrada = self.comboEntrada.currentData()
        boletos = self.spinBoletos.value()

        nombre_museo, capacidad_total, precio_base = self.museos[museo_index]
        extra_entrada = self.entradas[tipo_entrada]
        precio_unitario = precio_base + extra_entrada

        # Validar que no sea domingo o lunes
        if self.es_dia_cerrado(fecha_texto):
            QMessageBox.warning(self, "Cerrado", "El museo está cerrado los DOMINGOS y LUNES.")
            return

        # Verificar disponibilidad basada en la BD
        boletos_vendidos = self.obtener_boletos_vendidos(nombre_museo, fecha_evento)
        boletos_disponibles = capacidad_total - boletos_vendidos

        if boletos > boletos_disponibles:
            QMessageBox.warning(
                self, "Sin capacidad",
                f"Solo quedan {boletos_disponibles} boletos para {fecha_evento}."
            )
            self.verificar_disponibilidad()
            return

        # Solicitar teléfono
        telefono, ok = QInputDialog.getText(self, "Confirmación", "Número de teléfono (10 dígitos):")
        if not ok or not telefono.isdigit() or len(telefono) != 10:
            QMessageBox.warning(self, "Error", "El teléfono debe tener 10 dígitos.")
            return

        # Método de pago
        metodo, ok = QInputDialog.getItem(
            self, "Pago", "Método:",
            ["Tarjeta de débito", "Tarjeta de crédito", "PayPal"],
            0, False
        )
        if not ok:
            QMessageBox.warning(self, "Error", "Debes seleccionar un método de pago.")
            return

        # Procesar pago
        exito_pago, detalles_pago, mensaje_error = self.procesar_pago(metodo)
        if not exito_pago:
            QMessageBox.warning(self, "Error en pago", mensaje_error)
            return

        total = boletos * precio_unitario

        # ======================================================
        # 🔥 1. ENVIAR WHATSAPP PRIMERO
        # ======================================================
        codigo_confirmacion = f"MUS{datetime.now():%Y%m%d%H%M%S}"

        mensaje = (
            f"🏛️ *Ticketmaster - Confirmación de Compra*\n\n"
            f"👤 *Usuario:* {self.usuario_actual['nombre']}\n"
            f"🎨 *Museo:* {nombre_museo}\n"
            f"🎫 *Entrada:* {tipo_entrada}\n"
            f"📅 *Fecha:* {fecha_evento}\n"
            f"⏰ *Hora:* {hora_evento}\n"
            f"🧍‍♂️ *Boletos:* {boletos}\n"
            f"💵 *Unitario:* ${precio_unitario}\n"
            f"💳 *Pago:* {detalles_pago}\n"
            f"💰 *Total:* ${total}\n"
            f"🔢 *Código:* {codigo_confirmacion}\n"
            f"Estado: *Confirmado* ✅\n\n"
            f"Gracias por tu compra 🎉"
        )

        print("DEBUG: Enviando WhatsApp…")
        resultado_wp = enviar_boleto_whatsapp(telefono, mensaje)

        if resultado_wp == "numero_sin_whatsapp":
            QMessageBox.critical(
                self,
                "Número inválido",
                "❌ El número ingresado NO tiene WhatsApp habilitado.\nLa compra fue cancelada."
            )
            return

        if resultado_wp is not True:
            QMessageBox.critical(
                self,
                "❌ Error en el envío",
                "No se pudo enviar el boleto por WhatsApp.\nLa compra fue cancelada."
            )
            return

        print("DEBUG: WhatsApp enviado correctamente.")

        # ======================================================
        # ✔ 2. REGISTRAR BD SOLO SI WHATSAPP FUE EXITOSO
        # ======================================================
        detalles = (
            f"Museo: {nombre_museo} | Entrada: {tipo_entrada} | "
            f"Fecha: {fecha_evento} | Hora: {hora_evento} | "
            f"Boletos: {boletos} | Telefono: {telefono} | Pago: {detalles_pago}"
        )

        exito, msg = GestionCompras.registrar_transaccion(
            usuario_id=self.usuario_actual['id'],
            tipo_evento="museo",
            nombre_evento=f"{nombre_museo} - {tipo_entrada}",
            ubicacion=nombre_museo.split("(")[-1].replace(")", ""),
            cantidad_boletos=boletos,
            metodo_pago=metodo,
            total_pagado=total,
            detalles=detalles,
            estado="confirmado"
        )

        if not exito:
            QMessageBox.critical(self, "Error", msg)
            return

        # ======================================================
        # 🎉 3. POPUP FINAL
        # ======================================================
        QMessageBox.information(
            self,
            "Compra realizada",
            f"🏛️ MUSEO: {nombre_museo}\n"
            f"📅 Fecha: {fecha_texto}\n"
            f"⏰ Hora: {hora_evento}\n"
            f"🎫 Boletos: {boletos}\n"
            f"💵 Total: ${total}\n"
            f"📲 WhatsApp enviado correctamente\n"
            f"📝 Transacción registrada en la BD\n"
            f"✅ Estado: CONFIRMADO"
        )

        self.verificar_disponibilidad()

    def regresar(self):
        if self.ventana_anterior:
            self.ventana_anterior.show()
        self.close()

