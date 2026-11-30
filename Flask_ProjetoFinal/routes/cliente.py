from flask import Blueprint, render_template, request, jsonify
from database import get_connection
from datetime import datetime

cliente_bp = Blueprint("cliente", __name__, url_prefix="/clientes")




@cliente_bp.route("/")
def listar_clientes():
    with get_connection() as conn:
        clientes = conn.execute("""
            SELECT * FROM utilizadores
            WHERE role = 'cliente'
        """).fetchall()

    return render_template("clientes.html", clientes=clientes)

@cliente_bp.route("/adicionar", methods=["POST"])
def adicionar_cliente():
    dados = request.get_json()

    with get_connection() as conn:
        conn.execute("""
            INSERT INTO utilizadores
            (nome, email, password, role, telefone, documento_identificacao, criado_em)
            VALUES (?, ?, '', 'cliente', ?, ?, ?)
        """, (
            dados["nome"],
            dados["email"],
            dados["telefone"],
            dados["documento_identificacao"],
            datetime.now()
        ))
        conn.commit()

    return "Cliente adicionado!"


@cliente_bp.route("/editar/<int:id>", methods=["POST"])
def editar_cliente(id):
    dados = request.get_json()

    with get_connection() as conn:
        conn.execute("""
            UPDATE utilizadores
            SET nome=?, email=?, telefone=?, documento_identificacao=?
            WHERE id=? AND role='cliente'
        """, (
            dados["nome"],
            dados["email"],
            dados["telefone"],
            dados["documento_identificacao"],
            id
        ))
        conn.commit()

    return "Cliente atualizado!"


@cliente_bp.route("/eliminar/<int:id>", methods=["POST"])
def eliminar_cliente(id):
    with get_connection() as conn:
        vendas = conn.execute(
            "SELECT id FROM encomendas WHERE utilizador_id=?", (id,)
        ).fetchone()

        if vendas:
            return "Cliente tem vendas registadas."

        conn.execute("""
            DELETE FROM utilizadores
            WHERE id=? AND role='cliente'
        """, (id,))
        conn.commit()

    return "Cliente eliminado!"