import json
import os
import time

from flask import Flask, jsonify, render_template, request
import psycopg2
import psycopg2.extras

app = Flask(__name__)

CONFIG_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.json")

def load_config():
    with open(CONFIG_PATH) as f:
        return json.load(f)

def get_conn():
    cfg = load_config()
    return psycopg2.connect(
        host=cfg["host"],
        port=cfg["port"],
        dbname=cfg["database"],
        user=cfg["user"],
        password=cfg["password"],
    )

def colnames(cursor):
    return [desc[0] for desc in cursor.description]

# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/stats")
def api_stats():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM users_noindex")
    ni_count = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM users_indexed")
    i_count = cur.fetchone()[0]
    cur.execute(
        "SELECT pg_size_pretty(pg_total_relation_size('idx_users_indexed_email'))"
    )
    idx_size = cur.fetchone()[0]
    cur.close()
    conn.close()
    return jsonify(ni_count=ni_count, i_count=i_count, idx_size=idx_size)


@app.route("/api/search", methods=["POST"])
def api_search():
    email = request.json.get("email", "").strip()
    if not email:
        return jsonify(error="Email is required"), 400

    conn = get_conn()
    cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)

    # --- Non-indexed search ---
    start = time.perf_counter()
    cur.execute("SELECT * FROM users_noindex WHERE email = %s", (email,))
    ni_rows = cur.fetchall()
    ni_time = time.perf_counter() - start

    # --- Indexed search ---
    start = time.perf_counter()
    cur.execute("SELECT * FROM users_indexed WHERE email = %s", (email,))
    i_rows = cur.fetchall()
    i_time = time.perf_counter() - start

    # --- EXPLAIN ANALYZE plans ---
    cur.execute(
        "EXPLAIN ANALYZE SELECT * FROM users_noindex WHERE email = %s", (email,)
    )
    ni_plan = [r["QUERY PLAN"] for r in cur.fetchall()]

    cur.execute(
        "EXPLAIN ANALYZE SELECT * FROM users_indexed WHERE email = %s", (email,)
    )
    i_plan = [r["QUERY PLAN"] for r in cur.fetchall()]

    cur.close()
    conn.close()

    return jsonify(
        ni_time=round(ni_time * 1000, 2),
        ni_rows=ni_rows,
        i_time=round(i_time * 1000, 2),
        i_rows=i_rows,
        ni_plan=ni_plan,
        i_plan=i_plan,
    )


@app.route("/api/update", methods=["POST"])
def api_update():
    old_email = request.json.get("old_email", "").strip()
    new_email = request.json.get("new_email", "").strip()
    if not old_email or not new_email:
        return jsonify(error="Both old_email and new_email are required"), 400

    conn = get_conn()
    cur = conn.cursor()

    start = time.perf_counter()
    cur.execute("UPDATE users_noindex SET email = %s WHERE email = %s", (new_email, old_email))
    ni_affected = cur.rowcount
    ni_time = time.perf_counter() - start

    start = time.perf_counter()
    cur.execute("UPDATE users_indexed SET email = %s WHERE email = %s", (new_email, old_email))
    i_affected = cur.rowcount
    i_time = time.perf_counter() - start

    conn.commit()
    cur.close()
    conn.close()

    return jsonify(
        ni_time=round(ni_time * 1000, 2),
        ni_affected=ni_affected,
        i_time=round(i_time * 1000, 2),
        i_affected=i_affected,
    )


@app.route("/api/delete", methods=["POST"])
def api_delete():
    email = request.json.get("email", "").strip()
    if not email:
        return jsonify(error="Email is required"), 400

    conn = get_conn()
    cur = conn.cursor()

    start = time.perf_counter()
    cur.execute("DELETE FROM users_noindex WHERE email = %s", (email,))
    ni_affected = cur.rowcount
    ni_time = time.perf_counter() - start

    start = time.perf_counter()
    cur.execute("DELETE FROM users_indexed WHERE email = %s", (email,))
    i_affected = cur.rowcount
    i_time = time.perf_counter() - start

    conn.commit()
    cur.close()
    conn.close()

    return jsonify(
        ni_time=round(ni_time * 1000, 2),
        ni_affected=ni_affected,
        i_time=round(i_time * 1000, 2),
        i_affected=i_affected,
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
