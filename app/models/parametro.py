from app import db
from datetime import datetime

class Parametro(db.Model):
    __tablename__ = 'parametros'

    id          = db.Column(db.Integer, primary_key=True)
    nombre      = db.Column(db.String(50), unique=True, nullable=False)
    valor       = db.Column(db.Numeric(8, 4), nullable=False)
    descripcion = db.Column(db.String(200))
    updated_at  = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    @staticmethod
    def get(nombre, default=0.0):
        p = Parametro.query.filter_by(nombre=nombre).first()
        return float(p.valor) if p else default

    def to_dict(self):
        return {
            'id':          self.id,
            'nombre':      self.nombre,
            'valor':       float(self.valor),
            'descripcion': self.descripcion,
        }

    def __repr__(self):
        return f'<Parametro {self.nombre}={self.valor}>'
