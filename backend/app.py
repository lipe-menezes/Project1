from flask import Flask, request, jsonify
from flask_cors import CORS
import sqlite3
import time
import jwt
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
CORS(app)

DB_PATH = "database.db"
import os
JWT_SECRET = os.environ.get("JWT_SECRET", "dev_secret_local")

JWT_EXP_SECONDS = 60 * 60  # 1h


def db_connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = db_connect()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            created_at INTEGER NOT NULL
        );
    """)
    conn.commit()
    conn.close()


def make_token(user_id: int, email: str):
    payload = {
        "sub": user_id,
        "email": email,
        "iat": int(time.time()),
        "exp": int(time.time()) + JWT_EXP_SECONDS
    }
    return jwt.encode(payload, JWT_SECRET, algorithm="HS256")


def require_auth():
    auth = request.headers.get("Authorization", "")
    if not auth.startswith("Bearer "):
        return None
    token = auth.replace("Bearer ", "").strip()
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
        return payload
    except jwt.ExpiredSignatureError:
        return "expired"
    except jwt.InvalidTokenError:
        return "invalid"


@app.get("/health")
def health():
    return jsonify({"status": "ok"})


@app.post("/auth/register")
def register():
    data = request.get_json(force=True)
    name = (data.get("name") or "").strip()
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""

    if not name or not email or not password:
        return jsonify({"error": "Preencha nome, email e senha."}), 400
    if len(password) < 6:
        return jsonify({"error": "Senha deve ter pelo menos 6 caracteres."}), 400

    password_hash = generate_password_hash(password)

    try:
        conn = db_connect()
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO users (name, email, password_hash, created_at) VALUES (?, ?, ?, ?)",
            (name, email, password_hash, int(time.time()))
        )
        conn.commit()
        user_id = cur.lastrowid
        conn.close()

        token = make_token(user_id, email)
        return jsonify({"message": "Usuário criado com sucesso.", "token": token}), 201

    except sqlite3.IntegrityError:
        return jsonify({"error": "Email já cadastrado."}), 409


@app.post("/auth/login")
def login():
    data = request.get_json(force=True)
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""

    if not email or not password:
        return jsonify({"error": "Informe email e senha."}), 400

    conn = db_connect()
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE email = ?", (email,))
    row = cur.fetchone()
    conn.close()

    if not row:
        return jsonify({"error": "Credenciais inválidas."}), 401

    if not check_password_hash(row["password_hash"], password):
        return jsonify({"error": "Credenciais inválidas."}), 401

    token = make_token(row["id"], row["email"])
    return jsonify({"message": "Login OK.", "token": token})


@app.get("/me")
def me():
    payload = require_auth()
    if payload is None:
        return jsonify({"error": "Token ausente."}), 401
    if payload in ("expired", "invalid"):
        return jsonify({"error": "Token inválido/expirado."}), 401

    user_id = payload["sub"]

    conn = db_connect()
    cur = conn.cursor()
    cur.execute("SELECT id, name, email, created_at FROM users WHERE id = ?", (user_id,))
    row = cur.fetchone()
    conn.close()

    if not row:
        return jsonify({"error": "Usuário não encontrado."}), 404

    return jsonify({
        "id": row["id"],
        "name": row["name"],
        "email": row["email"],
        "created_at": row["created_at"]
    })


import os

if __name__ == "__main__":
    init_db()
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)
