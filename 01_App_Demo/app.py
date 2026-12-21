import hashlib
import os
import secrets
import sqlite3
import tempfile
from flask import Flask, jsonify, render_template_string, request

app = Flask(__name__)

# APRES DevSecOps : cle chargee depuis l'environnement ou generee cryptographiquement
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY") or secrets.token_hex(32)

DB_PATH = os.environ.get("DB_PATH") or os.path.join(tempfile.gettempdir(), "cloudnotes.db")

HTML_PAGE = """<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="UTF-8">
  <title>CloudNotes — EMSI DevSecOps Demo (Hardened)</title>
  <link rel="stylesheet" href="/static/style.css">
</head>
<body>
  <div class="wrap">
    <h1>CloudNotes — Portail Sécurité Cloud</h1>
    <p class="meta">EMSI Rabat (2026–2027) • Hosni Lahouifi • Module Sécurité en Cloud (M. Jaadouni)</p>
    <span class="pill">Version durcie v2.0 — DevSecOps Enforced</span>
    <form id="noteForm">
      <input id="title" placeholder="Nouvelle note de sécurité..." required>
      <select id="category">
        <option value="DevSecOps">DevSecOps</option>
        <option value="Cloud">Cloud</option>
        <option value="IaC">IaC</option>
      </select>
      <button type="submit">Ajouter</button>
    </form>
    <form id="searchForm">
      <input id="query" placeholder="Rechercher une note...">
      <button type="submit">Chercher</button>
    </form>
    <table>
      <thead><tr><th>ID</th><th>Titre</th><th>Catégorie</th></tr></thead>
      <tbody id="rows"></tbody>
    </table>
  </div>
  <script src="/static/app.js"></script>
</body>
</html>
"""


@app.after_request
def apply_security_headers(response):
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; frame-ancestors 'none'; object-src 'none'; base-uri 'self'"
    )
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["Permissions-Policy"] = "geolocation=(), microphone=(), camera=()"
    response.headers["Cache-Control"] = "no-store"
    return response


def get_db():
    parent = os.path.dirname(DB_PATH)
    if parent:
        os.makedirs(parent, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_db() as conn:
        conn.execute(
            "CREATE TABLE IF NOT EXISTS notes ("
            "id INTEGER PRIMARY KEY AUTOINCREMENT, "
            "title TEXT NOT NULL, "
            "category TEXT NOT NULL)"
        )
        count = conn.execute("SELECT COUNT(*) FROM notes").fetchone()[0]
        if count == 0:
            conn.executemany(
                "INSERT INTO notes (title, category) VALUES (?, ?)",
                [
                    ("Audit IAM & moindre privilege", "Cloud"),
                    ("Scan conteneurs avec Trivy", "DevSecOps"),
                ],
            )
            conn.commit()


def compute_checksum(text):
    # APRES DevSecOps : algorithme fort SHA-256 (remplace MD5)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


@app.route("/")
def index():
    return render_template_string(HTML_PAGE)


@app.route("/health")
def health():
    return jsonify({"status": "ok", "service": "cloudnotes-api", "version": "2.0.0-hardened"})


@app.route("/api/notes", methods=["GET"])
def list_notes():
    with get_db() as conn:
        rows = conn.execute("SELECT id, title, category FROM notes ORDER BY id DESC").fetchall()
    return jsonify({"notes": [dict(r) for r in rows]})


@app.route("/api/notes", methods=["POST"])
def create_note():
    payload = request.get_json(silent=True) or {}
    title = (payload.get("title") or "").strip()
    category = (payload.get("category") or "DevSecOps").strip()
    if not title or len(title) > 200:
        return jsonify({"error": "Le titre est obligatoire (max 200 caracteres)"}), 400
    allowed = {"DevSecOps", "Cloud", "IaC"}
    if category not in allowed:
        category = "DevSecOps"
    with get_db() as conn:
        cur = conn.execute(
            "INSERT INTO notes (title, category) VALUES (?, ?)",
            (title, category),
        )
        conn.commit()
    return jsonify({"id": cur.lastrowid, "title": title, "category": category}), 201


@app.route("/api/search", methods=["GET"])
def search_notes():
    query = request.args.get("q", "").strip()
    # APRES DevSecOps : requete SQL parametree (immunisee contre SQLi)
    pattern = f"%{query}%"
    with get_db() as conn:
        rows = conn.execute(
            "SELECT id, title, category FROM notes WHERE title LIKE ? ORDER BY id DESC",
            (pattern,),
        ).fetchall()
    return jsonify({"notes": [dict(r) for r in rows], "checksum": compute_checksum(query)})


init_db()

if __name__ == "__main__":
    app.run(
        host=os.environ.get("APP_HOST", "127.0.0.1"),
        port=int(os.environ.get("APP_PORT", "5000")),
        debug=False,
    )
