from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SelectField, IntegerField, SubmitField
from wtforms.validators import DataRequired, Email, Length, NumberRange, ValidationError
from app.models import Usuario, Livro

class LoginForm(FlaskForm):

    # Formulário para Autenticação de Usuários (RF02)
    email = StringField('E-mail', validators=[DataRequired(), Email(message='Insira um e-mail válido.')])
    senha = PasswordField('Senha', validators=[DataRequired()])
    submit = SubmitField('Entrar')

class UsuarioForm(FlaskForm):

    # Formulário para Cadastro de Usuários (Exclusivo Admin - RF01)
    nome = StringField('Nome Completo', validators=[DataRequired(), Length(min=3, max=100)])
    email = StringField('E-mail', validators=[DataRequired(), Email(message='Insira um e-mail válido.')])
    senha = PasswordField('Senha Inicial', validators=[DataRequired(), Length(min=6, message='A senha deve ter no mínimo 6 caracteres.')])
    perfil = SelectField('Perfil do Usuário', choices=[('Aluno', 'Aluno'), ('Professor', 'Professor'), ('Administrador', 'Administrador')], validators=[DataRequired()])
    submit = SubmitField('Cadastrar Usuário')

    # Validação customizada para evitar e-mails duplicados
    def validate_email(self, email):
        usuario = Usuario.query.filter_by(email=email.data).first()
        if usuario:
            raise ValidationError('Este e-mail já está cadastrado no sistema.')

class LivroForm(FlaskForm):

    # Formulário para Cadastro e Edição de Livros (RF04)
    isbn = StringField('ISBN (Código Identificador)', validators=[DataRequired(), Length(min=10, max=13, message='O ISBN deve ter entre 10 e 13 caracteres.')])
    titulo = StringField('Título do Livro', validators=[DataRequired(), Length(max=150)])
    autores = StringField('Autor(es)', validators=[DataRequired(), Length(max=200)])
    categoria = StringField('Categoria / Gênero', validators=[DataRequired(), Length(max=100)])
    editora = StringField('Editora', validators=[DataRequired(), Length(max=100)])
    ano = IntegerField('Ano de Publicação', validators=[DataRequired()])
    # NumberRange(min=0) garante que a quantidade não seja negativa (RF05)
    quantidade_total = IntegerField('Quantidade de Exemplares Físicos', validators=[DataRequired(), NumberRange(min=0, message='A quantidade não pode ser negativa.')])
    submit = SubmitField('Salvar Livro')

    # Validação customizada para o RF05 (Evitar ISBN duplicado)
    def validate_isbn(self, isbn):
        livro = Livro.query.filter_by(isbn=isbn.data).first()
        if livro:
            raise ValidationError('Este ISBN já está cadastrado no acervo.')

class EmprestimoForm(FlaskForm):

    # Formulário para Registro de Saída / Empréstimo (RF06)
    # Usaremos campos dinâmicos no Controller, mas aqui definimos como SelectField para renderizar como caixas de seleção
    usuario_id = SelectField('Selecione o Usuário (Aluno/Professor)', coerce=int, validators=[DataRequired()])
    livro_id = SelectField('Selecione o Livro', coerce=int, validators=[DataRequired()])
    submit = SubmitField('Confirmar Empréstimo')

class SugestaoForm(FlaskForm):

    # Formulário para Solicitação de Novo Livro (Exclusivo Professor - RF13)
    titulo_sugerido = StringField('Título do Livro Sugerido', validators=[DataRequired(), Length(max=150)])
    autor_sugerido = StringField('Autor (Opcional)', validators=[Length(max=150)])
    submit = SubmitField('Enviar Sugestão')