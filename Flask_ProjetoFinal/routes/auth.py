
import sqlite3
from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash
from database import get_connection

auth_route = Blueprint("auth", __name__)



@auth_route.route("/registo", methods=["GET", "POST"])
def registo():

    if request.method == "POST":

        nome = request.form["nome"]
        email = request.form["email"]
        password = request.form["password"]
        role = request.form.get("role", "operador")

        conn = get_connection()
        cur = conn.cursor()

        cur.execute("SELECT id FROM utilizadores WHERE email = ?", (email,))
        utilizador = cur.fetchone()

        if utilizador:
            flash("Este email já está registado.")
            conn.close()
            return render_template("registo.html")

        password_hash = generate_password_hash(password)

        cur.execute(
            "INSERT INTO utilizadores (nome, email, password, role) VALUES (?, ?, ?, ?)",
            (nome, email, password_hash, role)
        )

        conn.commit()
        conn.close()

        flash("Conta criada com sucesso!")
        return redirect(url_for("auth.login"))

    return render_template("registo.html")


@auth_route.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form["email"]
        password = request.form["password"]

        conn = get_connection()
        cur = conn.cursor()

        cur.execute(
            "SELECT id, nome, password, role FROM utilizadores WHERE email = ?",
            (email,)
        )

        utilizador = cur.fetchone()
        conn.close()

        if utilizador and check_password_hash(utilizador[2], password):

            session["user_id"] = utilizador[0]
            session["user_nome"] = utilizador[1]
            session["role"] = utilizador[3]

            flash("Login efetuado com sucesso!")
            return redirect("/")

        else:
            flash("Email ou password incorretos.")

    return render_template("login.html")



@auth_route.route("/logout")
def logout():

    session.clear()

    flash("Sessão terminada com sucesso!")
    return redirect(url_for("auth.login"))
