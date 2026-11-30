import sqlite3
from flask import Blueprint, render_template
from database import get_connection

home_route = Blueprint("home", __name__)


@home_route.route("/")
def index():

    conexao = get_connection()
    conexao.row_factory = sqlite3.Row

    eventos = conexao.execute(
        "SELECT * FROM eventos"
    ).fetchall()

    conexao.close()

    return render_template("index.html", eventos=eventos)