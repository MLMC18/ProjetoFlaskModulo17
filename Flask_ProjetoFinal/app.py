from flask import Flask
from database import init_db
from routes.home import home_route
from routes.cliente import cliente_bp
from routes.auth import auth_route
from routes.eventos import eventos_bp
from routes.vendas import vendas_bp
from flask import Blueprint, request, jsonify, render_template, redirect, url_for

app = Flask(__name__)
app.secret_key = "chave-temporaria-para-sessoes"

init_db()

app.register_blueprint(home_route)
app.register_blueprint(cliente_bp)
app.register_blueprint(auth_route)
app.register_blueprint(eventos_bp)
app.register_blueprint(vendas_bp)

if __name__ == "__main__":
    app.run(debug=True)

