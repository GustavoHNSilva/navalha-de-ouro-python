from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user
from werkzeug.security import check_password_hash
from app.models import Usuario

bp = Blueprint("funcionario", __name__)


@bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip()
        senha = request.form.get("senha", "")
        usuario = Usuario.query.filter_by(email=email).first()
        if usuario and check_password_hash(usuario.senha, senha):
            login_user(usuario)
            if usuario.tipo == "admin":
                return redirect(url_for("admin.painel"))
            return redirect(url_for("barbeiro.painel"))
        flash("E-mail ou senha inválidos.", "erro")
    return render_template("funcionario/login.html")


@bp.route("/logout")
def logout():
    logout_user()
    return redirect(url_for("funcionario.login"))
