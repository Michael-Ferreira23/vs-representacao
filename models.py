
from database import db


class Comprador(db.Model):
    __tablename__ = "comprador"

    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(150), nullable=False)

    enderecos = db.relationship(
        "Endereco",
        back_populates="comprador",
        cascade="all, delete-orphan"
    )


class Endereco(db.Model):
    __tablename__ = "endereco"

    id = db.Column(db.Integer, primary_key=True)

    comprador_id = db.Column(
        db.Integer,
        db.ForeignKey("comprador.id"),
        nullable=False
    )

    logradouro = db.Column(db.String(150), nullable=False)
    numero = db.Column(db.String(20), nullable=False)
    bairro = db.Column(db.String(100), nullable=False)
    cidade = db.Column(db.String(100), nullable=False)
    estado = db.Column(db.String(2), nullable=False)
    cep = db.Column(db.String(9), nullable=False)
    complemento = db.Column(db.String(150))

    comprador = db.relationship(
        "Comprador",
        back_populates="enderecos"
    )
