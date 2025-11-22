# gestion_eventos.py
import sqlite3
import json

def conectar():
    try:
        conn = sqlite3.connect('ticketmaster.db')
        conn.row_factory = sqlite3.Row
        return conn
    except Exception as e:
        print(f"DEBUG: Error conectando a SQLite: {e}")
        return None

class GestionEventos:
    @staticmethod
    def obtener_eventos_por_tipo(tipo_evento):
        """Obtiene eventos por tipo (teatro, cine, museo)"""
        try:
            conn = conectar()
            if not conn:
                return None
            
            cursor = conn.cursor()
            cursor.execute('''
                SELECT * FROM eventos 
                WHERE tipo_evento = ? AND activo = 1
                ORDER BY nombre
            ''', (tipo_evento,))
            
            eventos = cursor.fetchall()
            cursor.close()
            conn.close()
            
            # Convertir JSON strings a objetos Python
            eventos_procesados = []
            for evento in eventos:
                evento_dict = dict(evento)
                evento_dict['horarios'] = json.loads(evento_dict['horarios'])
                evento_dict['precios'] = json.loads(evento_dict['precios'])
                eventos_procesados.append(evento_dict)
            
            return eventos_procesados
            
        except Exception as e:
            print(f"Error al obtener eventos: {e}")
            return None

    @staticmethod
    def obtener_evento_por_id(evento_id):
        """Obtiene un evento específico por ID"""
        try:
            conn = conectar()
            if not conn:
                return None
            
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM eventos WHERE id = ?', (evento_id,))
            
            evento = cursor.fetchone()
            cursor.close()
            conn.close()
            
            if evento:
                evento_dict = dict(evento)
                evento_dict['horarios'] = json.loads(evento_dict['horarios'])
                evento_dict['precios'] = json.loads(evento_dict['precios'])
                return evento_dict
            
            return None
            
        except Exception as e:
            print(f"Error al obtener evento: {e}")
            return None

    @staticmethod
    def obtener_ubicaciones_por_tipo(tipo_evento):
        """Obtiene ubicaciones únicas por tipo de evento"""
        try:
            conn = conectar()
            if not conn:
                return None
            
            cursor = conn.cursor()
            cursor.execute('''
                SELECT DISTINCT ubicacion 
                FROM eventos 
                WHERE tipo_evento = ? AND activo = 1
            ''', (tipo_evento,))
            
            ubicaciones = [row[0] for row in cursor.fetchall()]
            cursor.close()
            conn.close()
            
            return ubicaciones
            
        except Exception as e:
            print(f"Error al obtener ubicaciones: {e}")
            return None