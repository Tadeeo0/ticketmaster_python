GLASS_STYLE = """
    QWidget {
        background: qlineargradient(
            spread:pad, x1:0, y1:0, x2:1, y2:1,
            stop:0 rgba(91, 131, 255, 240),
            stop:1 rgba(145, 234, 228, 240)
        );
        font-family: 'Segoe UI';
    }

    QFrame#glassCard {
        background: rgba(255,255,255,0.18);
        border-radius: 24px;
        border: 1px solid rgba(255,255,255,0.25);
    }

    QLabel {
    color: #2B2B2B;
    font-size: 16px;
    font-weight: 500;
    background: rgba(255, 255, 255, 0.22);
    border-radius: 10px;
    padding: 6px 12px;
    border: 1px solid rgba(255,255,255,0.25);
}

    QLabel#titulo {
        font-size: 34px;
        font-weight: 700;
        color: #06224D;   /* azul marino */

        background: rgba(255, 255, 255, 0.22);
        padding: 14px 50px;
        min-width: 260px;
        max-width: 330px;
        border-radius: 18px;
        border: 1px solid rgba(255,255,255,0.35);

        margin-bottom: 25px;
        qproperty-alignment: AlignCenter;
    }

    QLineEdit {
        background: rgba(255, 255, 255, 140);
        border-radius: 12px;
        padding: 12px;
        border: 1px solid rgba(255, 255, 255, 120);
        font-size: 16px;
        color: #1a1a1a;
    }

    QLineEdit:focus {
        border: 1px solid #80C2FF;
        background: rgba(255, 255, 255, 180);
    }

    QPushButton {
        background-color: rgba(255,255,255,180);
        border-radius: 14px;
        padding: 12px;
        border: 1px solid rgba(255,255,255,150);
        font-size: 17px;
        font-weight: 600;
        color: #2C2C2C;
    }

    QPushButton:hover {
        background-color: rgba(255,255,255,210);
    }
    
    /* ============================
   BOTONES DE ASIENTOS
   ============================*/

QPushButton.asiento-disponible {
    background-color: rgba(255,255,255,0.25);
    border-radius: 8px;
    border: 1px solid rgba(255,255,255,0.35);
    font-weight: 600;
    color: #06224D;   /* azul marino */
}

QPushButton.asiento-disponible:hover {
    background-color: rgba(180, 220, 255, 0.45);
}

QPushButton.asiento-seleccionado {
    background-color: #2ECC71;  /* verde */
    color: white;
    border-radius: 8px;
    font-weight: bold;
}

QPushButton.asiento-ocupado {
    background-color: #E74C3C;  /* rojo */
    color: white;
    border-radius: 8px;
    font-weight: bold;
}

/* ----------- ASIENTOS (Disponibles) ------------- */
QPushButton[class="asiento-disponible"] {
    min-width: 48px;
    min-height: 48px;
    font-size: 18px;
    font-weight: bold;
    border-radius: 10px;
    background: rgba(255,255,255,0.35);
    color: #06224D;
    border: 1px solid rgba(255,255,255,0.50);
}

/* Hover */
QPushButton[class="asiento-disponible"]:hover {
    background: rgba(255,255,255,0.55);
}

/* ----------- SELECCIONADO ------------- */
QPushButton[class="asiento-seleccionado"] {
    min-width: 48px;
    min-height: 48px;
    font-size: 18px;
    font-weight: bold;
    border-radius: 10px;
    background: #0A4FFF;
    color: white;
    border: 1px solid rgba(255,255,255,0.60);
}

/* ----------- OCUPADO ------------- */
QPushButton[class="asiento-ocupado"] {
    min-width: 48px;
    min-height: 48px;
    font-size: 18px;
    font-weight: bold;
    border-radius: 10px;
    background: #C62828;
    color: white;
    border: 1px solid rgba(255,255,255,0.40);
}
QPushButton[estado="libre"] {
    background: rgba(255,255,255,0.25);
    color: #06224D;
    border-radius: 10px;
    border: 1px solid rgba(255,255,255,0.45);
    font-weight: 600;
}

QPushButton[estado="libre"]:hover {
    background: rgba(255,255,255,0.45);
}

QPushButton[estado="seleccionado"] {
    background: #0A4FFF;   /* azul fuerte */
    color: white;
    border-radius: 10px;
    font-weight: bold;
    border: 1px solid rgba(255,255,255,0.60);
}

QPushButton[estado="ocupado"] {
    background: #C62828;   /* rojo */
    color: white;
    border-radius: 10px;
    font-weight: bold;
    border: 1px solid rgba(255,255,255,0.40);
}


"""
