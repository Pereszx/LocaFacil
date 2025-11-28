"""
Sistema LocaFácil - Locadora de Veículos
Arquitetura MVC com Flask + SQLAlchemy
"""
from flask import Flask, render_template
from flask_login import LoginManager
from config import get_config
from utils.custom_filters import register_filters
from models import db
import models
import os

# Importa todos os modelos para garantir que o SQLAlchemy os encontre


def create_app():
    app = Flask(__name__)
    app.config.from_object(get_config())

    # Configuração do Flask-SQLAlchemy
    db.init_app(app)

    # Configuração do Flask-Login
    login_manager = LoginManager()
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'

    from models.user_model import Usuario
    @login_manager.user_loader
    def load_user(user_id):
        return Usuario.query.get(int(user_id))

    # Criação das tabelas do banco de dados
    with app.app_context():
        db.create_all()
        
        # Popula dados iniciais (Admin, Funcionário, Veículos de Teste)
        from utils.populate_data import populate_initial_data
        populate_initial_data()
        
        # Registra filtros customizados do Jinja2
        register_filters(app)
        
        # Criação dos diretórios de upload
        upload_folder = app.config['UPLOAD_FOLDER']
        if not os.path.exists(upload_folder):
            os.makedirs(upload_folder)
        
        # Importa e registra os blueprints
        from controllers.main_controller import main_bp
        from controllers.auth_controller import auth_bp
        from controllers.admin_controller import admin_bp
        from controllers.veiculo_controller import veiculo_bp
        from controllers.locacao_controller import locacao_bp
        from controllers.fipe_controller import fipe_bp
        from controllers.user_controller import user_bp

        app.register_blueprint(main_bp)
        app.register_blueprint(auth_bp, url_prefix='/auth')
        app.register_blueprint(admin_bp, url_prefix='/admin')
        app.register_blueprint(veiculo_bp, url_prefix='/veiculos')
        app.register_blueprint(locacao_bp, url_prefix='/locacoes')
        app.register_blueprint(fipe_bp, url_prefix='/fipe')
        app.register_blueprint(user_bp, url_prefix='/user')

    return app

if __name__ == '__main__':
    app = create_app()
    print("============================================================")
    print("Sistema LocaFácil - Locadora de Veículos")
    print("Arquitetura MVC com Flask + SQLAlchemy")
    print("============================================================")
    print(f"Servidor rodando em: http://127.0.0.1:5000")
    print("============================================================")
    app.run(debug=True, host='0.0.0.0')
