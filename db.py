
import sqlite3
import traceback
import bcrypt
from datetime import datetime

def conectar():
    try:
        conn = sqlite3.connect('ticketmaster.db')
        conn.row_factory = sqlite3.Row
        
        
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS compras (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                usuario_id INTEGER NOT NULL,
                tipo_evento TEXT NOT NULL,
                evento TEXT NOT NULL,
                fecha_evento DATE NOT NULL,
                seccion TEXT NOT NULL,
                cantidad_boletos INTEGER NOT NULL,
                precio_unitario DECIMAL(10,2) NOT NULL,
                total DECIMAL(10,2) NOT NULL,
                telefono TEXT NOT NULL,  -- NUEVO CAMPO
                status TEXT NOT NULL,
                fecha_compra DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (usuario_id) REFERENCES usuarios (id) ON DELETE CASCADE
            )
        ''')
        
        print("DEBUG: Tablas verificadas/creadas")
        return conn
        
    except Exception as e:
        print(f"DEBUG: Error en conexión SQLite: {e}")
        return None