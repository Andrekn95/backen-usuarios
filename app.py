from flask import Flask, jsonify, request, make_response
from flask_cors import CORS
import sqlite3

app = Flask(__name__)
CORS(app)

DB_PATH = "usuarios.db"

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            correo TEXT NOT NULL UNIQUE,
            telefono TEXT NOT NULL,
            pais TEXT NOT NULL,
            fecha_nacimiento TEXT NOT NULL,
            contrasena TEXT NOT NULL,
            terminos INTEGER NOT NULL DEFAULT 0,
            creado_en TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()

@app.after_request
def after_request(response):
    response.headers.add('Access-Control-Allow-Origin', '*')
    response.headers.add('Access-Control-Allow-Headers', 'Content-Type, ngrok-skip-browser-warning')
    response.headers.add('Access-Control-Allow-Methods', 'GET, POST, PUT, DELETE, OPTIONS')
    return response

@app.route('/usuarios', methods=['OPTIONS'])
@app.route('/usuarios/<int:id>', methods=['OPTIONS'])
def options(id=None):
    return make_response('', 204)

@app.route("/usuarios", methods=["GET"])
def get_usuarios():
    conn = get_db()
    usuarios = conn.execute("SELECT * FROM usuarios").fetchall()
    conn.close()
    return jsonify([dict(u) for u in usuarios])

@app.route("/usuarios", methods=["POST"])
def create_usuario():
    data = request.json
    conn = get_db()
    try:
        conn.execute("""
            INSERT INTO usuarios (nombre, correo, telefono, pais, fecha_nacimiento, contrasena, terminos)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            data["nombre"],
            data["correo"],
            data["telefono"],
            data["pais"],
            data["fechaNacimiento"],
            data["contrasena"],
            1 if data.get("terminos") else 0,
        ))
        conn.commit()
        return jsonify({"message": "Usuario creado"}), 201
    except sqlite3.IntegrityError:
        return jsonify({"error": "El correo ya existe"}), 400
    finally:
        conn.close()

@app.route("/usuarios/<int:id>", methods=["PUT"])
def update_usuario(id):
    data = request.json
    conn = get_db()
    conn.execute("""
        UPDATE usuarios
        SET nombre=?, correo=?, telefono=?, pais=?, fecha_nacimiento=?, contrasena=?
        WHERE id=?
    """, (
        data["nombre"],
        data["correo"],
        data["telefono"],
        data["pais"],
        data["fechaNacimiento"],
        data["contrasena"],
        id,
    ))
    conn.commit()
    conn.close()
    return jsonify({"message": "Usuario actualizado"})

@app.route("/usuarios/<int:id>", methods=["DELETE"])
def delete_usuario(id):
    conn = get_db()
    conn.execute("DELETE FROM usuarios WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return jsonify({"message": "Usuario eliminado"})

if __name__ == "__main__":
    init_db()
    app.run(debug=True, port=5000)