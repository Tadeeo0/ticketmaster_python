from twilio.rest import Client
from twilio.base.exceptions import TwilioRestException
from dotenv import load_dotenv
import os
import sys


def get_env_path():
    # Cuando corre como EXE (PyInstaller)
    if getattr(sys, 'frozen', False):
        base_path = sys._MEIPASS
    else:
        base_path = os.path.dirname(os.path.abspath(__file__))

    return os.path.join(base_path, ".env")

# Cargar .env desde la ubicación correcta
load_dotenv(get_env_path())

# Obtener variables
ACCOUNT_SID = os.getenv("ACCOUNT_SID")
AUTH_TOKEN = os.getenv("AUTH_TOKEN")
TWILIO_WHATSAPP = os.getenv("TWILIO_WHATSAPP", "whatsapp:+14155238886")

def enviar_boleto_whatsapp(telefono_destino, mensaje):
    try:
        client = Client(ACCOUNT_SID, AUTH_TOKEN)

        mensaje_enviado = client.messages.create(
            from_=TWILIO_WHATSAPP,
            body=mensaje,
            to=f"whatsapp:+521{telefono_destino}"
        )

        print("✅ Mensaje enviado con SID:", mensaje_enviado.sid)
        return True

    except TwilioRestException as e:
        if e.code == 63003:
            print("El número NO tiene WhatsApp habilitado (Error 63003).")
            return "numero_sin_whatsapp"

        print(f"Error al enviar ({e.code}): {e.msg}")
        return False

    except Exception as e:
        print("Error desconocido:", e)
        return False
