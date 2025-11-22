# gestion_compras.py
import sqlite3
import json
from datetime import datetime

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
    def registrar_compra(usuario_id, tipo_evento, nombre_evento, ubicacion, cantidad_boletos, 
                        metodo_pago, total_pagado, detalles, estado="confirmado"):
        """Registra una nueva transacción en la base de datos"""
        try:
            conn = conectar()
            if not conn:
                return False, "Error de conexión a la BD"
            
            cursor = conn.cursor()
            
            # Insertar en transacciones
            cursor.execute('''
                INSERT INTO transacciones 
                (usuario_id, tipo_evento, nombre_evento, ubicacion, cantidad_boletos, 
                 metodo_pago, total_pagado, estado, detalles)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (usuario_id, tipo_evento, nombre_evento, ubicacion, cantidad_boletos, 
                  metodo_pago, total_pagado, estado, detalles))
            
            transaccion_id = cursor.lastrowid
            
            # Actualizar historial del usuario
            cursor.execute('SELECT historial_compras FROM usuarios WHERE id = ?', (usuario_id,))
            resultado = cursor.fetchone()
            historial_actual = json.loads(resultado[0]) if resultado and resultado[0] else []
            
            nueva_transaccion = {
                'transaccion_id': transaccion_id,
                'tipo_evento': tipo_evento,
                'nombre_evento': nombre_evento,
                'fecha': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'total': float(total_pagado),
                'estado': estado
            }
            
            historial_actual.append(nueva_transaccion)
            
            cursor.execute('''
                UPDATE usuarios SET historial_compras = ? WHERE id = ?
            ''', (json.dumps(historial_actual), usuario_id))
            
            conn.commit()
            cursor.close()
            conn.close()
            
            return True, f"Transacción registrada exitosamente. ID: {transaccion_id}"
            
        except Exception as e:
            return False, f"Error al registrar transacción: {e}"

    @staticmethod
    def obtener_historial_usuario(usuario_id):
        """Obtiene el historial de transacciones de un usuario"""
        try:
            conn = conectar()
            if not conn:
                return None
            
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT * FROM transacciones 
                WHERE usuario_id = ? 
                ORDER BY fecha_transaccion DESC
            ''', (usuario_id,))
            
            transacciones = cursor.fetchall()
            cursor.close()
            conn.close()
            
            return [dict(trans) for trans in transacciones]
            
        except Exception as e:
            print(f"Error al obtener historial: {e}")
            return None

    @staticmethod
    def obtener_transacciones_por_tipo(tipo_evento):
        """Obtiene transacciones por tipo de evento"""
        try:
            conn = conectar()
            if not conn:
                return None
            
            cursor = conn.cursor()
            cursor.execute('''
                SELECT * FROM transacciones WHERE tipo_evento = ?
            ''', (tipo_evento,))
            
            transacciones = cursor.fetchall()
            cursor.close()
            conn.close()
            
            return [dict(trans) for trans in transacciones]
            
        except Exception as e:
            print(f"Error al obtener transacciones: {e}")
            return None