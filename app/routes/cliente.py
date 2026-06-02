from datetime import datetime, date, timedelta
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from app import db
from app.models import Cliente, Barbeiro, Servico, Agendamento

bp = Blueprint("cliente", __name__)


# ── Página inicial ─────────────────────────────────────────────────────────────

@bp.route("/")
def index():
    return render_template("index.html")


@bp.route("/sobre")
def sobre():
    return render_template("sobre.html")


@bp.route("/servicos")
def servicos():
    servicos_lista = Servico.query.filter_by(ativo=True).all()
    return render_template("servicos.html", servicos=servicos_lista)


@bp.route("/contato")
def contato():
    return render_template("contato.html")


# ── Autenticação do cliente ────────────────────────────────────────────────────

@bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip()
        senha = request.form.get("senha", "")
        cliente = Cliente.query.filter_by(email=email).first()
        if cliente and check_password_hash(cliente.senha, senha):
            login_user(cliente)
            return redirect(url_for("cliente.painel"))
        flash("E-mail ou senha inválidos.", "erro")
    return render_template("login.html")


@bp.route("/cadastro", methods=["GET", "POST"])
def cadastro():
    if request.method == "POST":
        nome = request.form.get("nome", "").strip()
        sobrenome = request.form.get("sobrenome", "").strip()
        telefone = request.form.get("telefone", "").strip()
        email = request.form.get("email", "").strip()
        nascimento = request.form.get("nascimento")
        senha = request.form.get("senha", "")
        senha_conf = request.form.get("senha_confirm", "")

        if senha != senha_conf:
            flash("As senhas não conferem.", "erro")
            return render_template("cadastro.html")

        if Cliente.query.filter_by(email=email).first():
            flash("E-mail já cadastrado.", "erro")
            return render_template("cadastro.html")

        nome_completo = f"{nome} {sobrenome}".strip()
        cliente = Cliente(
            nome=nome_completo,
            telefone=telefone,
            email=email,
            senha=generate_password_hash(senha),
            data_nascimento=nascimento,
        )
        db.session.add(cliente)
        db.session.commit()
        login_user(cliente)
        return redirect(url_for("cliente.painel"))

    return render_template("cadastro.html")


@bp.route("/logout")
def logout():
    logout_user()
    return redirect(url_for("cliente.index"))


# ── Painel do cliente ──────────────────────────────────────────────────────────

@bp.route("/painel")
@login_required
def painel():
    return render_template("painel.html")


# ── Agendamento ────────────────────────────────────────────────────────────────

def _gerar_slots(data_str, barbeiro_id):
    """Retorna lista de dicts {hora, disponivel} para um barbeiro numa data."""
    HORARIOS = [
        "09:00","09:30","10:00","10:30","11:00","11:30",
        "12:00","12:30","13:00","13:30","14:00","14:30",
        "15:00","15:30","16:00","16:30","17:00","17:30",
        "18:00","18:30","19:00","19:30",
    ]
    try:
        dia = datetime.strptime(data_str, "%Y-%m-%d").date()
    except (ValueError, TypeError):
        return []

    # Domingo = fechado
    if dia.weekday() == 6:
        return [{"hora": h, "disponivel": False, "motivo": "Fechado aos domingos"} for h in HORARIOS]

    # Sábado só até 18h
    horarios_dia = HORARIOS if dia.weekday() < 5 else [h for h in HORARIOS if h <= "18:00"]

    # Horários já agendados para esse barbeiro nessa data
    inicio_dia = datetime.combine(dia, datetime.min.time())
    fim_dia = inicio_dia + timedelta(days=1)
    ocupados = {
        ag.data_hora.strftime("%H:%M")
        for ag in Agendamento.query.filter(
            Agendamento.barbeiro_id == barbeiro_id,
            Agendamento.data_hora >= inicio_dia,
            Agendamento.data_hora < fim_dia,
            Agendamento.status == "agendado",
        ).all()
    }

    agora = datetime.now()
    slots = []
    for h in horarios_dia:
        dt = datetime.combine(dia, datetime.strptime(h, "%H:%M").time())
        if dt <= agora:
            slots.append({"hora": h, "disponivel": False, "motivo": "Horário passado"})
        elif h in ocupados:
            slots.append({"hora": h, "disponivel": False, "motivo": "Ocupado"})
        else:
            slots.append({"hora": h, "disponivel": True, "motivo": ""})
    return slots


@bp.route("/horarios_disponiveis")
@login_required
def horarios_disponiveis():
    """Endpoint AJAX que retorna slots para data+barbeiro."""
    data_str = request.args.get("data")
    barbeiro_id = request.args.get("barbeiro_id", type=int)
    if not data_str or not barbeiro_id:
        return jsonify([])
    return jsonify(_gerar_slots(data_str, barbeiro_id))


@bp.route("/agendamento", methods=["GET", "POST"])
@login_required
def agendamento():
    servicos_lista = Servico.query.filter_by(ativo=True).all()
    barbeiros_lista = Barbeiro.query.filter_by(ativo=True).all()

    if request.method == "POST":
        data_str = request.form.get("data_agendamento")
        hora_str = request.form.get("hora_agendamento")
        servico_id = request.form.get("servico")
        barbeiro_id = request.form.get("profissional")

        if not all([data_str, hora_str, servico_id, barbeiro_id]):
            flash("Preencha todos os campos.", "erro")
            return render_template("agendamento.html",
                                   servicos=servicos_lista,
                                   barbeiros=barbeiros_lista)

        # Verificar se horário ainda está disponível
        slots = _gerar_slots(data_str, int(barbeiro_id))
        slot = next((s for s in slots if s["hora"] == hora_str), None)
        if not slot or not slot["disponivel"]:
            flash("Este horário não está mais disponível. Escolha outro.", "erro")
            return render_template("agendamento.html",
                                   servicos=servicos_lista,
                                   barbeiros=barbeiros_lista)

        data_hora = datetime.strptime(f"{data_str} {hora_str}", "%Y-%m-%d %H:%M")
        ag = Agendamento(
            cliente_id=current_user.id,
            barbeiro_id=int(barbeiro_id),
            servico_id=int(servico_id),
            data_hora=data_hora,
            status="agendado",
        )
        db.session.add(ag)
        db.session.commit()
        flash(f"Agendamento confirmado para {data_str} às {hora_str}!", "sucesso")
        return redirect(url_for("cliente.meus_agendamentos"))

    # Data mínima = hoje
    hoje = date.today().isoformat()
    return render_template("agendamento.html",
                           servicos=servicos_lista,
                           barbeiros=barbeiros_lista,
                           hoje=hoje)


@bp.route("/meus_agendamentos", methods=["GET", "POST"])
@login_required
def meus_agendamentos():
    if request.method == "POST":
        acao = request.form.get("acao")
        ag_id = request.form.get("id_agendamento")

        if acao == "cancelar" and ag_id:
            ag = Agendamento.query.filter_by(
                id=int(ag_id),
                cliente_id=current_user.id,
                status="agendado"
            ).first()
            if ag:
                ag.status = "cancelado"
                db.session.commit()
                flash("Agendamento cancelado com sucesso.", "sucesso")
            else:
                flash("Não foi possível cancelar este agendamento.", "erro")
        return redirect(url_for("cliente.meus_agendamentos"))

    agendamentos = (
        Agendamento.query
        .filter_by(cliente_id=current_user.id, status="agendado")
        .order_by(Agendamento.data_hora.asc())
        .all()
    )
    return render_template("meus_agendamentos.html", agendamentos=agendamentos)
