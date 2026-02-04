from flask import Flask, render_template, request, jsonify, redirect, url_for, session, Response
import os
import database
import io
import csv
from datetime import datetime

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

    return render_template(
        "admin.html",
        feedbacks=feedbacks,
        stats=stats
    )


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


@app.route("/admin_2026/download_txt_filtered")
def download_txt_filtered():
    if not session.get("admin_logged_in"):
        return redirect(url_for("admin"))

    feedbacks = database.get_all_feedback()
    output = io.StringIO()
    output.write(f"RELATÓRIO DE SATISFAÇÃO - GERADO EM {datetime.now().strftime('%d/%m/%Y %H:%M')}\n")
    output.write("-" * 50 + "\n")

    for f in feedbacks:
        output.write(f"[{f['data']} {f['hora']}] {f['grau_satisfacao']} (ID: {f['id']})\n")

    return Response(
        output.getvalue(),
        mimetype="text/plain",
        headers={"Content-Disposition": "attachment; filename=feedback_filtrado.txt"}
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
