# database_events.py
import sqlite3
import json

def crear_tabla_eventos():
    conn = sqlite3.connect('ticketmaster.db')
    cursor = conn.cursor()
    
    # ==================== TABLA DE EVENTOS ====================
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS eventos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tipo_evento TEXT NOT NULL,
            nombre TEXT NOT NULL,
            ubicacion TEXT NOT NULL,
            capacidad INTEGER NOT NULL,
            horarios TEXT NOT NULL,
            precios TEXT NOT NULL,
            restricciones TEXT,
            activo BOOLEAN DEFAULT 1,
            fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # ==================== INSERTAR EVENTOS DE TEATRO ====================
    eventos_teatro = [
        ('teatro', 'Hamlet - Teatro Colón', 'Buenos Aires, Argentina', 2500,
         json.dumps(['18:00', '19:00', '20:00', '21:00']),
         json.dumps({'Luneta': 1200, 'Palco': 900, 'Galería': 600}),
         'Vestimenta formal obligatoria. No se permite entrada después del inicio.'),
        
        ('teatro', 'Romeo y Julieta - Teatro Colón', 'Buenos Aires, Argentina', 2500,
         json.dumps(['18:00', '19:00', '20:00', '21:00']),
         json.dumps({'Luneta': 1200, 'Palco': 900, 'Galería': 600}),
         'Vestimenta formal obligatoria. No se permite entrada después del inicio.'),
        
        ('teatro', 'La Traviata - Teatro Colón', 'Buenos Aires, Argentina', 2500,
         json.dumps(['18:00', '19:00', '20:00', '21:00']),
         json.dumps({'Luneta': 1200, 'Palco': 900, 'Galería': 600}),
         'Vestimenta formal obligatoria. No se permite entrada después del inicio.'),
        
        ('teatro', 'La Bohème - Teatro de la Scala', 'Milán, Italia', 2000,
         json.dumps(['18:00', '19:00', '20:00', '21:00']),
         json.dumps({'Luneta': 1500, 'Palco': 1100, 'Galería': 800}),
         'Vestimenta formal obligatoria. Idioma original con subtítulos.'),
        
        ('teatro', 'Aida - Teatro de la Scala', 'Milán, Italia', 2000,
         json.dumps(['18:00', '19:00', '20:00', '21:00']),
         json.dumps({'Luneta': 1500, 'Palco': 1100, 'Galería': 800}),
         'Vestimenta formal obligatoria. Idioma original con subtítulos.'),
        
        ('teatro', 'Cats - Teatro Metropólitan', 'Ciudad de México, México', 3000,
         json.dumps(['18:00', '19:00', '20:00', '21:00', '22:00']),
         json.dumps({'Luneta': 1000, 'Palco': 750, 'Galería': 500}),
         'Recomendado para mayores de 6 años. Obra en español.'),
        
        ('teatro', 'Mamma Mia - Teatro Metropólitan', 'Ciudad de México, México', 3000,
         json.dumps(['18:00', '19:00', '20:00', '21:00', '22:00']),
         json.dumps({'Luneta': 1000, 'Palco': 750, 'Galería': 500}),
         'Recomendado para mayores de 6 años. Obra en español.')
    ]
    
    # ==================== INSERTAR EVENTOS DE CINE ====================
    eventos_cine = [
        ('cine', 'Avengers: Endgame', 'Cinépolis - Ciudad de México', 100,
         json.dumps([f'{h}:00' for h in range(12, 23)]),
         json.dumps({
             'Tradicional': 0, 'PLUUS': 20, 'VIP': 50, 'Macro XE': 30,
             'Cinépolis Junior': 15, '4DX': 80, 'IMAX': 90, 'VR': 70, 'Screen X': 40
         }),
         'Clasificación: B. No se permite grabar. Idiomas: Español/Inglés.'),
        
        ('cine', 'Intensamente 2', 'Cinépolis - Ciudad de México', 100,
         json.dumps([f'{h}:00' for h in range(12, 23)]),
         json.dumps({
             'Tradicional': 0, 'PLUUS': 20, 'VIP': 50, 'Macro XE': 30,
             'Cinépolis Junior': 15, '4DX': 80, 'IMAX': 90, 'VR': 70, 'Screen X': 40
         }),
         'Clasificación: A. Recomendada para toda la familia.'),
        
        ('cine', 'Deadpool 3', 'Cinépolis - Ciudad de México', 100,
         json.dumps([f'{h}:00' for h in range(12, 23)]),
         json.dumps({
             'Tradicional': 0, 'PLUUS': 20, 'VIP': 50, 'Macro XE': 30,
             'Cinépolis Junior': 15, '4DX': 80, 'IMAX': 90, 'VR': 70, 'Screen X': 40
         }),
         'Clasificación: C. Solo mayores de 18 años. Contenido explícito.')
    ]
    
    # ==================== INSERTAR EVENTOS DE MUSEO ====================
    eventos_museo = [
        ('museo', 'Mona Lisa - Museo del Louvre', 'Paris, Francia', 5000,
         json.dumps([f'{h}:00' for h in range(9, 18)]),
         json.dumps({
             'General': 0, 'Visita Guiada': 15, 'Tour Especial': 25,
             'Acceso a Exposiciones Temporales': 20, 'Experiencia VIP': 50
         }),
         'No mochilas grandes. Prohibido flash. Silencio en salas. Horario: 9:00-18:00.'),
        
        ('museo', 'Arte Egipcio - Museo del Louvre', 'Paris, Francia', 4000,
         json.dumps([f'{h}:00' for h in range(9, 18)]),
         json.dumps({
             'General': 0, 'Visita Guiada': 15, 'Tour Especial': 25,
             'Acceso a Exposiciones Temporales': 20, 'Experiencia VIP': 50
         }),
         'No mochilas grandes. Prohibido flash. Silencio en salas.'),
        
        ('museo', 'Arte Moderno - Museo Metropolitano', 'Nueva York, USA', 4000,
         json.dumps([f'{h}:00' for h in range(9, 18)]),
         json.dumps({
             'General': 0, 'Visita Guiada': 20, 'Tour Especial': 30,
             'Acceso a Exposiciones Temporales': 25, 'Experiencia VIP': 60
         }),
         'No mochilas grandes. Prohibido flash. Silencio en salas.'),
        
        ('museo', 'Arte Prehispánico - Museo Nacional de Antropología', 'Ciudad de México, México', 3500,
         json.dumps([f'{h}:00' for h in range(9, 18)]),
         json.dumps({
             'General': 0, 'Visita Guiada': 10, 'Tour Especial': 20,
             'Acceso a Exposiciones Temporales': 15, 'Experiencia VIP': 40
         }),
         'No mochilas grandes. Prohibido flash. Silencio en salas.'),
        
        ('museo', 'Capilla Sixtina - Museo Vaticano', 'Roma, Italia', 3000,
         json.dumps([f'{h}:00' for h in range(9, 18)]),
         json.dumps({
             'General': 0, 'Visita Guiada': 25, 'Tour Especial': 35,
             'Acceso a Exposiciones Temporales': 30, 'Experiencia VIP': 70
         }),
         'Vestimenta modesta obligatoria. No fotos con flash. Silencio absoluto.')
    ]
    
    # Insertar todos los eventos
    cursor.executemany('''
        INSERT OR IGNORE INTO eventos 
        (tipo_evento, nombre, ubicacion, capacidad, horarios, precios, restricciones)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', eventos_teatro + eventos_cine + eventos_museo)
    
    conn.commit()
    conn.close()
    print("Tabla de eventos creada y poblada exitosamente!")

if __name__ == "__main__":
    crear_tabla_eventos()