# Navalha de Ouro 




## Tecnologias

- Python 3.10+
- Flask 3
- Flask-SQLAlchemy (ORM)
- Flask-Login (autenticação)
- SQLite (padrão) ou qualquer banco suportado pelo SQLAlchemy
- Jinja2 (templates — equivalente ao PHP embutido)

---

## Estrutura

```
navalha_de_ouro_python/
├── run.py                      # Ponto de entrada
├── requirements.txt
└── app/
    ├── __init__.py             # Factory da aplicação + seed
    ├── models.py               # Models SQLAlchemy
    ├── routes/
    │   ├── cliente.py          # Login, cadastro, agendamento, meus agendamentos
    │   ├── admin.py            # Painel e gestão do admin
    │   ├── barbeiro.py         # Painel do barbeiro
    │   └── funcionario.py      # Login/logout interno
    ├── templates/
    │   ├── base.html
    │   ├── index.html
    │   ├── login.html
    │   ├── cadastro.html
    │   ├── agendamento.html
    │   ├── meus_agendamentos.html
    │   ├── admin/
    │   ├── barbeiro/
    │   └── funcionario/
    └── static/
        ├── css/style.css
        ├── js/main.js
        └── img/logo.png
```

---

## Instalação e execução

```bash
# 1. Criar e ativar ambiente virtual
python -m venv venv
venv\Scripts\activate           # Windows

# 2. Instalar 
pip install -r requirements.txt

# 3. Rodar
python run.py
```

Acesse em: http://localhost:5000

O banco SQLite (`barbearia.db`) é criado automaticamente com dados de exemplo na primeira execução.

---

## Usuários para teste

| Tipo     | E-mail                    | Senha      |
|----------|---------------------------|------------|
| Admin    | admin@navalhaouro.com     | admin123   |
| Barbeiro | carlos@navalhaouro.com    | carlos123  |
| Cliente  | maria@email.com           | maria123   |

## Equivalência PHP → Python

| PHP                         | Python/Flask                       |
|-----------------------------|------------------------------------|
| `config/conexao.php`        | `app/models.py` + SQLAlchemy       |
| `config/auth_cliente.php`   | Flask-Login + `@login_required`    |
| `config/auth_funcionario.php` | Flask-Login + verificação de `tipo` |
| `session_start()` / `$_SESSION` | Flask `session` / `current_user` |
| `mysqli` / prepared stmts   | SQLAlchemy ORM                     |
| `password_hash/verify`      | `werkzeug.security`                |
| `header('Location: ...')`   | `redirect(url_for(...))`           |
| Templates `.php` embutidos  | Jinja2 `.html`                     |
