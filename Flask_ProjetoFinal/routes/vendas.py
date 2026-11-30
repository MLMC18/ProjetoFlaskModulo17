from datetime import datetime
import sqlite3
from database import get_connection
from flask import Blueprint, current_app, jsonify, render_template, request, session

vendas_bp = Blueprint("vendas", __name__, url_prefix="/vendas")


def ligar_bd():
    db = sqlite3.connect(current_app.config("database.db"))
    db.row_factory = sqlite3.Row
    return db


def erro(msg, code=400):
    return jsonify({"erro": msg}), code

@vendas_bp.route("/<int:id>", methods=["GET"])
def bilheteira(id):

    conexao = get_connection()
    conexao.row_factory = sqlite3.Row

    evento = conexao.execute(
        "SELECT * FROM eventos WHERE id = ?", (id,)
    ).fetchone()

    conexao.close()

    if not evento:
        return "Evento não encontrado!"

    return render_template("bilheteira.html", evento=evento)

@vendas_bp.route("/comprar/<int:id>", methods=["GET", "POST"])
def comprar(id):

    utilizador_id = session.get("user_id")
    

    if not utilizador_id:
        return "Tens de iniciar sessão para comprar um bilhete."

    conexao = get_connection()
    conexao.row_factory = sqlite3.Row

    evento = conexao.execute(
        "SELECT * FROM eventos WHERE id = ?", (id,)
    ).fetchone()

    if not evento:
        conexao.close()
        return "Evento não encontrado."

    if request.method == "POST":

        tipo = request.form["tipo_bilhete"]
        quantidade = int(request.form["quantidade"])

        if tipo not in ["inteira", "reduzida"] or quantidade <= 0:
            conexao.close()
            return "Dados da compra inválidos."

        preco = evento["preco_geral"]

        if tipo == "reduzida":
            preco = preco * 0.5

        total = preco * quantidade

        conexao.execute("""
            INSERT INTO bilhetes
            (utilizador_id, evento_id, tipo_bilhete,
             quantidade, preco_unitario, total)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            utilizador_id,
            id,
            tipo,
            quantidade,
            preco,
            total
        ))

        conexao.commit()
        conexao.close()

        return render_template(
            "bilheteria.html",
            evento=evento,
            sucesso=True,
            total=total
        )

    conexao.close()

    return render_template("bilheteria.html", evento=evento)


@vendas_bp.route("/fatura/<int:id>", methods=["GET"])
def fatura(id):
    uid = session.get("utilizador_id")
    if not uid:
        return erro("Utilizador não autenticado", 401)

    db = ligar_bd()
    encomenda = db.execute(
        "SELECT * FROM encomendas WHERE id = ? AND utilizador_id = ?",
        (id, uid),
    ).fetchone()
    if not encomenda:
        db.close()
        return erro("Encomenda não encontrada", 404)

    fatura = db.execute("SELECT * FROM faturas WHERE encomenda_id = ?", (id,)).fetchone()
    itens = db.execute(
        """
        SELECT i.*, e.titulo
        FROM itens_encomenda i
        JOIN eventos e ON e.id = i.evento_id
        WHERE i.encomenda_id = ?
        """,
        (id,),
    ).fetchall()
    db.close()

    return render_template("faturas.html", fatura=fatura, encomenda=encomenda, bilhetes=itens)