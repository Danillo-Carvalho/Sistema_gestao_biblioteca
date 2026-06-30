from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_login import LoginManager
from flask_bcrypt import Bcrypt
from typing import Final

# -------------------------------------------------------------
# CONSTANTES DE CONFIGURAÇÃO DO BANCO DE DADOS (MySQL)
# -------------------------------------------------------------
DB_CONECTION: Final[str] = 'mysql+pymysql' 
DB_USER:      Final[str] = 'root'
DB_PASSWORD:  Final[str] = ''
DB_HOST:      Final[str] = '127.0.0.1'
DB_PORT:      Final[str] = '3306'
DB_NAME:      Final[str] = 'bibliotech'

# Instanciando as extensões globalmente (padrão Factory)
db = SQLAlchemy()
migrate = Migrate()
bcrypt = Bcrypt()
login_manager = LoginManager()

def create_app():
    app = Flask(__name__)
    
    # Aplicando as configurações baseadas nas suas constantes
    app.config['SQLALCHEMY_DATABASE_URI'] = f"{DB_CONECTION}://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config["SECRET_KEY"] = 'sdaddasda4sdasd4s5d-4a6sdas84!!d8as49ds48'
    
    # Inicializando as extensões no contexto do aplicativo Flask
    db.init_app(app)
    migrate.init_app(app, db)
    bcrypt.init_app(app)
    login_manager.init_app(app)
    
    # Configurações de redirecionamento do LoginManager (RF02)
    login_manager.login_view = 'routes.login'  # Aponta para a rota de login dentro do arquivo routes
    login_manager.login_message = "Por favor, faça login para acessar esta página."
    login_manager.login_message_category = "warning"
    
    # Registro de Rotas (Blueprints ou importação direta do MVC)
    with app.app_context():

        from app.routes import routes
        app.register_blueprint(routes)
        from app import models
        
    return app