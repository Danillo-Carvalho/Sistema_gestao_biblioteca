from main import app
from app import db, bcrypt
from app.models import Usuario, Livro, Emprestimo
from datetime import datetime, timedelta

with app.app_context():
    print("⏳ Limpando dados anteriores para evitar duplicidade...")
    # Limpa as tabelas na ordem correta devido às chaves estrangeiras
    db.session.query(Emprestimo).delete()
    db.session.query(Usuario).delete()
    db.session.query(Livro).delete()
    db.session.commit()

    print("🔑 Gerando senhas criptografadas (RF03)...")
    senha_padrao = bcrypt.generate_password_hash("senha123").decode('utf-8')

    print("👤 Cadastrando usuários de teste (RF01)...")
    # 1. Administrador
    admin = Usuario(
        nome="João Bibliotecário",
        email="admin@bibliotech.com",
        senha=senha_padrao,
        perfil="Administrador"
    )
    # 2. Aluno
    aluno = Usuario(
        nome="Danillo Aluno",
        email="aluno@bibliotech.com",
        senha=senha_padrao,
        perfil="Aluno"
    )
    # 3. Professor
    professor = Usuario(
        nome="Carlos Professor",
        email="professor@bibliotech.com",
        senha=senha_padrao,
        perfil="Professor"
    )

    db.session.add_all([admin, aluno, professor])
    db.session.commit()

    print("📚 Cadastrando livros iniciais de teste (RF04)...")
    livro1 = Livro(
        isbn="9788575224052",
        titulo="Engenharia de Software Moderna",
        autores="Marco Tulio Valente",
        categoria="Tecnologia",
        editora="Novatec",
        ano=2020,
        quantidade_total=5
    )
    livro2 = Livro(
        isbn="9788535239348",
        titulo="Cálculo - Volume 1",
        autores="James Stewart",
        categoria="Matemática",
        editora="Cengage",
        ano=2013,
        quantidade_total=3
    )
    
    db.session.add_all([livro1, livro2])
    db.session.commit()

    print("🔄 Simulando um empréstimo em atraso para testar relatórios...")
    # Força uma data de empréstimo antiga para gerar um atraso proposital (RF12 / RF14)
    data_antiga_emprestimo = datetime.utcnow() - timedelta(days=10)
    data_antiga_devolucao = data_antiga_emprestimo + timedelta(days=7) # Prazo de Aluno

    emprestimo_atrasado = Emprestimo(
        usuario_id=aluno.id,
        livro_id=livro2.id,
        data_emprestimo=data_antiga_emprestimo,
        data_devolucao_prevista=data_antiga_devolucao,
        status="Ativo"
    )
    # Abate do estoque do livro simulado
    livro2.quantidade_total -= 1

    db.session.add(emprestimo_atrasado)
    db.session.commit()

    print("\n🎉 Ambiente de testes populado com sucesso!")
    print("====================================================")
    print("Use a senha padrão 'senha123' para todas as contas:")
    print(" -> Acesso Admin:     admin@bibliotech.com")
    print(" -> Acesso Aluno:     aluno@bibliotech.com")
    print(" -> Acesso Professor: professor@bibliotech.com")
    print("====================================================")