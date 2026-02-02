import sqlite3
from datetime import datetime

DB_NAME = "feedback.db"

def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS feedback (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            grau_satisfacao TEXT NOT NULL,
            data TEXT NOT NULL,
            hora TEXT NOT NULL,
            dia_semana TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()

def save_feedback(satisfacao):
    conn = get_db_connection()
    cursor = conn.cursor()

    now = datetime.now()
    data = now.strftime("%Y-%m-%d")
    hora = now.strftime("%H:%M")
    dia_semana = now.strftime("%A")

    cursor.execute("""
        INSERT INTO feedback (grau_satisfacao, data, hora, dia_semana)
        VALUES (?, ?, ?, ?)
    """, (satisfacao, data, hora, dia_semana))

    conn.commit()
    conn.close()

def get_all_feedback():
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT * FROM feedback
        ORDER BY id DESC
    """)

    rows = cursor.fetchall()
    conn.close()

    return [dict(row) for row in rows]

def get_stats():
    conn = get_db_connection()
    cursor = conn.cursor()

    today = datetime.now().strftime("%Y-%m-%d")
    yesterday = (datetime.now().replace(hour=0) - timedelta(days=1)).strftime("%Y-%m-%d")

    cursor.execute("SELECT COUNT(*) FROM feedback WHERE data = ?", (today,))
    count_today = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM feedback WHERE data = ?", (yesterday,))
    count_yesterday = cursor.fetchone()[0]

    cursor.execute("""
        SELECT grau_satisfacao, COUNT(*) as total
        FROM feedback
        GROUP BY grau_satisfacao
    """)

    satisfaction_counts = {row["grau_satisfacao"]: row["total"] for row in cursor.fetchall()}

    conn.close()

    return {
        "count_today": count_today,
        "count_yesterday": count_yesterday,
        "satisfaction_counts": satisfaction_counts
    }

# 🔥 USADO NO GRÁFICO DE COMPARAÇÃO
def get_stats_for_day(date):
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT grau_satisfacao, COUNT(*) as total
        FROM feedback
        WHERE data = ?
        GROUP BY grau_satisfacao
    """, (date,))

    rows = cursor.fetchall()
    conn.close()

    result = {
        "Muito Satisfeito": 0,
        "Satisfeito": 0,
        "Insatisfeito": 0
    }

    for row in rows:
        result[row["grau_satisfacao"]] = row["total"]

    def get_feedback_by_date(date):
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute(
            "SELECT grau_satisfacao FROM feedback WHERE data = ?",
            (date,)
        )
        rows = cur.fetchall()
        conn.close()
        return [{"grau_satisfacao": r["grau_satisfacao"]} for r in rows]


    return result
