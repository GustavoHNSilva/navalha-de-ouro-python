from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from app import db
from app.models import Agendamento, Barbeiro

bp = Blueprint("barbeiro", __name__)


def _get_barbeiro():
    if not hasattr(current_user, "tipo") or current_user.tipo not in ("barbeiro", "admin"):
        return None
    return Barbeiro.query.filter_by(usuario_id=current_user.id).first()


@bp.route("/")
@bp.route("/painel")
@login_required
def painel():
    barbeiro = _get_barbeiro()
    if not barbeiro:
        return "Seu usuário não está vinculado a nenhum barbeiro.", 403

    agendamentos = (
        Agendamento.query
        .filter_by(barbeiro_id=barbeiro.id)
        .order_by(Agendamento.data_hora.asc())
        .all()
    )
    return render_template("barbeiro/painel.html",
                           barbeiro=barbeiro,
                           agendamentos=agendamentos)


@bp.route("/concluir", methods=["POST"])
@login_required
def concluir_atendimento():
    barbeiro = _get_barbeiro()
    if not barbeiro:
        return "Acesso restrito.", 403

    ag_id = request.form.get("agendamento_id")
    if ag_id:
        ag = Agendamento.query.filter_by(
            id=int(ag_id),
            barbeiro_id=barbeiro.id,
            status="agendado"
        ).first()
        if ag:
            ag.status = "concluido"
            db.session.commit()
            flash("Atendimento concluído com sucesso.", "sucesso")
        else:
            flash("Agendamento não encontrado.", "erro")

    return redirect(url_for("barbeiro.painel"))
