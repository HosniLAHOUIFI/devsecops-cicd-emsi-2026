import hashlib
import os
import sqlite3
from flask import Flask, jsonify, render_template_string, request

app = Flask(__name__)

# Baseline AVANT : cle faible en dur (volontairement non-reelle pour demo SAST)
app.config["SECRET_KEY"] = "dev-insecure-key-not-for-prod"

DB_PATH = os.environ.get("DB_PATH", "/tmp/cloudnotes.db")

HTML_PAGE = """<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="UTF-8">
  <title>CloudNotes — EMSI DevSecOps Demo</title>
  <style>
    body { font-family: system-ui, sans-serif; background: #0f172a; color: #e2e8f0; margin: 0; }
    .wrap { max-width: 780px; margin: 40px auto; padding: 24px; background: #1e293b; border-radius: 12px; }
    h1 { margin-top: 0; color: #38bdf8; }
    .meta { color: #94a3b8; font-size: 0.9rem; margin-bottom: 20px; }
    form { display: flex; gap: 8px; margin-bottom: 16px; }
    input, select, button { padding: 10px; border-radius: 8px; border: 1px solid #334155; font-size: 0.95rem; }
    input, select { background: #0f172a; color: #e2e8f0; flex: 1; }
    button { background: #0284c7; color: #fff; border: none; cursor: pointer; font-weight: 600; }
    button:hover { background: #0369a1; }
    table { width: 100%; border-collapse: collapse; margin-top: 12px; }
    th, td { text-align: left; padding: 10px; border-bottom: 1px solid #334155; }
    .badge { padding: 3px 8px; border-radius: 6px; background: #0369a1; font-size: 0.8rem; }
  </style>
</head>
<body>
  <div class="wrap">
    <h1>CloudNotes — Portail Sécurité Cloud</h1>
    <p class="meta">EMSI Rabat (2026–2027) • Hosni Lahouifi • Module Sécurité en Cloud (M. Jaadouni)</p>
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
  <script>
    async function loadNotes(url = '/api/notes') {
      const res = await fetch(url);
      const data = await res.json();
      const tbody = document.getElementById('rows');
      tbody.innerHTML = '';
      for (const n of data.notes) {
        const tr = document.createElement('tr');
        const td1 = document.createElement('td'); td1.textContent = n.id;
        const td2 = document.createElement('td'); td2.textContent = n.title;
        const td3 = document.createElement('td');
        const sp = document.createElement('span'); sp.className = 'badge'; sp.textContent = n.category;
        td3.appendChild(sp);
        tr.append(td1, td2, td3);
        tbody.appendChild(tr);
      }
    }
    document.getElementById('noteForm').addEventListener('submit', async (e) => {
      e.preventDefault();
      await fetch('/api/notes', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({
          title: document.getElementById('title').value,
          category: document.getElementById('category').value
        })
      });
      document.getElementById('title').value = '';
      loadNotes();
    });
    document.getElementById('searchForm').addEventListener('submit', (e) => {
      e.preventDefault();
      const q = document.getElementById('query').value;
      loadNotes('/api/search?q=' + encodeURIComponent(q));
    });
    loadNotes();
  </script>
</body>
</html>
"""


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


def weak_checksum(text):
    # Baseline AVANT : algorithme MD5 faible (detecte par Bandit B324)
    return hashlib.md5(text.encode("utf-8")).hexdigest()


@app.route("/")
def index():
    return render_template_string(HTML_PAGE)


@app.route("/health")
def health():
    return jsonify({"status": "ok", "service": "cloudnotes-api", "version": "1.0.0"})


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
    if not title:
        return jsonify({"error": "Le titre est obligatoire"}), 400
    with get_db() as conn:
        cur = conn.execute(
            "INSERT INTO notes (title, category) VALUES (?, ?)",
            (title, category),
        )
        conn.commit()
    return jsonify({"id": cur.lastrowid, "title": title, "category": category}), 201


@app.route("/api/search", methods=["GET"])
def search_notes():
    query = request.args.get("q", "")
    # Baseline AVANT : injection SQL volontaire via f-string (detectee par Bandit/Semgrep)
    sql = f"SELECT id, title, category FROM notes WHERE title LIKE '%{query}%'"
    with get_db() as conn:
        rows = conn.execute(sql).fetchall()
    return jsonify({"notes": [dict(r) for r in rows], "checksum": weak_checksum(query)})


init_db()

if __name__ == "__main__":
    # Baseline AVANT : debug=True et ecoute 0.0.0.0 (detectes par Bandit B201/B104)
    app.run(host="0.0.0.0", port=5000, debug=True)
