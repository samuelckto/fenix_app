from app import db
from datetime import datetime

class Producto(db.Model):
    __tablename__ = 'productos'

    id          = db.Column(db.Integer, primary_key=True)
    nombre      = db.Column(db.String(200), nullable=False)
    categoria   = db.Column(db.String(100), nullable=False)
    unidad      = db.Column(db.String(50),  nullable=False)
    precio_base = db.Column(db.Numeric(12, 4), nullable=False)
    descripcion = db.Column(db.Text, nullable=True)
    activo      = db.Column(db.Boolean, default=True)
    created_at  = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at  = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationship
    detalles = db.relationship('DetalleCotizacion', backref='producto', lazy=True)

    def to_dict(self):
        return {
            'id':          self.id,
            'nombre':      self.nombre,
            'categoria':   self.categoria,
            'unidad':      self.unidad,
            'precio_base': float(self.precio_base),
            'descripcion': self.descripcion,
            'activo':      self.activo,
        }

    def __repr__(self):
        return f'<Producto {self.nombre}>'
