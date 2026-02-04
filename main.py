from flask import Flask, render_template, request, jsonify, redirect, url_for, session, Response
import os
import database
import io
import csv
from datetime import datetime, timedelta

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "supersecretkey")
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "admin123")

# Inicializar base de dados
database.init_db()


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/submit_feedback", methods=["POST"])
def submit_feedback():
    data = request.json
    satisfacao = data.get("satisfacao")

    if satisfacao in ["Muito Satisfeito", "Satisfeito", "Insatisfeito"]:
        database.save_feedback(satisfacao)
        return jsonify({"status": "success", "message": "Obrigado!"})

    return jsonify({"status": "error"}), 400


@app.route("/admin_2026", methods=["GET", "POST"])
def admin():
    if request.method == "POST":
        if request.form.get("password") == ADMIN_PASSWORD:
            session["admin_logged_in"] = True
            return redirect(url_for("admin_dashboard"))
        else:
            return render_template("admin_login.html", error="Senha incorreta")

    if session.get("admin_logged_in"):
        return redirect(url_for("admin_dashboard"))

    return render_template("admin_login.html")


@app.route("/admin_2026/dashboard")
def admin_dashboard():
    if not session.get("admin_logged_in"):
        return redirect(url_for("admin"))

    feedbacks = database.get_all_feedback()
    stats = database.get_stats()
    
    # Datas padrão: hoje e ontem
    today_date = datetime.now().strftime("%Y-%m-%d")
    yesterday_date = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")
    
    stats_today = database.get_stats_for_day(today_date)
    stats_yesterday = database.get_stats_for_day(yesterday_date)

    return render_template(
        "admin.html",
        feedbacks=feedbacks,
        stats=stats,
        stats_today_comp=stats_today,
        stats_yesterday_comp=stats_yesterday,
        today_date=today_date,
        yesterday_date=yesterday_date
    )

@app.route("/api/stats_by_date")
def api_stats_by_date():
    if not session.get("admin_logged_in"):
        return jsonify({"error": "Unauthorized"}), 401
    date = request.args.get("date")
    if not date:
        return jsonify({"error": "Date required"}), 400
    stats = database.get_stats_for_day(date)
    return jsonify(stats)


@app.route("/admin_2026/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))


@app.route("/admin_2026/download_csv")
def download_csv():
    if not session.get("admin_logged_in"):
        return redirect(url_for("admin"))

    feedbacks = database.get_all_feedback()
    output = io.StringIO()
    writer = csv.writer(output)

    writer.writerow(["ID", "Satisfação", "Data", "Hora", "Dia da Semana"])
    for f in feedbacks:
        writer.writerow([
            f["id"],
            f["grau_satisfacao"],
            f["data"],
            f["hora"],
            f["dia_semana"]
        ])

    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=feedback.csv"}
    )


@app.route("/admin_2026/download_txt")
def download_txt():
    if not session.get("admin_logged_in"):
        return redirect(url_for("admin"))

    feedbacks = database.get_all_feedback()
    output = io.StringIO()

    for f in feedbacks:
        output.write(
            f"ID {f['id']} | {f['grau_satisfacao']} | "
            f"{f['data']} {f['hora']} ({f['dia_semana']})\n"
        )

    return Response(
        output.getvalue(),
        mimetype="text/plain",
        headers={"Content-Disposition": "attachment; filename=feedback.txt"}
    )


@app.route("/admin_2026/download_txt_ordered")
def download_txt_ordered():
    if not session.get("admin_logged_in"):
        return redirect(url_for("admin"))

    # Ordenado do mais antigo para o mais recente (ID ASC)
    conn = database.get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM feedback ORDER BY id ASC")
    feedbacks = [dict(row) for row in cursor.fetchall()]
    conn.close()

    output = io.StringIO()
    output.write(f"RELATÓRIO DE SATISFAÇÃO (ORDEM CRONOLÓGICA) - GERADO EM {datetime.now().strftime('%d/%m/%Y %H:%M')}\n")
    output.write("-" * 60 + "\n")

    for f in feedbacks:
        output.write(f"[{f['data']} {f['hora']}] {f['grau_satisfacao']} (ID: {f['id']})\n")

    return Response(
        output.getvalue(),
        mimetype="text/plain",
        headers={"Content-Disposition": "attachment; filename=feedback_cronologico.txt"}
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
