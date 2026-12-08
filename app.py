import re
import os
from dotenv import load_dotenv
from flask import Flask, render_template, request, redirect, url_for, flash
from database import db
from models import Comprador, Endereco

load_dotenv()
app = Flask(__name__)

app.config["SECRET_KEY"] = os.getenv(
    "SECRET_KEY",
    "vs-representacao-chave"
)

app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv(
    "DATABASE_URL",
    "sqlite:///compradores.db"
)

app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)


def validar_cep(cep):
    return re.fullmatch(r"\d{5}-?\d{3}", cep) is not None


def validar_estado(estado):
    return re.fullmatch(r"[A-Z]{2}", estado) is not None


@app.route("/")
def inicio():

    busca = request.args.get("busca", "").strip()

    consulta = Comprador.query

    if busca:
        consulta = consulta.join(Comprador.enderecos).filter(
            db.or_(
                Comprador.nome.ilike(f"%{busca}%"),
                Endereco.cidade.ilike(f"%{busca}%")
            )
        ).distinct()

    compradores = consulta.order_by(Comprador.nome).all()

    return render_template(
        "dashboard.html",
        compradores=compradores,
        busca=busca
    )


@app.route("/cadastrar-comprador", methods=["POST"])
def cadastrar_comprador():

    nome = request.form.get("nome", "").strip()
    logradouro = request.form.get("logradouro", "").strip()
    numero = request.form.get("numero", "").strip()
    bairro = request.form.get("bairro", "").strip()
    cidade = request.form.get("cidade", "").strip()
    estado = request.form.get("estado", "").strip().upper()
    cep = request.form.get("cep", "").strip()
    complemento = request.form.get("complemento", "").strip()

    if not all([nome, logradouro, numero, bairro, cidade, estado, cep]):
        flash("Preencha todos os campos obrigatórios.", "erro")
        return redirect(url_for("inicio"))
    if not validar_cep(cep):
        flash("Informe um CEP válido com 8 números.", "erro")
        return redirect(url_for("inicio"))

    if not validar_estado(estado):
        flash("Informe uma sigla de estado válida com duas letras.", "erro")
        return redirect(url_for("inicio"))

    try:
        comprador = Comprador(nome=nome)

        endereco = Endereco(
            logradouro=logradouro,
            numero=numero,
            bairro=bairro,
            cidade=cidade,
            estado=estado,
            cep=cep,
            complemento=complemento or None
        )

        comprador.enderecos.append(endereco)

        db.session.add(comprador)
        db.session.commit()

        flash("Comprador cadastrado com sucesso!", "sucesso")

    except Exception:
        db.session.rollback()
        flash("Não foi possível realizar o cadastro.", "erro")

    return redirect(url_for("inicio"))


@app.route("/editar-comprador/<int:id>", methods=["GET", "POST"])
def editar_comprador(id):

    comprador = db.session.get(Comprador, id)

    if comprador is None:
        flash("Comprador não encontrado.", "erro")
        return redirect(url_for("inicio"))

    endereco = comprador.enderecos[0] if comprador.enderecos else None

    if endereco is None:
        flash("Este comprador não possui endereço cadastrado.", "erro")
        return redirect(url_for("inicio"))

    if request.method == "POST":

        nome = request.form.get("nome", "").strip()
        logradouro = request.form.get("logradouro", "").strip()
        numero = request.form.get("numero", "").strip()
        bairro = request.form.get("bairro", "").strip()
        cidade = request.form.get("cidade", "").strip()
        estado = request.form.get("estado", "").strip().upper()
        cep = request.form.get("cep", "").strip()
        complemento = request.form.get("complemento", "").strip()

        if not all([nome, logradouro, numero, bairro, cidade, estado, cep]):
            flash("Preencha todos os campos obrigatórios.", "erro")

        elif len(estado) != 2:
            flash("Informe a sigla do estado com duas letras.", "erro")

        elif not validar_cep(cep):
            flash("Informe um CEP válido com 8 números.", "erro")

        else:
            try:
                comprador.nome = nome

                endereco.logradouro = logradouro
                endereco.numero = numero
                endereco.bairro = bairro
                endereco.cidade = cidade
                endereco.estado = estado
                endereco.cep = cep
                endereco.complemento = complemento or None

                db.session.commit()

                flash("Cadastro atualizado com sucesso!", "sucesso")
                return redirect(url_for("inicio"))

            except Exception:
                db.session.rollback()
                flash("Não foi possível atualizar o cadastro.", "erro")

    return render_template(
        "editar.html",
        comprador=comprador,
        endereco=endereco
    )


@app.route("/excluir-comprador/<int:id>", methods=["POST"])
def excluir_comprador(id):

    comprador = db.session.get(Comprador, id)

    if comprador is None:
        flash("Comprador não encontrado.", "erro")
        return redirect(url_for("inicio"))

    try:
        db.session.delete(comprador)
        db.session.commit()

        flash("Comprador excluído com sucesso!", "sucesso")

    except Exception:
        db.session.rollback()
        flash("Não foi possível excluir o comprador.", "erro")

    return redirect(url_for("inicio"))


with app.app_context():
    db.create_all()


if __name__ == "__main__":
    app.run(debug=True)
