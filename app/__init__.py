import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager

db = SQLAlchemy()
login_manager = LoginManager()


def create_app():
    app = Flask(__name__)

    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "navalha-de-ouro-secret")
    app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get(
        "DATABASE_URL", "sqlite:///barbearia.db"
    )
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = "cliente.login"
    login_manager.login_message = "Por favor, faça login para acessar esta página."

    from app.routes.cliente import bp as cliente_bp
    from app.routes.admin import bp as admin_bp
    from app.routes.barbeiro import bp as barbeiro_bp
    from app.routes.funcionario import bp as funcionario_bp

    app.register_blueprint(cliente_bp)
    app.register_blueprint(admin_bp, url_prefix="/admin")
    app.register_blueprint(barbeiro_bp, url_prefix="/barbeiro")
    app.register_blueprint(funcionario_bp, url_prefix="/funcionario")

    with app.app_context():
        db.create_all()
        _seed_data()

    return app


def _seed_data():
    from app.models import Usuario, Cliente, Servico, Barbeiro
    from werkzeug.security import generate_password_hash

    if Usuario.query.first():
        return

    # Usuários funcionários
    admin = Usuario(nome="Admin Geral", email="admin@navalhaouro.com",
                    senha=generate_password_hash("admin123"), tipo="admin")
    carlos = Usuario(nome="Carlos Barbeiro", email="carlos@navalhaouro.com",
                     senha=generate_password_hash("carlos123"), tipo="barbeiro")
    pedro = Usuario(nome="Pedro Barbeiro", email="pedro@navalhaouro.com",
                    senha=generate_password_hash("pedro123"), tipo="barbeiro")
    db.session.add_all([admin, carlos, pedro])
    db.session.flush()

    # Clientes
    joao = Cliente(nome="João Silva", telefone="11999990001",
                   email="joao@email.com",
                   senha=generate_password_hash("joao123"),
                   data_nascimento="1990-01-01")
    maria = Cliente(nome="Maria Souza", telefone="11999990002",
                    email="maria@email.com",
                    senha=generate_password_hash("maria123"),
                    data_nascimento="1995-06-15")
    db.session.add_all([joao, maria])

    # Barbeiros (profissionais)
    b1 = Barbeiro(nome="Carlos Oliveira", usuario_id=carlos.id, ativo=True)
    b2 = Barbeiro(nome="Pedro Santos", usuario_id=pedro.id, ativo=True)
    db.session.add_all([b1, b2])

    # Serviços
    servicos = [
        Servico(nome="Corte de Cabelo", preco=35.00, duracao_min=30, ativo=True),
        Servico(nome="Barba", preco=25.00, duracao_min=20, ativo=True),
        Servico(nome="Corte + Barba", preco=55.00, duracao_min=45, ativo=True),
        Servico(nome="Coloração", preco=80.00, duracao_min=90, ativo=True),
        Servico(nome="Navalhado", preco=40.00, duracao_min=35, ativo=True),
        Servico(nome="Sobrancelha", preco=15.00, duracao_min=15, ativo=True),
    ]
    db.session.add_all(servicos)
    db.session.commit()
