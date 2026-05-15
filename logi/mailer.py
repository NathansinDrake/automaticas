import smtplib
from email.message import EmailMessage
from email.utils import formataddr
import os
from contactos import DIRECTORIO, DESTINATARIOS_REPORTE
from dotenv import load_dotenv
load_dotenv(os.path.join(os.path.dirname(__file__), '..', '.env'))

def enviar_reporte(ruta_archivo, cantidad_estudiantes):
    nombre_emisor = "Soporte Abblo"
    nombre_simple = "Rodolfo Pineda"

    SMTP_SERVER = os.getenv("SMTP_SERVER")
    SMTP_PORT = int(os.getenv("SMTP_PORT", 465)) 
    REMITENTE = os.getenv("SMTP_REMITENTE")
    PASSWORD = os.getenv("SMTP_PASSWORD")

    if not PASSWORD or not REMITENTE:
        print("❌ Error: No se encontraron las credenciales en el archivo .env")
        return False

    if SMTP_SERVER is None or REMITENTE is None or PASSWORD is None:
        raise ValueError("❌ Faltan configuraciones importantes en el archivo .env")

    try:
        with smtplib.SMTP_SSL(SMTP_SERVER, SMTP_PORT) as smtp:
            smtp.login(REMITENTE, PASSWORD)
            
            for correo in DESTINATARIOS_REPORTE:
                nombre_destinatario = DIRECTORIO.get(correo, "Estimado(a) usuario(a)")
                
                msg = EmailMessage()
                msg['Subject'] = f"Reporte de Estudiantes de Abblo - {cantidad_estudiantes} Registros"
                msg['From'] = formataddr((nombre_emisor, REMITENTE))
                msg['To'] = correo
                msg['Bcc'] = REMITENTE 

                cuerpo = (
                    f"Buen día, {nombre_destinatario}.\n\n"
                    f"Soy {nombre_simple} de {nombre_emisor}.\n\n"
                    f"Le informo que han sido procesados {cantidad_estudiantes} "
                    f"estudiantes exitosamente.\n\n"
                    f"Adjunto encontrará el reporte por excel.\n\n"
                    f"Saludos cordiales."
                )
                msg.set_content(cuerpo)
                with open(ruta_archivo, 'rb') as f:
                    msg.add_attachment(
                        f.read(), 
                        maintype='application', 
                        subtype='octet-stream', 
                        filename=os.path.basename(ruta_archivo)
                    )
            
                smtp.send_message(msg)
                print(f"✅ Reporte enviado y respaldado para: {nombre_destinatario}")
            
        return True
    except Exception as e:
        print(f"❌ Error crítico en el módulo de correo: {e}")
        return False