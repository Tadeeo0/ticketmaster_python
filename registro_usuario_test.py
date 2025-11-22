import sqlite3
import bcrypt

def crear_usuario():
    try:
        # Conectar a SQLite
        conn = sqlite3.connect('ticketmaster.db')
        cursor = conn.cursor()
        
        # Crear tabla si no existe
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS usuarios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                curp TEXT UNIQUE NOT NULL,
                correo TEXT UNIQUE NOT NULL,
                contrasena BLOB NOT NULL,
                fecha_creacion DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Datos del usuario específico
        curp = "ABCD900101HDFRRLRJ1"
        nombre = "Usuario Prueba"
        correo = "prueba@ticketmaster.com"
        password = "Abc123$%"
        
        # Verificar si ya existe
        cursor.execute("SELECT COUNT(*) FROM usuarios WHERE curp = ?", (curp,))
        if cursor.fetchone()[0] == 0:
            # Hashear contraseña
            hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
            
            # Insertar usuario
            cursor.execute(
                "INSERT INTO usuarios (nombre, curp, correo, contrasena) VALUES (?, ?, ?, ?)",
                (nombre, curp, correo, hashed_password)
            )
            conn.commit()
            print("✅ USUARIO CREADO EXITOSAMENTE")
            print(f"   CURP: {curp}")
            print(f"   Nombre: {nombre}")
            print(f"   Correo: {correo}")
            print(f"   Password: {password}")
        else:
            print("✅ Usuario ya existe en la base de datos")
        
        # Mostrar todos los usuarios
        cursor.execute("SELECT curp, nombre, correo FROM usuarios")
        usuarios = cursor.fetchall()
        print("\n📋 USUARIOS EN LA BASE DE DATOS:")
        for usuario in usuarios:
            print(f"   - {usuario[0]} : {usuario[1]} ({usuario[2]})")
        
        cursor.close()
        conn.close()
        
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    crear_usuario()