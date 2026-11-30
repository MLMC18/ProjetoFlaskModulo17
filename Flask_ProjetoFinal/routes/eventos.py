from flask import Blueprint, request, jsonify, render_template, redirect, url_for
from database import get_connection

eventos_bp = Blueprint("eventos", __name__, url_prefix="/eventos")


@eventos_bp.route("/", methods=["GET"])
def listar_eventos():

    conexao = get_connection()
    cursor = conexao.cursor()

    pesquisa = request.args.get("pesquisa", "")
    data = request.args.get("data", "")

    cursor.execute("""
        SELECT * FROM eventos
        WHERE (nome LIKE ? OR local LIKE ?)
        AND data LIKE ?
    """, (f"%{pesquisa}%", f"%{pesquisa}%", f"%{data}%"))

    eventos = cursor.fetchall()
    conexao.close()

    if request.args.get("formato") == "json":
        return jsonify(eventos)

    return render_template("eventos.html", eventos=eventos)


@eventos_bp.route("/", methods=["POST"])
def criar_evento():

    nome = request.form["nome"]
    descricao = request.form["descricao"]
    data = request.form["data"]
    local = request.form["local"]
    preco = request.form["preco_geral"]

    conexao = get_connection()
    cursor = conexao.cursor()

    cursor.execute("""
        INSERT INTO eventos
        (nome, descricao, data, local, preco_geral, tipo_lugares)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        nome,
        descricao,
        data,
        local,
        float(preco),
        "geral"
    ))

    conexao.commit()
    conexao.close()

    return redirect(url_for("eventos.listar_eventos"))

@eventos_bp.route("/<int:id>", methods=["PUT"])
def editar_evento(id):

    dados = request.json

    conexao = get_connection()
    cursor = conexao.cursor()

    cursor.execute("""
        UPDATE eventos
        SET nome = ?, descricao = ?, data = ?, local = ?, preco_geral = ?
        WHERE id = ?
    """, (
        dados["nome"],
        dados.get("descricao", ""),
        dados["data"],
        dados["local"],
        dados["preco_geral"],
        id
    ))

    conexao.commit()
    conexao.close()

    return jsonify({"mensagem": "Evento atualizado com sucesso"})


@eventos_bp.route("/<int:id>", methods=["DELETE"])
def apagar_evento(id):

    conexao = get_connection()
    cursor = conexao.cursor()

    cursor.execute("""
        SELECT COUNT(*)
        FROM itens_encomenda
        WHERE lugar_id IN (
            SELECT id FROM lugares WHERE evento_id = ?
        )
    """, (id,))

    if cursor.fetchone()[0] > 0:
        conexao.close()
        return jsonify({"erro": "Evento tem encomendas associadas"}), 400

    cursor.execute("DELETE FROM lugares WHERE evento_id = ?", (id,))
    cursor.execute("DELETE FROM eventos WHERE id = ?", (id,))

    conexao.commit()
    conexao.close()

    return jsonify({"mensagem": "Evento apagado com sucesso"})