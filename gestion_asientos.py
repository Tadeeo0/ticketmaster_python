# gestion_asientos.py (versión usando transacciones existentes)
import sqlite3
import re
from datetime import datetime

def conectar():
    try:
        conn = sqlite3.connect('ticketmaster.db')
        conn.row_factory = sqlite3.Row
        return conn
    except Exception as e:
        print(f"DEBUG: Error conectando a SQLite: {e}")
        return None

class GestionAsientos:
    @staticmethod
    def extraer_asientos_de_detalles(detalles):
        """Extrae los números de asiento del campo detalles de una transacción"""
        try:
            # Buscar el patrón "Asientos: [1, 2, 3]" en los detalles
            match = re.search(r'Asientos:\s*\[([^\]]+)\]', detalles)
            if match:
                asientos_str = match.group(1)
                # Convertir string a lista de integers
                asientos = [int(a.strip()) for a in asientos_str.split(',')]
                return asientos
            return []
        except Exception as e:
            print(f"Error al extraer asientos de detalles: {e}")
            return []

    @staticmethod
    def extraer_fecha_hora_de_detalles(detalles):
        """Extrae fecha y hora del campo detalles de una transacción"""
        try:
            # Buscar fecha y hora en los detalles
            fecha_match = re.search(r'Fecha:\s*([^|]+)', detalles)
            hora_match = re.search(r'Horario:\s*([^|]+)', detalles)
            
            fecha = fecha_match.group(1).strip() if fecha_match else ""
            hora = hora_match.group(1).strip() if hora_match else ""
            
            return fecha, hora
        except Exception as e:
            print(f"Error al extraer fecha/hora de detalles: {e}")
            return "", ""

    @staticmethod
    def obtener_asientos_ocupados(nombre_evento, fecha_evento, hora_evento, seccion):
        """Obtiene los asientos ocupados para un evento específico desde transacciones"""
        try:
            conn = conectar()
            if not conn:
                return set()
            
            cursor = conn.cursor()
            
            # Buscar transacciones para este evento, fecha y hora
            cursor.execute('''
                SELECT detalles 
                FROM transacciones 
                WHERE nombre_evento LIKE ? AND estado = 'confirmado'
            ''', (f'%{nombre_evento}%',))
            
            transacciones = cursor.fetchall()
            asientos_ocupados = set()
            
            for transaccion in transacciones:
                detalles = transaccion['detalles']
                
                # Extraer información de los detalles
                trans_fecha, trans_hora = GestionAsientos.extraer_fecha_hora_de_detalles(detalles)
                trans_asientos = GestionAsientos.extraer_asientos_de_detalles(detalles)
                
                # Verificar si coincide la fecha, hora y sección
                if (trans_fecha == fecha_evento and 
                    trans_hora == hora_evento and
                    seccion in detalles):  # Verificar que la sección esté en los detalles
                    
                    asientos_ocupados.update(trans_asientos)
            
            cursor.close()
            conn.close()
            
            return asientos_ocupados
            
        except Exception as e:
            print(f"Error al obtener asientos ocupados: {e}")
            return set()

    @staticmethod
    def verificar_disponibilidad_asientos(nombre_evento, fecha_evento, hora_evento, seccion, asientos_solicitados):
        """Verifica si los asientos solicitados están disponibles"""
        try:
            ocupados = GestionAsientos.obtener_asientos_ocupados(nombre_evento, fecha_evento, hora_evento, seccion)
            asientos_no_disponibles = ocupados.intersection(set(asientos_solicitados))
            
            return len(asientos_no_disponibles) == 0, asientos_no_disponibles
            
        except Exception as e:
            print(f"Error al verificar disponibilidad: {e}")
            return False, set()