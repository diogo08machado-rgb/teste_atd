import sqlite3
import os
from datetime import datetime

DB_NAME = "feedback.db"

def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS feedback (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            grau_satisfacao TEXT NOT NULL,
            data TEXT NOT NULL,
            hora TEXT NOT NULL,
            dia_semana TEXT NOT NULL
        )
    ''')
    conn.commit()
    conn.close()

def save_feedback(satisfacao):
    now = datetime.now()
    data = now.strftime("%Y-%m-%d")
    hora = now.strftime("%H:%M:%S")
    dia_semana = now.strftime("%A")
    
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO feedback (grau_satisfacao, data, hora, dia_semana)
        VALUES (?, ?, ?, ?)
    ''', (satisfacao, data, hora, dia_semana))
    conn.commit()
    conn.close()

def get_all_feedback():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM feedback ORDER BY id DESC')
    rows = cursor.fetchall()
    conn.close()
    return rows

def get_stats():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Total por satisfação
    cursor.execute('SELECT grau_satisfacao, COUNT(*) as count FROM feedback GROUP BY grau_satisfacao')
    satisfaction_counts = {row['grau_satisfacao']: row['count'] for row in cursor.fetchall()}
    
    # Evolução diária (Hoje vs Ontem)
    today = datetime.now().strftime("%Y-%m-%d")
    cursor.execute('SELECT COUNT(*) as count FROM feedback WHERE data = ?', (today,))
    count_today = cursor.fetchone()['count']
    
    import datetime as dt
    yesterday = (datetime.now() - dt.timedelta(days=1)).strftime("%Y-%m-%d")
    cursor.execute('SELECT COUNT(*) as count FROM feedback WHERE data = ?', (yesterday,))
    count_yesterday = cursor.fetchone()['count']
    
    conn.close()
    return {
        'satisfaction_counts': satisfaction_counts,
        'count_today': count_today,
        'count_yesterday': count_yesterday
    }
