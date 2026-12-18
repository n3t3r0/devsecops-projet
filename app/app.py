import sqlite3
from flask import Flask, request

app = Flask(__name__)

# VULNERABILITE 1 : secret code en dur dans le source
app.config["SECRET_KEY"] = "admin123"


def init_db():
    conn = sqlite3.connect("users.db")
    conn.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, name TEXT, role TEXT)")
    conn.execute("DELETE FROM users")
    conn.executemany("INSERT INTO users (name, role) VALUES (?, ?)",
                     [("oussama", "admin"), ("netero", "user")])
    conn.commit()
    conn.close()


@app.route("/")
def home():
    return "<h1>DevSecOps Demo App</h1><p>Routes: /hello?name=... , /user?name=... , /health</p>"


@app.route("/health")
def health():
    return {"status": "ok"}


@app.route("/hello")
def hello():
    name = request.args.get("name", "guest")
    # VULNERABILITE 2 : XSS reflechi (entree utilisateur renvoyee sans nettoyage)
    return f"<h1>Hello {name}</h1>"


@app.route("/user")
def user():
    name = request.args.get("name", "")
    conn = sqlite3.connect("users.db")
    # VULNERABILITE 3 : injection SQL (requete construite par concatenation)
    query = "SELECT id, name, role FROM users WHERE name = '" + name + "'"
    rows = conn.execute(query).fetchall()
    conn.close()
    return {"results": rows}


if __name__ == "__main__":
    init_db()
    # host 0.0.0.0 : necessaire pour etre joignable depuis l'exterieur du conteneur
    app.run(host="0.0.0.0", port=5000)
