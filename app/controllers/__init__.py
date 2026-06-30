from flask import render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, current_user
from app import db, bcrypt
from app.models import Usuario, Livro, Emprestimo, SugestaoAquisicao
from datetime import datetime, timedelta

def controller_index():
    if current_user.is_authenticated:
        return redirect(url_for('routes.dashboard'))
    return redirect(url_for('routes.login'))

def controller_login():
    if current_user.is_authenticated:
        return redirect(url_for('routes.dashboard'))
    from app.forms import LoginForm # Import local para evitar import cíclico
    form = LoginForm()
    if form.validate_on_submit():
        usuario = Usuario.query.filter_by(email=form.email.data).first()
        if usuario and bcrypt.check_password_hash(usuario.senha, form.senha.data):
            login_user(usuario)
            flash(f'Bem-vindo, {usuario.nome}!', 'success')
            return redirect(url_for('routes.dashboard'))
        else:
            flash('E-mail ou senha incorretos.', 'danger')
    return render_template('login.html', form=form)

def controller_logout():
    logout_user()
    flash('Você saiu do sistema.', 'info')
    return redirect(url_for('routes.index'))

# --- RF12 e RF14: DASHBOARD COM DADOS REAIS ---
def controller_dashboard():
    hoje = datetime.utcnow().date()
    dados_painel = {}

    if current_user.perfil == 'Aluno':
        # RF12: Histórico pessoal real do Aluno
        dados_painel['emprestimos'] = Emprestimo.query.filter_by(usuario_id=current_user.id).all()
        dados_painel['hoje'] = hoje
    
    elif current_user.perfil == 'Professor':
        # RF13: Histórico pessoal do Professor
        dados_painel['emprestimos'] = Emprestimo.query.filter_by(usuario_id=current_user.id).all()
        dados_painel['hoje'] = hoje

    elif current_user.perfil == 'Administrador':
        # RF14: Relatório Estatístico Consolidado
        # 1. Total de empréstimos ativos (na rua)
        dados_painel['ativos_total'] = Emprestimo.query.filter_by(status='Ativo').count()
        
        # 2. Usuários com livros em atraso
        todos_ativos = Emprestimo.query.filter_by(status='Ativo').all()
        dados_painel['atrasados'] = [e for e in todos_ativos if e.data_devolucao_prevista < hoje]
        
        # 3. Quantidade de livros por categoria
        categorias_raw = db.session.query(Livro.categoria, db.func.count(Livro.id)).group_by(Livro.categoria).all()
        dados_painel['categorias'] = categorias_raw

    return render_template('dashboard.html', usuario=current_user, dados=dados_painel)

# --- RF10: ACERVO PÚBLICO COM BUSCA ---
def controller_livros():
    from app.forms import LivroForm
    form = LivroForm()
    
    # Processa cadastro apenas se for Admin/Professor logado
    if current_user.is_authenticated and current_user.perfil != 'Aluno' and form.validate_on_submit():
        novo_livro = Livro(
            isbn=form.isbn.data,
            titulo=form.titulo.data,
            autores=form.autores.data,
            categoria=form.categoria.data,
            editora=form.editora.data,
            ano=form.ano.data,
            quantidade_total=form.quantidade_total.data
        )
        db.session.add(novo_livro)
        db.session.commit()
        flash('Livro cadastrado com sucesso!', 'success')
        return redirect(url_for('routes.gerenciar_livros'))
        
    # RF10: Filtros de Busca por Título ou Categoria
    busca = request.args.get('busca', '')
    categoria = request.args.get('categoria', '')
    
    query = Livro.query
    if busca:
        query = query.filter(Livro.titulo.contains(busca))
    if categoria:
        query = query.filter(Livro.categoria.contains(categoria))
        
    lista_livros = query.all()
    return render_template('livros.html', form=form, livros=lista_livros, busca=busca, categoria_sel=categoria)

# Mantemos as outras funções (controller_emprestimos e controller_sugestoes) iguais às anteriores...
def controller_emprestimos():
    from app.forms import EmprestimoForm
    if current_user.perfil == 'Aluno':
        flash('Acesso negado.', 'danger')
        return redirect(url_for('routes.dashboard'))
    form = EmprestimoForm()
    form.usuario_id.choices = [(u.id, f"{u.nome} ({u.perfil})") for u in Usuario.query.all()]
    form.livro_id.choices = [(l.id, l.titulo) for l in Livro.query.filter(Livro.quantidade_total > 0).all()]
    if form.validate_on_submit():
        usuario_selecionado = Usuario.query.get(form.usuario_id.data)
        livro_selecionado = Livro.query.get(form.livro_id.data)
        
        # RF08: Validação de limites máximos simultâneos
        limite = 5 if usuario_selecionado.perfil == 'Professor' else 3
        ativos = Emprestimo.query.filter_by(usuario_id=usuario_selecionado.id, status='Ativo').count()
        if ativos >= limite:
            flash(f'Bloqueado! Este {usuario_selecionado.perfil} já atingiu o limite de {limite} livros pendentes.', 'danger')
            return redirect(url_for('routes.controller_emprestimos'))

        dias_prazo = 15 if usuario_selecionado.perfil == 'Professor' else 7
        data_prevista = datetime.utcnow().date() + timedelta(days=dias_prazo)
        novo_emprestimo = Emprestimo(usuario_id=usuario_selecionado.id, livro_id=livro_selecionado.id, data_devolucao_prevista=data_prevista)
        livro_selecionado.quantidade_total -= 1
        db.session.add(novo_emprestimo)
        db.session.commit()
        flash('Empréstimo registrado com sucesso!', 'success')
        return redirect(url_for('routes.gerenciar_emprestimos'))
    return render_template('emprestimos.html', form=form, emprestimos=Emprestimo.query.all())

def controller_sugestoes():
    from app.forms import SugestaoForm
    form = SugestaoForm()
    if form.validate_on_submit():
        if current_user.perfil != 'Professor':
            flash('Apenas professores podem enviar sugestões.', 'danger')
            return redirect(url_for('routes.sugestoes'))
        nova_sugestao = SugestaoAquisicao(professor_id=current_user.id, titulo_sugerido=form.titulo_sugerido.data, autor_sugerido=form.autor_sugerido.data)
        db.session.add(nova_sugestao)
        db.session.commit()
        flash('Sugestão enviada com sucesso!', 'success')
        return redirect(url_for('routes.sugestoes'))
    lista = SugestaoAquisicao.query.all() if current_user.perfil == 'Administrador' else SugestaoAquisicao.query.filter_by(professor_id=current_user.id).all()
    return render_template('sugestoes.html', form=form, sugestoes=lista)