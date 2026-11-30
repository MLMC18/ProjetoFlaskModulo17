
import sqlite3
import os
from werkzeug.security import generate_password_hash


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "database.db")



def get_connection():
    conexao = sqlite3.connect(DB_PATH)
    conexao.execute("PRAGMA foreign_keys = ON")
    return conexao



def init_db():

    conexao = get_connection()
    cursor = conexao.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS eventos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            descricao TEXT,
            data DATE,
            local TEXT,
            preco_geral REAL DEFAULT 0,
            tipo_lugares TEXT DEFAULT 'geral',
            capacidade INTEGER DEFAULT 0
        )
    """)


    cursor.execute("""
        CREATE TABLE IF NOT EXISTS lugares (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            evento_id INTEGER NOT NULL,
            fila TEXT,
            numero INTEGER,
            estado TEXT DEFAULT 'disponivel',
            setor TEXT,
            preco_base REAL DEFAULT 0,
            FOREIGN KEY (evento_id) REFERENCES eventos(id)
        )
    """)


    cursor.execute("""
        CREATE TABLE IF NOT EXISTS utilizadores (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'operador'
        )
    """)


    cursor.execute("""
        CREATE TABLE IF NOT EXISTS encomendas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            utilizador_id INTEGER NOT NULL,
            data_encomenda DATETIME DEFAULT CURRENT_TIMESTAMP,
            estado TEXT DEFAULT 'pendente',
            total REAL DEFAULT 0,
            FOREIGN KEY (utilizador_id) REFERENCES utilizadores(id)
        )
    """)


    cursor.execute("""
    CREATE TABLE IF NOT EXISTS itens_encomenda (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        encomenda_id INTEGER NOT NULL,
        evento_id INTEGER NOT NULL,
        lugar_id INTEGER,
        preco REAL NOT NULL,
        quantidade INTEGER DEFAULT 1,
        tipo_bilhete TEXT DEFAULT 'inteira',
        FOREIGN KEY (encomenda_id) REFERENCES encomendas(id),
        FOREIGN KEY (evento_id) REFERENCES eventos(id),
        FOREIGN KEY (lugar_id) REFERENCES lugares(id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS faturas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            encomenda_id INTEGER NOT NULL,
            numero_fatura TEXT UNIQUE NOT NULL,
            data_emissao DATETIME DEFAULT CURRENT_TIMESTAMP,
            valor_total REAL NOT NULL,
            FOREIGN KEY (encomenda_id) REFERENCES encomendas(id)
        )
    """)
    
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS bilhetes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        utilizador_id INTEGER NOT NULL,
        evento_id INTEGER NOT NULL,
        tipo_bilhete TEXT NOT NULL,
        quantidade INTEGER NOT NULL,
        preco_unitario REAL NOT NULL,
        total REAL NOT NULL,
        data_compra DATETIME DEFAULT CURRENT_TIMESTAMP,
        estado TEXT DEFAULT 'registado',
        FOREIGN KEY (utilizador_id) REFERENCES utilizadores(id),
        FOREIGN KEY (evento_id) REFERENCES eventos(id)
        )
    """)


    cursor.execute("SELECT COUNT(*) FROM utilizadores")
    quantidade = cursor.fetchone()[0]


    if quantidade == 0:

        cursor.execute("""
            INSERT INTO utilizadores
            (nome, email, password, role)
            VALUES (?, ?, ?, ?)
        """, (
            "Administrador",
            "admin@admin.com",
            generate_password_hash("admin123"),
            "admin"
        ))


    conexao.commit()


    conexao.close()



if __name__ == "__main__":
    init_db()
    print("Base de dados criada com sucesso!")
