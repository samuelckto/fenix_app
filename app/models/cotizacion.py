from app import db
from datetime import datetime
import random, string

def generar_folio():
    año  = datetime.now().year
    rand = ''.join(random.choices(string.digits, k=4))
    return f"COT-{año}-{rand}"

class Cotizacion(db.Model):
    __tablename__ = 'cotizaciones'

    id           = db.Column(db.Integer, primary_key=True)
    folio        = db.Column(db.String(30), unique=True, nullable=False, default=generar_folio)
    cliente_id   = db.Column(db.Integer, db.ForeignKey('clientes.id'), nullable=False)
    estado       = db.Column(db.String(30), default='borrador')  # borrador/enviada/aceptada/rechazada
    notas        = db.Column(db.Text)
    subtotal     = db.Column(db.Numeric(14, 4), default=0)
    iva_total    = db.Column(db.Numeric(14, 4), default=0)
    total        = db.Column(db.Numeric(14, 4), default=0)
    creado_por   = db.Column(db.Integer, db.ForeignKey('usuarios.id'))
    created_at   = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at   = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    detalles     = db.relationship('DetalleCotizacion', backref='cotizacion',
                                   lazy=True, cascade='all, delete-orphan')

    def calcular_totales(self, iva_rate):
        subtotal = sum(float(d.importe_base) for d in self.detalles)
        iva      = subtotal * float(iva_rate)
        self.subtotal  = subtotal
        self.iva_total = iva
        self.total     = subtotal + iva

    def to_dict(self):
        return {
            'id':        self.id,
            'folio':     self.folio,
            'estado':    self.estado,
            'subtotal':  float(self.subtotal),
            'iva_total': float(self.iva_total),
            'total':     float(self.total),
            'created_at': self.created_at.strftime('%d/%m/%Y'),
        }

    def __repr__(self):
        return f'<Cotizacion {self.folio}>'


class DetalleCotizacion(db.Model):
    __tablename__ = 'detalle_cotizacion'

    id              = db.Column(db.Integer, primary_key=True)
    cotizacion_id   = db.Column(db.Integer, db.ForeignKey('cotizaciones.id'), nullable=False)
    producto_id     = db.Column(db.Integer, db.ForeignKey('productos.id'), nullable=False)
    cantidad        = db.Column(db.Numeric(10, 2), nullable=False)
    precio_base     = db.Column(db.Numeric(12, 4), nullable=False)   # snapshot al momento
    importe_base    = db.Column(db.Numeric(14, 4), nullable=False)   # cantidad * precio_base

    def to_dict(self, iva_rate=0.16):
        precio_iva  = float(self.precio_base) * (1 + float(iva_rate))
        importe_iva = float(self.cantidad) * precio_iva
        return {
            'id':           self.id,
            'producto_id':  self.producto_id,
            'nombre':       self.producto.nombre if self.producto else '',
            'unidad':       self.producto.unidad if self.producto else '',
            'cantidad':     float(self.cantidad),
            'precio_base':  float(self.precio_base),
            'precio_iva':   precio_iva,
            'importe_base': float(self.importe_base),
            'importe_iva':  importe_iva,
        }
