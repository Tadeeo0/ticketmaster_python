from PyQt5.QtWidgets import (
    QWidget, QLabel, QComboBox, QPushButton, QVBoxLayout, QGridLayout,
    QScrollArea, QMessageBox, QInputDialog, QFrame
)
from PyQt5.QtCore import Qt
import re
import sqlite3
from datetime import datetime, timedelta
from whatsapp_sender import enviar_boleto_whatsapp
from gestion_asientos import GestionAsientos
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
    def registrar_transaccion(usuario_id, tipo_evento, nombre_evento, ubicacion,
                              cantidad_boletos, metodo_pago, total_pagado,
                              detalles, estado="confirmado"):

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


# ==================== VENTANA DE CINE ====================
class CineWindow(QWidget):

    def __init__(self, ventana_anterior=None, usuario_actual=None):
        super().__init__()
        self.setStyleSheet(GLASS_STYLE)
        self.setWindowTitle("Cine - Ticketmaster")
        self.setFixedSize(800, 850)

        self.ventana_anterior = ventana_anterior
        self.usuario_actual = usuario_actual
        self.max_boletos_usuario = 10
        self.asientos_seleccionados = set()

        # Datos de películas
        self.peliculas = {
            "Avengers (B)": {"precio_base": 70},
            "Intensamente 2 (A)": {"precio_base": 65},
            "Deadpool (C)": {"precio_base": 75}
        }

        self.servicios = {
            "Tradicional": 0,
            "PLUUS": 20,
            "VIP": 50,
            "Macro XE": 30,
            "Cinépolis Junior": 15,
            "4DX": 80,
            "IMAX": 90,
            "VR": 70,
            "Screen X": 40
        }

        self.servicios_por_pelicula = {
            "Avengers (B)": ["Tradicional", "VIP", "IMAX", "4DX"],
            "Intensamente 2 (A)": ["Tradicional", "Cinépolis Junior", "Screen X"],
            "Deadpool (C)": ["Tradicional", "PLUUS", "VR", "Macro XE"]
        }

        self.inicializar_ui()

    # ==================== FECHA & UTIL ====================
    def obtener_fecha_hora_actual(self):
        fecha_texto = self.comboFecha.currentText()
        fecha_evento = fecha_texto.split(" ")[0]
        hora_evento = self.comboHora.currentText()
        return fecha_evento, hora_evento

    def es_lunes(self, fecha_texto):
        try:
            fecha_str = fecha_texto.split(" ")[0]
            dia = datetime.strptime(fecha_str, "%d/%m/%Y")
            return dia.weekday() == 0
        except:
            return False

    # ==================== UI PRINCIPAL ====================
    def inicializar_ui(self):
        fondo = QFrame()
        fondo.setObjectName("glassCard")

        layout_principal = QVBoxLayout()
        fondo.setLayout(layout_principal)

        main_layout = QVBoxLayout(self)
        main_layout.addWidget(fondo)
        main_layout.setContentsMargins(0, 0, 0, 0)
        fondo.setMinimumHeight(self.height())



        layout = layout_principal

        # Usuario
        if self.usuario_actual:
            lbl_usuario = QLabel(f"Usuario: {self.usuario_actual['nombre']}")
            lbl_usuario.setStyleSheet("font-weight: bold; color: #0078D7;")
            layout.addWidget(lbl_usuario)

        # Pelicula
        layout.addWidget(QLabel("Seleccione la película:"))
        self.comboPelicula = QComboBox()
        for p, info in self.peliculas.items():
            self.comboPelicula.addItem(f"{p} - ${info['precio_base']}")
        layout.addWidget(self.comboPelicula)

        # Fecha
        layout.addWidget(QLabel("Seleccione la fecha:"))
        self.comboFecha = QComboBox()
        hoy = datetime.now()
        for i in range(1, 8):
            f = hoy + timedelta(days=i)
            if f.weekday() != 0:
                self.comboFecha.addItem(f"{f:%d/%m/%Y} ({f:%A})")
        layout.addWidget(self.comboFecha)

        # Hora
        layout.addWidget(QLabel("Seleccione horario:"))
        self.comboHora = QComboBox()
        self.comboHora.addItems([f"{h}:00" for h in range(12, 23)])
        layout.addWidget(self.comboHora)

        # Precio base
        self.lblPrecioBase = QLabel("Precio base: $70")
        layout.addWidget(self.lblPrecioBase)

        # Servicios
        layout.addWidget(QLabel("Seleccione el tipo de servicio:"))
        self.comboServicio = QComboBox()
        layout.addWidget(self.comboServicio)

        # Precio unitario
        self.lblPrecioUnitario = QLabel("Precio unitario: $70")
        layout.addWidget(self.lblPrecioUnitario)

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

        layout.addWidget(scroll)


        # Total
        self.lblTotalEstimado = QLabel("Total estimado: $0")
        layout.addWidget(self.lblTotalEstimado)

        # Botones
        self.btnComprar = QPushButton("Comprar boletos seleccionados")
        self.btnComprar.clicked.connect(self.comprar)
        layout.addWidget(self.btnComprar)

        self.btnRegresar = QPushButton("Regresar")
        self.btnRegresar.clicked.connect(self.regresar)
        layout.addWidget(self.btnRegresar)

        # Eventos
        self.comboPelicula.currentTextChanged.connect(self.actualizar_precio_base)
        self.comboPelicula.currentTextChanged.connect(self.actualizar_servicios)
        self.comboPelicula.currentTextChanged.connect(self.crear_asientos_grid)
        self.comboFecha.currentTextChanged.connect(self.crear_asientos_grid)
        self.comboHora.currentTextChanged.connect(self.crear_asientos_grid)
        self.comboServicio.currentTextChanged.connect(self.actualizar_precios)

        self.actualizar_servicios()
        self.crear_asientos_grid()
        self.actualizar_precios()

    # ==================== PRECIOS ====================
    def obtener_nombre_pelicula(self, texto):
        return texto.split(" - ")[0]

    def obtener_nombre_servicio(self, texto):
        return texto.split(" - ")[0]

    def actualizar_precio_base(self):
        texto = self.comboPelicula.currentText()
        nombre = self.obtener_nombre_pelicula(texto)
        precio = self.peliculas[nombre]["precio_base"]
        self.lblPrecioBase.setText(f"Precio base: ${precio}")
        self.actualizar_precios()

    def actualizar_servicios(self):
        texto = self.comboPelicula.currentText()
        pelicula = self.obtener_nombre_pelicula(texto)

        self.comboServicio.clear()
        for serv in self.servicios_por_pelicula[pelicula]:
            extra = self.servicios[serv]
            base = self.peliculas[pelicula]["precio_base"]
            self.comboServicio.addItem(f"{serv} - ${base + extra}")

        self.actualizar_precios()

    def actualizar_precios(self):
        try:
            pelicula = self.obtener_nombre_pelicula(self.comboPelicula.currentText())
            servicio = self.obtener_nombre_servicio(self.comboServicio.currentText())
            precio = self.peliculas[pelicula]["precio_base"] + self.servicios[servicio]
            total = len(self.asientos_seleccionados) * precio

            self.lblPrecioUnitario.setText(f"Precio unitario: ${precio}")
            self.lblTotalEstimado.setText(f"Total estimado: ${total}")

        except:
            pass

    # ==================== SISTEMA DE ASIENTOS (CORREGIDO) ====================
    def crear_asientos_grid(self):
        # limpiar
        for i in reversed(range(self.grid_asientos.count())):
            w = self.grid_asientos.itemAt(i).widget()
            if w:
                w.setParent(None)

        self.asientos_seleccionados.clear()

        pelicula = self.obtener_nombre_pelicula(self.comboPelicula.currentText())
        servicio = self.obtener_nombre_servicio(self.comboServicio.currentText())
        fecha, hora = self.obtener_fecha_hora_actual()

        evento = f"{pelicula} - {servicio}"

        ocupados = GestionAsientos.obtener_asientos_ocupados(evento, fecha, hora, "cine")

        self.botones_asientos = {}
        filas, columnas = 10, 10

        # Título
        lbl = QLabel(f"Asientos (máx {self.max_boletos_usuario})")
        lbl.setStyleSheet("font-weight: bold; margin: 10px;")
        self.grid_asientos.addWidget(lbl, 0, 0, 1, columnas)

        # Crear asientos
        for fila in range(1, filas + 1):
            for col in range(columnas):
                num = (fila - 1) * columnas + col + 1

                btn = QPushButton(str(num))
                btn.setCheckable(True)

                # Estilos QSS
                btn.setProperty("asiento", "true")

                if num in ocupados:
                    btn.setEnabled(False)
                    btn.setProperty("estado", "ocupado")
                else:
                    btn.setProperty("estado", "libre")
                    btn.clicked.connect(lambda checked, n=num: self.seleccionar_asiento(n))

                btn.style().unpolish(btn)
                btn.style().polish(btn)

                self.grid_asientos.addWidget(btn, fila, col)
                self.botones_asientos[num] = btn

        self.actualizar_precios()

    def seleccionar_asiento(self, numero):
        btn = self.botones_asientos[numero]

        if numero in self.asientos_seleccionados:
            self.asientos_seleccionados.remove(numero)
            btn.setProperty("estado", "libre")

        else:
            if len(self.asientos_seleccionados) >= self.max_boletos_usuario:
                QMessageBox.warning(self, "Límite alcanzado",
                                    f"No puedes seleccionar más de {self.max_boletos_usuario}")
                return

            pelicula = self.obtener_nombre_pelicula(self.comboPelicula.currentText())
            servicio = self.obtener_nombre_servicio(self.comboServicio.currentText())
            fecha, hora = self.obtener_fecha_hora_actual()
            evento = f"{pelicula} - {servicio}"

            ocupados = GestionAsientos.obtener_asientos_ocupados(evento, fecha, hora, "cine")

            if numero in ocupados:
                QMessageBox.warning(self, "Asiento ocupado",
                                    f"El asiento {numero} ya está ocupado.")
                return

            self.asientos_seleccionados.add(numero)
            btn.setProperty("estado", "seleccionado")

        btn.style().unpolish(btn)
        btn.style().polish(btn)
        self.actualizar_precios()

    def validar_paypal(self):

        correo, ok = QInputDialog.getText(self, "PayPal", "Correo electrónico de PayPal:")
        if not ok or not correo:
            return False, None, "Debe ingresar un correo electrónico"
        
        if "@" not in correo or "." not in correo:
            return False, None, "Formato de correo inválido"
        
        codigo, ok = QInputDialog.getText(self, "PayPal", "Código de confirmación (6 dígitos):")
        if not ok or not codigo.isdigit() or len(codigo) != 6:
            return False, None, "El código debe tener exactamente 6 dígitos"
        
        detalles_pago = f"PayPal - Correo: {correo} - Código: {codigo}"
        return True, detalles_pago, ""


    def validar_tarjeta(self, metodo):
        
        numero_tarjeta, ok = QInputDialog.getText(self, metodo, "Número de tarjeta (16 dígitos):")
        if not ok or not numero_tarjeta.isdigit() or len(numero_tarjeta) != 16:
            return False, None, "El número de tarjeta debe tener exactamente 16 dígitos"
        
        tarjeta_enmascarada = f"**** **** **** {numero_tarjeta[-4:]}"
        
        cvv, ok = QInputDialog.getText(self, metodo, "CVV (3 dígitos):")
        if not ok or not cvv.isdigit() or len(cvv) != 3:
            return False, None, "El CVV debe tener exactamente 3 dígitos"
        
        fecha_vencimiento, ok = QInputDialog.getText(self, metodo, "Fecha de vencimiento (MM/YY):")
        if not ok:
            return False, None, "Debe ingresar la fecha de vencimiento"
        
        import re
        if not re.match(r'^\d{2}/\d{2}$', fecha_vencimiento):
            return False, None, "Formato inválido. Use MM/YY"
        
        mes, año = fecha_vencimiento.split('/')
        if not (1 <= int(mes) <= 12):
            return False, None, "Mes inválido"
        
        detalles_pago = f"{metodo} - Tarjeta: {tarjeta_enmascarada} - Vence: {fecha_vencimiento}"
        return True, detalles_pago, ""


    def procesar_pago(self, metodo):

        if metodo == "PayPal":
            return self.validar_paypal()
        else:
            return self.validar_tarjeta(metodo)

    
    # ==================== COMPRA ====================
    def comprar(self):
        if not self.usuario_actual:
            QMessageBox.critical(self, "Error", "No hay usuario logeado")
            return

        if not self.asientos_seleccionados:
            QMessageBox.warning(self, "Error", "Selecciona al menos un asiento.")
            return

        texto_p = self.comboPelicula.currentText()
        nombre_p = self.obtener_nombre_pelicula(texto_p)

        texto_s = self.comboServicio.currentText()
        nombre_s = self.obtener_nombre_servicio(texto_s)

        fecha, hora = self.obtener_fecha_hora_actual()
        fecha_texto = self.comboFecha.currentText()

        if self.es_lunes(fecha_texto):
            QMessageBox.warning(self, "Cine cerrado", "El cine está cerrado los lunes.")
            return

        evento = f"{nombre_p} - {nombre_s}"

        disponibles, ocupados = GestionAsientos.verificar_disponibilidad_asientos(
            evento, fecha, hora, "cine", self.asientos_seleccionados
        )

        if not disponibles:
            QMessageBox.warning(self, "Error", f"Asientos ocupados: {sorted(ocupados)}")
            self.crear_asientos_grid()
            return

        precio_base = self.peliculas[nombre_p]["precio_base"]
        extra = self.servicios[nombre_s]
        precio_unitario = precio_base + extra
        total = len(self.asientos_seleccionados) * precio_unitario

        telefono, ok = QInputDialog.getText(self, "Confirmación", "Número de teléfono (10 dígitos):")
        if not ok or not telefono.isdigit() or len(telefono) != 10:
            QMessageBox.warning(self, "Error", "Teléfono inválido.")
            return

        metodo, ok = QInputDialog.getItem(self, "Pago", "Método:",
                                          ["Tarjeta de débito", "Tarjeta de crédito", "PayPal"], 0, False)
        if not ok:
            return

        if metodo == "PayPal":
            exito, detalles_pago, msg = self.validar_paypal()
        else:
            exito, detalles_pago, msg = self.validar_tarjeta(metodo)

        if not exito:
            QMessageBox.warning(self, "Error de pago", msg)
            return

        detalles = (
            f"Película: {nombre_p} | Servicio: {nombre_s} | "
            f"Asientos: {sorted(self.asientos_seleccionados)} | "
            f"Horario: {hora} | Fecha: {fecha} | Teléfono: {telefono} | "
            f"Precio base: ${precio_base} | Extra: ${extra} | "
            f"Pago: {detalles_pago} | Tipo: cine"
        )


        # GENERAR MENSAJE Y ENVIAR WHATSAPP  ANTES DE REGISTRAR EN BD
        codigo = f"CIN{datetime.now():%Y%m%d%H%M%S}"
        mensaje = (
            f"🎬 *Ticketmaster - Confirmación de Compra*\n\n"
            f"👤 *Nombre del usuario:* {self.usuario_actual['nombre']}\n"
            f"🎪 *Tipo de evento:* Cine\n"
            f"*Película:* {nombre_p}\n"
            f"*Servicio:* {nombre_s}\n"
            f"📍 *Ubicación:* Cinépolis\n"
            f"📅 *Fecha y hora:* {fecha} {hora}\n"
            f"🎫 *Cantidad de boletos:* {len(self.asientos_seleccionados)}\n"
            f"🪑 *Asientos:* {sorted(self.asientos_seleccionados)}\n"
            f"💵 *Precio base:* ${precio_base}\n"
            f"➕ *Extra por servicio:* ${extra}\n"
            f"💵 *Precio unitario:* ${precio_unitario}\n"
            f"💳 *Medio de pago:* {detalles_pago}\n"
            f"💰 *Total de la compra:* ${total:,}\n"
            f"🔢 *Código de confirmación:* {codigo}\n"
            f"*Estado:* Confirmado ✅\n\n"
            f"*Información adicional:*\n"
            f"• Llegar 15 minutos antes de la función\n"
            f"• Presentar este comprobante en la entrada\n"
            f"• No se permite grabar la película\n\n"
            f"¡Gracias por tu compra {self.usuario_actual['nombre']}! 🍿🎉"
        )

        print("DEBUG: Enviando WhatsApp…")
        resultado_wp = enviar_boleto_whatsapp(telefono, mensaje)


        #  SI WHATSAPP FALLA CANCELAR TODO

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


        # REGISTRAR EN BD SI WHATSAPP FUE EXITOSO
     
        exito, msg = GestionCompras.registrar_transaccion(
            usuario_id=self.usuario_actual['id'],
            tipo_evento="cine",
            nombre_evento=f"{nombre_p} - {nombre_s}",
            ubicacion="Cinépolis",
            cantidad_boletos=len(self.asientos_seleccionados),
            metodo_pago=metodo,
            total_pagado=total,
            detalles=detalles,
            estado="confirmado"
        )

        if not exito:
            QMessageBox.critical(self, "Error", msg)
            return

     
        QMessageBox.information(
            self,
            "Compra realizada",
            f"🎬 PELÍCULA: {nombre_p}\n"
            f"📅 Fecha: {fecha_texto}\n"
            f"⏰ Hora: {hora}\n"
            f"🎪 Servicio: {nombre_s}\n"
            f"🎫 Asientos: {sorted(self.asientos_seleccionados)}\n"
            f"💵 Precio unitario: ${precio_unitario}\n"
            f"💳 Total: ${total}\n"
            f"📲 WhatsApp enviado correctamente\n"
            f"📝 Transacción registrada en la BD\n"
            f"✅ Estado: CONFIRMADO"
        )

        self.asientos_seleccionados.clear()
        self.crear_asientos_grid()
        self.actualizar_precios()


    # ==================== REGRESAR ====================
    def regresar(self):
        if self.ventana_anterior:
            self.ventana_anterior.show()
        self.close()
