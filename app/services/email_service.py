from flask_mail import Message
from app import mail
import io

def enviar_cotizacion(email_destino, cotizacion, pdf_bytes):
    msg = Message(
        subject=f'Cotización {cotizacion.folio} — Grupo Fénix',
        recipients=[email_destino],
        body=f"""
Estimado/a {cotizacion.cliente.nombre},

Adjunto encontrará la cotización {cotizacion.folio} de Grupo Fénix.

Total: ${float(cotizacion.total):,.2f} MXN (IVA incluido)
Fecha: {cotizacion.created_at.strftime('%d/%m/%Y')}

Esta cotización tiene una vigencia de 30 días.

Para cualquier duda o aclaración, no dude en contactarnos.

Atentamente,
GRUPO FÉNIX — Ingeniería, Proyectos y Construcciones

Ing. Juan Miguel V. Elizondo   |   Tel: (844) 122 40 14
Ing. José Luis Farias           |   Tel: (844) 110 05 24
ventasipcfenix@outlook.com  |  ipcfenix@gmail.com
        """.strip()
    )
    msg.attach(
        filename=f'{cotizacion.folio}.pdf',
        content_type='application/pdf',
        data=pdf_bytes
    )
    mail.send(msg)
