from PyQt5.QtWidgets import (
    QWidget, QLabel, QComboBox, QPushButton, QGridLayout, QMessageBox,
    QVBoxLayout, QApplication, QScrollArea, QInputDialog, QLineEdit
)
from PyQt5.QtCore import Qt
import sys, re
import sqlite3
from datetime import datetime, timedelta
from whatsapp_sender import enviar_boleto_whatsapp
from gestion_asientos import GestionAsientos
from PyQt5.QtWidgets import QFrame
from styles import GLASS_STYLE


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

# ==================== VENTANA DE TEATRO ACTUALIZADA ====================
class TeatroWindow(QWidget):
    def __init__(self, nombre, capacidad_total, obras, ventana_anterior=None, usuario_actual=None):
        super().__init__()
        self.setStyleSheet(GLASS_STYLE)
        self.setWindowTitle(f"{nombre} - Ticketmaster")
        self.setFixedSize(1000, 870)
        self.nombre = nombre
        self.capacidad_total = capacidad_total
        self.obras = obras
        self.ventana_anterior = ventana_anterior
        self.usuario_actual = usuario_actual

        # Secciones y capacidades proporcionales
        self.capacidad_secciones = {
            "Luneta": int(capacidad_total * 0.5),
            "Palco": int(capacidad_total * 0.3),
            "Galería": int(capacidad_total * 0.2)
        }
        self.asientos_seleccionados = set()
        self.max_boletos_usuario = 10

        # Precios base por sección
        self.precio_secciones = {"Luneta": 1200, "Palco": 900, "Galería": 600}

        self.inicializar_ui()

    def regresar(self):
        if self.ventana_anterior:
            self.ventana_anterior.show()
        self.close()

    def inicializar_ui(self):
        fondo = QFrame()
        fondo.setObjectName("glassCard")
        
        layout_principal = QVBoxLayout()
        layout_principal.setSpacing(14)
        layout_principal.setAlignment(Qt.AlignTop)
        
        fondo.setLayout(layout_principal)
        fondo_layout = QVBoxLayout()
        fondo_layout.addWidget(fondo)
        fondo.setMinimumHeight(self.height())
        
        self.setLayout(fondo_layout)

        # Mostrar usuario actual
        if self.usuario_actual:
            lbl_usuario = QLabel(f"Usuario: {self.usuario_actual['nombre']}")
            lbl_usuario.setStyleSheet("font-weight: bold; color: #0078D7;")
            layout_principal.addWidget(lbl_usuario)

        # Selección de obra
        lbl = QLabel("Seleccione la obra:")
        lbl.setObjectName("labelTituloSeccion")
        layout_principal.addWidget(lbl)

        self.comboObra = QComboBox()
        self.comboObra.addItems(self.obras)
        layout_principal.addWidget(self.comboObra)

        # FECHA
        layout_principal.addWidget(QLabel("Seleccione la fecha:"))
        self.comboFecha = QComboBox()
        
        # Generar fechas disponibles (próximos 7 días, excluyendo domingos y lunes)
        hoy = datetime.now()
        fechas_disponibles = []
        for i in range(1, 8):
            fecha = hoy + timedelta(days=i)
            if fecha.weekday() not in [0, 6]:  # Excluir domingos y lunes
                fecha_str = fecha.strftime("%d/%m/%Y")
                dia_semana = fecha.strftime("%A")
                fechas_disponibles.append(f"{fecha_str} ({dia_semana})")
        
        self.comboFecha.addItems(fechas_disponibles)
        self.comboFecha.currentTextChanged.connect(self.actualizar_asientos)
        layout_principal.addWidget(self.comboFecha)

        # Horario
        layout_principal.addWidget(QLabel("Seleccione horario de función:"))
        self.comboHora = QComboBox()
        self.comboHora.addItems([f"{h}:00" for h in range(18, 23)])
        self.comboHora.currentTextChanged.connect(self.actualizar_asientos)
        layout_principal.addWidget(self.comboHora)

        # Etiqueta para mostrar precio de sección actual
        self.lblPrecioSeccion = QLabel("Precio de sección: $1,200")
        self.lblPrecioSeccion.setStyleSheet("font-weight: bold; color: #2E8B57; padding: 5px;")
        layout_principal.addWidget(self.lblPrecioSeccion)

        # Sección
        layout_principal.addWidget(QLabel("Seleccione la sección:"))
        self.comboSeccion = QComboBox()
        for seccion, precio in self.precio_secciones.items():
            self.comboSeccion.addItem(f"{seccion} - ${precio:,}", seccion)
        self.comboSeccion.currentTextChanged.connect(self.cambiar_seccion)
        layout_principal.addWidget(self.comboSeccion)

        # Etiqueta para mostrar total estimado
        self.lblTotalEstimado = QLabel("Total estimado: $0")
        self.lblTotalEstimado.setStyleSheet("font-weight: bold; color: #D35400; font-size: 14px; padding: 8px;")
        layout_principal.addWidget(self.lblTotalEstimado)

        # Grid de asientos
        scroll = QScrollArea()
        scroll.setMinimumHeight(200)
        scroll.setWidgetResizable(True)

        scroll_widget = QWidget()
        scroll.setWidget(scroll_widget)

        scroll_layout = QVBoxLayout(scroll_widget)
        scroll_layout.setAlignment(Qt.AlignTop)

        self.grid_asientos = QGridLayout()
        self.grid_asientos.setSpacing(12)
        self.grid_asientos.setContentsMargins(10, 10, 10, 10)

        scroll_layout.addLayout(self.grid_asientos)

        layout_principal.addWidget(scroll)

        
        self.crear_asientos("Luneta")

        # Botón de compra
        self.btnComprar = QPushButton("Comprar boletos seleccionados")
        self.btnComprar.clicked.connect(self.comprar)
        layout_principal.addWidget(self.btnComprar)
        
        # Botón de regresar
        self.btnRegresar = QPushButton("Regresar al menú")
        self.btnRegresar.clicked.connect(self.regresar)
        layout_principal.addWidget(self.btnRegresar)

        # Conectar señales para actualizar precios
        self.comboSeccion.currentTextChanged.connect(self.actualizar_precios)
        
        # Inicializar precios
        self.actualizar_precios()

    def obtener_fecha_hora_actual(self):
        """Obtiene la fecha y hora actuales en formato para la BD"""
        fecha_texto = self.comboFecha.currentText()
        fecha_evento = fecha_texto.split(" ")[0]  # Extraer solo la fecha (DD/MM/YYYY)
        hora_evento = self.comboHora.currentText()
        
        return fecha_evento, hora_evento

    def crear_asientos(self, seccion):
        """Crea la cuadrícula de asientos verificando disponibilidad desde transacciones"""
        # Limpiar grid
        for i in reversed(range(self.grid_asientos.count())):
            widget = self.grid_asientos.itemAt(i).widget()
            if widget:
                widget.setParent(None)

        capacidad = self.capacidad_secciones[seccion]
        columnas = 10
        filas = (capacidad // columnas) + 1

        self.botones_asientos = {}
        
        # Obtener asientos ocupados para esta fecha y hora desde TRANSACCIONES
        fecha_evento, hora_evento = self.obtener_fecha_hora_actual()
        nombre_evento_completo = f"{self.comboObra.currentText()} - {self.nombre}"
        
        asientos_ocupados = GestionAsientos.obtener_asientos_ocupados(
            nombre_evento_completo, fecha_evento, hora_evento, seccion
        )
        
        # Etiqueta informativa
        lbl_info = QLabel(f"Sección {seccion} - Seleccione asientos (máx {self.max_boletos_usuario} boletos):")
        lbl_info.setStyleSheet("font-weight: bold; margin: 10px;")
        self.grid_asientos.addWidget(lbl_info, 0, 0, 1, columnas)

        for fila in range(1, filas + 1):
            for col in range(columnas):
                asiento_num = fila * columnas + col + 1
                if asiento_num > capacidad:
                    break
                btn = QPushButton(str(asiento_num))
                btn.setCheckable(True)
                btn.setMinimumSize(10, 10)
                btn.setMaximumSize(10, 10)
                btn.setStyleSheet("font-size: 13px; font-weight: bold;")
                
                # Verificar si el asiento está ocupado (desde transacciones)
                if asiento_num in asientos_ocupados:
                    btn.setEnabled(False)
                    btn.setProperty("class", "asiento-ocupado")
                    btn.style().unpolish(btn)
                    btn.style().polish(btn)
                    btn.setToolTip("Asiento ocupado")
                else:
                    btn.clicked.connect(lambda checked, n=asiento_num: self.seleccionar_asiento(n))
                    if asiento_num in self.asientos_seleccionados:
                        btn.setProperty("class", "asiento-seleccionado")
                        btn.style().unpolish(btn)
                        btn.style().polish(btn)

                        btn.setToolTip(f"Asiento {asiento_num} - Seleccionado")
                    else:
                        btn.setProperty("class", "asiento-disponible")
                        btn.style().unpolish(btn)
                        btn.style().polish(btn)
                        btn.setToolTip(f"Asiento {asiento_num} - Disponible")
                
                self.grid_asientos.addWidget(btn, fila, col)
                self.botones_asientos[asiento_num] = btn

    def actualizar_asientos(self):
        """Actualiza la cuadrícula de asientos cuando cambia la fecha u hora"""
        seccion_actual = self.comboSeccion.currentData()
        if seccion_actual:
            self.asientos_seleccionados.clear()
            self.crear_asientos(seccion_actual)
            self.actualizar_precios()

    def seleccionar_asiento(self, numero):
        seccion_actual = self.comboSeccion.currentData()
        if numero in self.asientos_seleccionados:
            self.asientos_seleccionados.remove(numero)
            btn = self.botones_asientos[numero]
            btn.setProperty("class", "asiento-disponible")
            btn.style().unpolish(btn)
            btn.style().polish(btn)

            self.botones_asientos[numero].setToolTip(f"Asiento {numero} - Disponible")
        else:
            if len(self.asientos_seleccionados) >= self.max_boletos_usuario:
                QMessageBox.warning(self, "Máximo alcanzado",
                                    f"No puedes seleccionar más de {self.max_boletos_usuario} boletos")
                return
            
            # Verificar que el asiento no se haya ocupado recientemente (desde transacciones)
            fecha_evento, hora_evento = self.obtener_fecha_hora_actual()
            nombre_evento_completo = f"{self.comboObra.currentText()} - {self.nombre}"
            
            asientos_ocupados = GestionAsientos.obtener_asientos_ocupados(
                nombre_evento_completo, fecha_evento, hora_evento, seccion_actual
            )
            
            if numero in asientos_ocupados:
                QMessageBox.warning(self, "Asiento ocupado",
                                    f"El asiento {numero} ya está ocupado. Por favor seleccione otro.")
                return
            
            self.asientos_seleccionados.add(numero)
            btn = self.botones_asientos[numero]
            btn.setProperty("class", "asiento-seleccionado")
            btn.style().unpolish(btn)
            btn.style().polish(btn)

            self.botones_asientos[numero].setToolTip(f"Asiento {numero} - Seleccionado")
        
        self.actualizar_precios()

    def cambiar_seccion(self, seccion_combo):
        # Extraer solo el nombre de la sección
        seccion = seccion_combo.split(" - ")[0]
        self.asientos_seleccionados.clear()
        self.crear_asientos(seccion)
        self.actualizar_precios()

    def actualizar_precios(self):
        """Actualiza todos los precios en tiempo real"""
        seccion_nombre = self.comboSeccion.currentData()
        if seccion_nombre:
            precio_unitario = self.precio_secciones[seccion_nombre]
            boletos = len(self.asientos_seleccionados)
            total = boletos * precio_unitario
            
            self.lblPrecioSeccion.setText(f"Precio de sección: ${precio_unitario:,}")
            self.lblTotalEstimado.setText(f"Total estimado: ${total:,}")

    def validar_paypal(self):
        """Valida los datos para PayPal"""
        correo, ok = QInputDialog.getText(self, "PayPal", "Correo electrónico de PayPal:")
        if not ok or not correo:
            return False, None, "Debe ingresar un correo electrónico"
        
        # Validación básica de correo
        if "@" not in correo or "." not in correo:
            return False, None, "Formato de correo inválido"
        
        codigo, ok = QInputDialog.getText(self, "PayPal", "Código de confirmación (6 dígitos):")
        if not ok or not codigo.isdigit() or len(codigo) != 6:
            return False, None, "El código debe tener exactamente 6 dígitos"
        
        detalles_pago = f"PayPal - Correo: {correo} - Código: {codigo}"
        return True, detalles_pago, ""

    def validar_tarjeta(self, metodo):
        """Valida los datos para tarjeta de crédito/débito"""
        numero_tarjeta, ok = QInputDialog.getText(self, metodo, "Número de tarjeta (16 dígitos):")
        if not ok or not numero_tarjeta.isdigit() or len(numero_tarjeta) != 16:
            return False, None, "El número de tarjeta debe tener exactamente 16 dígitos"
        
        # Enmascarar número de tarjeta para mostrar (solo últimos 4 dígitos)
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

    def comprar(self):
        # Validar que hay usuario logeado
        if not self.usuario_actual:
            QMessageBox.critical(self, "Error", "No hay usuario logeado")
            return

        # Obtener fecha y hora seleccionadas
        fecha_evento, hora_evento = self.obtener_fecha_hora_actual()
        fecha_texto = self.comboFecha.currentText()
        
        seccion_nombre = self.comboSeccion.currentData()
        boletos = len(self.asientos_seleccionados)

        if boletos == 0:
            QMessageBox.warning(self, "Error", "Debes seleccionar al menos un asiento.")
            return

        # Verificar disponibilidad de asientos en BD
        nombre_evento_completo = f"{self.comboObra.currentText()} - {self.nombre}"
        disponibles, asientos_ocupados = GestionAsientos.verificar_disponibilidad_asientos(
            nombre_evento_completo, fecha_evento, hora_evento,
            seccion_nombre, self.asientos_seleccionados
        )
        
        if not disponibles:
            QMessageBox.warning(
                self, 
                "Asientos ocupados", 
                f"Los siguientes asientos ya están ocupados: {sorted(asientos_ocupados)}\n"
                f"Por favor seleccione otros asientos."
            )
            self.actualizar_asientos()
            return

        # Calcular precio final
        precio_unitario = self.precio_secciones[seccion_nombre]
        total = boletos * precio_unitario

        # Solicitar teléfono
        telefono, ok = QInputDialog.getText(self, "Confirmación", "Número de teléfono (10 dígitos):")
        if not ok or not telefono.isdigit() or len(telefono) != 10:
            QMessageBox.warning(self, "Error", "El teléfono debe tener 10 dígitos.")
            return

        # Solicitar método de pago
        metodo, ok = QInputDialog.getItem(
            self, "Pago", "Método de pago:",
            ["Tarjeta de débito", "Tarjeta de crédito", "PayPal"], 0, False
        )
        if not ok:
            QMessageBox.warning(self, "Error", "Debes seleccionar un método de pago.")
            return

        # Validar pago
        exito_pago, detalles_pago, msg_error = self.procesar_pago(metodo)
        if not exito_pago:
            QMessageBox.warning(self, "Error en pago", msg_error)
            return

     
        # ENVIAR WHATSAPP PRIMERO
       
        codigo_confirmacion = f"TEA{datetime.now():%Y%m%d%H%M%S}"

        mensaje = (
            f"🎭 *Ticketmaster - Confirmación de Compra*\n\n"
            f"👤 *Usuario:* {self.usuario_actual['nombre']}\n"
            f"🎪 *Obra:* {self.comboObra.currentText()}\n"
            f"📍 *Teatro:* {self.nombre}\n"
            f"📅 *Fecha:* {fecha_evento}\n"
            f"⏰ *Hora:* {hora_evento}\n"
            f"📍 *Sección:* {seccion_nombre}\n"
            f"🎫 *Asientos:* {sorted(self.asientos_seleccionados)}\n"
            f"💰 *Total:* ${total:,}\n"
            f"💳 *Pago:* {detalles_pago}\n"
            f"🔢 *Código:* {codigo_confirmacion}\n"
            f"Estado: *Confirmado* ✅\n\n"
            f"Gracias por tu compra 🎉"
        )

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

     
        #  REGISTRAR EN BD SOLO SI WHATSAPP FUE EXITOSO
      
        detalles = (
            f"Obra: {self.comboObra.currentText()} | "
            f"Sección: {seccion_nombre} | "
            f"Asientos: {sorted(self.asientos_seleccionados)} | "
            f"Horario: {hora_evento} | "
            f"Fecha: {fecha_evento} | "
            f"Teléfono: {telefono} | "
            f"Pago: {detalles_pago}"
        )

        exito, mensaje_res = GestionCompras.registrar_transaccion(
            usuario_id=self.usuario_actual['id'],
            tipo_evento="teatro",
            nombre_evento=nombre_evento_completo,
            ubicacion=self.nombre,
            cantidad_boletos=boletos,
            metodo_pago=metodo,
            total_pagado=total,
            detalles=detalles,
            estado="confirmado"
        )

        if not exito:
            QMessageBox.critical(self, "Error", mensaje_res)
            return


        QMessageBox.information(
            self,
            "Compra realizada",
            f"🎭 TEATRO: {self.nombre}\n"
            f"🎪 Obra: {self.comboObra.currentText()}\n"
            f"📅 Fecha: {fecha_texto}\n"
            f"⏰ Hora: {hora_evento}\n"
            f"📍 Sección: {seccion_nombre}\n"
            f"🎫 Asientos: {sorted(self.asientos_seleccionados)}\n"
            f"💰 Total: ${total:,}\n"
            f"📲 WhatsApp enviado correctamente\n"
            f"📝 Transacción registrada en la BD\n"
            f"✅ Estado: CONFIRMADO"
        )

        # Reset y actualización
        self.asientos_seleccionados.clear()
        self.actualizar_asientos()
        self.actualizar_precios()



# ==================== VENTANA DE SELECCIÓN DE TEATRO ====================
class SeleccionTeatro(QWidget):
    def __init__(self, usuario_actual=None):
        super().__init__()
        self.setWindowTitle("Selección de Teatro")
        self.setFixedSize(500, 750)
        self.usuario_actual = usuario_actual
        layout = QVBoxLayout()
        self.setLayout(layout)
        
        layout.addWidget(QLabel("Seleccione el teatro:"))

        self.comboTeatro = QComboBox()
        self.comboTeatro.addItems([
            "Teatro Colón - Buenos Aires",
            "Teatro de la Scala - Milán", 
            "Teatro Metropólitan - Ciudad de México"
        ])
        layout.addWidget(self.comboTeatro)

        self.btnAbrir = QPushButton("Abrir")
        self.btnAbrir.clicked.connect(self.abrir_teatro)
        layout.addWidget(self.btnAbrir)

    def abrir_teatro(self):
        teatro = self.comboTeatro.currentText()
        if "Colón" in teatro:
            self.ventana_teatro = TeatroWindow("Teatro Colón", 2500, ["Hamlet", "Romeo y Julieta", "La Traviata"], self, self.usuario_actual)
        elif "Scala" in teatro:
            self.ventana_teatro = TeatroWindow("Teatro de la Scala", 2000, ["La Bohème", "Aida", "Carmen"], self, self.usuario_actual)
        else:
            self.ventana_teatro = TeatroWindow("Teatro Metropólitan", 3000, ["Cats", "Mamma Mia", "El Rey León"], self, self.usuario_actual)
        self.ventana_teatro.show()
        self.hide()


# ==================== EJECUCIÓN PRINCIPAL ====================
if __name__ == "__main__":
    app = QApplication(sys.argv)
    
    # Para pruebas, crear un usuario de ejemplo
    usuario_ejemplo = {
        'id': 1,
        'nombre': 'Usuario de Prueba'
    }
    
    ventana = SeleccionTeatro(usuario_actual=usuario_ejemplo)
    ventana.show()
    
    sys.exit(app.exec_())