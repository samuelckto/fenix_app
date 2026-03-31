from app import db
from datetime import datetime

class Cliente(db.Model):
    __tablename__ = 'clientes'

    id         = db.Column(db.Integer, primary_key=True)
    nombre     = db.Column(db.String(200), nullable=False)
    empresa    = db.Column(db.String(200))
    email      = db.Column(db.String(150))
    telefono   = db.Column(db.String(30))
    direccion  = db.Column(db.Text)
    rfc        = db.Column(db.String(20))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    cotizaciones = db.relationship('Cotizacion', backref='cliente', lazy=True)

    def to_dict(self):
        return {
            'id':       self.id,
            'nombre':   self.nombre,
            'empresa':  self.empresa,
            'email':    self.email,
            'telefono': self.telefono,
            'rfc':      self.rfc,
        }

    def __repr__(self):
        return f'<Cliente {self.nombre}>'
