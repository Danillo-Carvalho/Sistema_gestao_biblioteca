from app import db, login_manager
from flask_login import UserMixin
from datetime import datetime

@login_manager.user_loader
def load_user(user_id):

    # Função necessária para o Flask-Login carregar o usuário da sessão.
    return Usuario.query.get(int(user_id))

class Usuario(db.Model, UserMixin):

    __tablename__ = 'usuarios'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    nome = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), nullable=False, unique=True)
    senha = db.Column(db.String(255), nullable=False) # Guardará o hash (RF03)
    perfil = db.Column(db.Enum('Administrador', 'Professor', 'Aluno'), nullable=False) # (RF01)
    data_cadastro = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relacionamentos (Facilita a busca de dados interligados no back-end)
    emprestimos = db.relationship('Emprestimo', backref='usuario', lazy=True)
    sugestoes = db.relationship('SugestaoAquisicao', backref='professor', lazy=True)

    def __repr__(self):
        return f"<Usuario {self.nome} - {self.perfil}>"

class Livro(db.Model):

    __tablename__ = 'livros'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    isbn = db.Column(db.String(13), nullable=False, unique=True) # Validação (RF05)
    titulo = db.Column(db.String(150), nullable=False)
    autores = db.Column(db.String(200), nullable=False)
    categoria = db.Column(db.String(100), nullable=False)
    editora = db.Column(db.String(100), nullable=False)
    ano = db.Column(db.Integer, nullable=False)
    quantidade_total = db.Column(db.Integer, nullable=False, default=0) # (RF05/RF09)
    
    # Relacionamento com Empréstimos
    emprestimos = db.relationship('Emprestimo', backref='livro', lazy=True)

    def __repr__(self):
        return f"<Livro {self.titulo}>"

class Emprestimo(db.Model):

    __tablename__ = 'emprestimos'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuarios.id', ondelete='CASCADE'), nullable=False)
    livro_id = db.Column(db.Integer, db.ForeignKey('livros.id', ondelete='CASCADE'), nullable=False)
    data_emprestimo = db.Column(db.Date, nullable=False, default=datetime.utcnow().date)
    data_devolucao_prevista = db.Column(db.Date, nullable=False) # Calculada por perfil (RF07)
    data_devolucao_real = db.Column(db.Date, nullable=True)
    status = db.Column(db.Enum('Ativo', 'Devolvido', 'Atrasado'), nullable=False, default='Ativo')

    def __repr__(self):
        return f"<Emprestimo Usuario_ID:{self.usuario_id} -> Livro_ID:{self.livro_id}>"

class SugestaoAquisicao(db.Model):
    
    __tablename__ = 'sugestoes_aquisicao'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    professor_id = db.Column(db.Integer, db.ForeignKey('usuarios.id', ondelete='CASCADE'), nullable=False)
    titulo_sugerido = db.Column(db.String(150), nullable=False)
    autor_sugerido = db.Column(db.String(150), nullable=True)
    data_solicitacao = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<Sugestao {self.titulo_sugerido}>"