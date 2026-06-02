from datetime import datetime
from flask_login import UserMixin
from app import db, login_manager


class Usuario(UserMixin, db.Model):
    """Funcionários e admins que acessam os painéis internos."""
    __tablename__ = "usuarios"

    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    senha = db.Column(db.String(256), nullable=False)
    tipo = db.Column(db.String(20), nullable=False, default="barbeiro")
    # tipo: 'admin' | 'barbeiro' | 'recepcionista'

    barbeiro = db.relationship("Barbeiro", back_populates="usuario", uselist=False)


class Cliente(UserMixin, db.Model):
    """Clientes que agendam serviços."""
    __tablename__ = "clientes"

    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(120), nullable=False)
    telefone = db.Column(db.String(20))
    email = db.Column(db.String(120), unique=True, nullable=False)
    senha = db.Column(db.String(256), nullable=False)
    data_nascimento = db.Column(db.String(10))
    criado_em = db.Column(db.DateTime, default=datetime.utcnow)

    agendamentos = db.relationship("Agendamento", back_populates="cliente")


class Barbeiro(db.Model):
    """Profissionais que realizam atendimentos."""
    __tablename__ = "barbeiros"

    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(120), nullable=False)
    usuario_id = db.Column(db.Integer, db.ForeignKey("usuarios.id"), nullable=True)
    ativo = db.Column(db.Boolean, default=True)

    usuario = db.relationship("Usuario", back_populates="barbeiro")
    agendamentos = db.relationship("Agendamento", back_populates="barbeiro")


class Servico(db.Model):
    __tablename__ = "servicos"

    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False)
    preco = db.Column(db.Float, nullable=False)
    duracao_min = db.Column(db.Integer, nullable=False, default=30)
    ativo = db.Column(db.Boolean, default=True)

    agendamentos = db.relationship("Agendamento", back_populates="servico")


class Agendamento(db.Model):
    __tablename__ = "agendamentos"

    id = db.Column(db.Integer, primary_key=True)
    cliente_id = db.Column(db.Integer, db.ForeignKey("clientes.id"), nullable=False)
    barbeiro_id = db.Column(db.Integer, db.ForeignKey("barbeiros.id"), nullable=False)
    servico_id = db.Column(db.Integer, db.ForeignKey("servicos.id"), nullable=False)
    data_hora = db.Column(db.DateTime, nullable=False)
    status = db.Column(db.String(20), nullable=False, default="agendado")
    # status: 'agendado' | 'concluido' | 'cancelado'
    observacoes = db.Column(db.Text)
    criado_em = db.Column(db.DateTime, default=datetime.utcnow)

    cliente = db.relationship("Cliente", back_populates="agendamentos")
    barbeiro = db.relationship("Barbeiro", back_populates="agendamentos")
    servico = db.relationship("Servico", back_populates="agendamentos")
    pagamento = db.relationship("Pagamento", back_populates="agendamento", uselist=False)


class Pagamento(db.Model):
    __tablename__ = "pagamentos"

    id = db.Column(db.Integer, primary_key=True)
    agendamento_id = db.Column(db.Integer, db.ForeignKey("agendamentos.id"), nullable=False)
    valor = db.Column(db.Float, nullable=False)
    metodo = db.Column(db.String(20))  # dinheiro | cartao | pix
    status = db.Column(db.String(20), default="pago")
    data_pagamento = db.Column(db.DateTime, default=datetime.utcnow)

    agendamento = db.relationship("Agendamento", back_populates="pagamento")


# ── login_manager loaders ─────────────────────────────────────────────────────
# Dois tipos de entidade podem estar logados; usamos um prefixo no user_id.

@login_manager.user_loader
def load_user(user_id: str):
    if user_id.startswith("c_"):
        return Cliente.query.get(int(user_id[2:]))
    if user_id.startswith("u_"):
        return Usuario.query.get(int(user_id[2:]))
    return None


def cliente_get_id(self):
    return f"c_{self.id}"


def usuario_get_id(self):
    return f"u_{self.id}"


Cliente.get_id = cliente_get_id
Usuario.get_id = usuario_get_id
