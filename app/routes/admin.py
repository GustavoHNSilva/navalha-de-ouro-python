from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from app import db
from app.models import Agendamento, Pagamento

bp = Blueprint("admin", __name__)


def _requer_admin():
    if not hasattr(current_user, "tipo") or current_user.tipo != "admin":
        return False
    return True


@bp.route("/")
@bp.route("/painel")
@login_required
def painel():
    if not _requer_admin():
        return "Acesso restrito ao administrador.", 403
    return render_template("admin/painel.html")


@bp.route("/agendamentos")
@login_required
def lista_agendamentos():
    if not _requer_admin():
        return "Acesso restrito.", 403
    agendamentos = (
        Agendamento.query
        .order_by(Agendamento.data_hora.desc())
        .all()
    )
    return render_template("admin/lista_agendamentos.html", agendamentos=agendamentos)


@bp.route("/pagamentos")
@login_required
def lista_pagamentos():
    if not _requer_admin():
        return "Acesso restrito.", 403
    pagamentos = Pagamento.query.order_by(Pagamento.data_pagamento.desc()).all()
    return render_template("admin/lista_pagamentos.html", pagamentos=pagamentos)


@bp.route("/registrar_pagamento", methods=["POST"])
@login_required
def registrar_pagamento():
    if not _requer_admin():
        return "Acesso restrito.", 403

    ag_id = request.form.get("agendamento_id")
    valor = request.form.get("valor")
    metodo = request.form.get("metodo", "dinheiro")

    if ag_id and valor:
        pagamento = Pagamento(
            agendamento_id=int(ag_id),
            valor=float(valor),
            metodo=metodo,
            status="pago",
        )
        db.session.add(pagamento)
        db.session.commit()
        flash("Pagamento registrado com sucesso.", "sucesso")

    return redirect(url_for("admin.lista_agendamentos"))
