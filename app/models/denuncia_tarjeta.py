from app.database import db
from datetime import datetime


class DenunciaTarjeta(db.Model):
    __tablename__ = "denuncias_tarjeta"

    id = db.Column(db.Integer, primary_key=True)
    tarjeta_id = db.Column(db.Integer,db.ForeignKey("tarjetas.id"),nullable=False)
    motivo = db.Column(db.String(50), nullable=False)
    fecha = db.Column(db.DateTime, default=datetime.now)
    estado = db.Column(db.String(50), default="Pendiente")

    tarjeta = db.relationship("Tarjeta",backref="denuncias")

    def __repr__(self):
        return f"<DenunciaTarjeta {self.id}>"
    