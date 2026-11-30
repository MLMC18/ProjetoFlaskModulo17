from flask import Blueprint, render_template, request
from db import get_db_connection

registo_bp = Blueprint("registo", __name__)


@registo_bp.route("/historico")
def historico():
    evento_id = request.args.get("evento_id", type=int)
    utilizador_id = request.args.get("utilizador_id", type=int)

    conn = get_db_connection()
    cur = conn.cursor(dictionary=True)

    cur.execute("SELECT id, titulo FROM Eventos ORDER BY titulo")
    eventos = cur.fetchall()

    cur.execute("SELECT id, nome FROM utilizadores ORDER BY nome")
    utilizadores = cur.fetchall()

    sql = """
        SELECT e.id AS encomenda_id, e.data_encomenda, e.valor_total, e.estado,
               u.nome AS cliente, ie.quantidade, ie.preco_unitario, ie.total_linha,
               ev.id AS evento_id, ev.titulo AS evento, l.fila, l.numero_lugar
        FROM encomendas e
        JOIN utilizadores u ON u.id = e.utilizador_id
        JOIN itens_encomenda ie ON ie.encomenda_id = e.id
        LEFT JOIN lugares l ON l.id = ie.lugar_id
        LEFT JOIN Eventos ev ON ev.id = l.evento_id
        WHERE 1=1
    """
    params = []

    if evento_id:
        sql += " AND ev.id = %s"
        params.append(evento_id)

    if utilizador_id:
        sql += " AND u.id = %s"
        params.append(utilizador_id)

    sql += " ORDER BY e.data_encomenda DESC"
    cur.execute(sql, params)
    vendas = cur.fetchall()

    cur.close()
    conn.close()

    return render_template(
        "historico.html",
        vendas=vendas,
        eventos=eventos,
        utilizadores=utilizadores,
        evento_id=evento_id,
        utilizador_id=utilizador_id,
    )


@registo_bp.route("/registo")
def registo():
    data_inicio = request.args.get("data_inicio", "")
    data_fim = request.args.get("data_fim", "")

    conn = get_db_connection()
    cur = conn.cursor(dictionary=True)

    cur.execute("""
        SELECT ev.id, ev.titulo, ev.capacidade,
               COUNT(CASE WHEN l.estado = 'vendido' THEN 1 END) AS vendidos
        FROM Eventos ev
        LEFT JOIN lugares l ON l.evento_id = ev.id
        GROUP BY ev.id, ev.titulo, ev.capacidade
        ORDER BY ev.data_evento DESC
    """)
    ocupacao = cur.fetchall()

    for o in ocupacao:
        if o["capacidade"] and o["capacidade"] > 0:
            o["percentagem"] = round((o["vendidos"] / o["capacidade"]) * 100, 1)
        else:
            o["percentagem"] = 0

    if data_inicio and data_fim:
        cur.execute(
            "SELECT COALESCE(SUM(valor), 0) AS total FROM faturas WHERE DATE(data_fatura) BETWEEN %s AND %s",
            (data_inicio, data_fim),
        )
    else:
        cur.execute("SELECT COALESCE(SUM(valor), 0) AS total FROM faturas")

    receita_total = round(float(cur.fetchone()["total"]), 2)

    cur.close()
    conn.close()

    return render_template(
        "registo.html",
        ocupacao=ocupacao,
        receita_total=receita_total,
        data_inicio=data_inicio,
        data_fim=data_fim,
    )