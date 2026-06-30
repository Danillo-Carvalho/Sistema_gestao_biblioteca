from flask import Blueprint
from flask_login import login_required
from app.controllers import (
    controller_index, controller_login, controller_logout,
    controller_dashboard, controller_livros, controller_emprestimos,
    controller_sugestoes
)

routes = Blueprint('routes', __name__)

@routes.route('/')
def index():
    return controller_index()

@routes.route('/login', methods=['GET', 'POST'])
def login():
    return controller_login()

@routes.route('/logout')
@login_required
def logout():
    return controller_logout()

@routes.route('/dashboard')
@login_required
def dashboard():
    return controller_dashboard()

# REMOVIDO @login_required para atender ao RF10 (Acesso Visitante)
@routes.route('/livros', methods=['GET', 'POST'])
def gerenciar_livros():
    return controller_livros()

@routes.route('/emprestimos', methods=['GET', 'POST'])
@login_required
def gerenciar_emprestimos():
    return controller_emprestimos()

@routes.route('/sugestoes', methods=['GET', 'POST'])
@login_required
def sugestoes():
    return controller_sugestoes()