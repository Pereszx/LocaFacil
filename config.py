# config.py
"""
Arquivo de configuração do sistema LocaFácil
Contém as configurações de banco de dados, sessões e segurança
"""
import os
from datetime import timedelta

# Diretório base do projeto
BASE_DIR = os.path.abspath(os.path.dirname(__file__))

class Config:
    """Configuração base do sistema"""
    
    # Chave secreta para sessões e segurança
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'chave_secreta_locadora_veiculos_2024'
    
    # Configuração de sessões
    PERMANENT_SESSION_LIFETIME = timedelta(days=7)
    SESSION_COOKIE_SECURE = False  # True em produção com HTTPS
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    
    # Configuração de upload de arquivos
    UPLOAD_FOLDER = os.path.join(BASE_DIR, 'static', 'uploads')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB máximo
    ALLOWED_EXTENSIONS = {'pdf', 'png', 'jpg', 'jpeg'}
    

    # Configurações do Google OAuth
    GOOGLE_CLIENT_ID = os.environ.get('GOOGLE_CLIENT_ID', '317238901508-plh4482eh4f2ma7aj6r3kralj8ikt1qe.apps.googleusercontent.com')
    GOOGLE_CLIENT_SECRET = os.environ.get('GOOGLE_CLIENT_SECRET', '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')
    GOOGLE_DISCOVERY_URL = (
        "https://accounts.google.com/.well-known/openid-configuration"
    )
    

    SQLALCHEMY_ENGINE_OPTIONS = {
        'pool_recycle': 300,
        'pool_pre_ping': True
    }

class DevelopmentConfig(Config):
    """Configuração para ambiente de desenvolvimento"""
    DEBUG = True
    TESTING = False
    
    # SQLite para desenvolvimento (facilita testes)
    SQLALCHEMY_DATABASE_URI = 'sqlite:///' + os.path.join(BASE_DIR, 'database', 'locadora_dev.db')

class ProductionConfig(Config):
    """Configuração para ambiente de produção"""
    DEBUG = False
    TESTING = False
    
    # Configurações do banco de dados (MySQL ou PostgreSQL)
    DB_HOST = os.environ.get('DB_HOST', 'localhost')
    DB_PORT = os.environ.get('DB_PORT', '3306')
    DB_NAME = os.environ.get('DB_NAME', 'locadora_veiculos')
    DB_USER = os.environ.get('DB_USER', 'root')
    DB_PASSWORD = os.environ.get('DB_PASSWORD', '')
    
    # Tipo de banco de dados
    DATABASE_TYPE = os.environ.get('DATABASE_TYPE', 'mysql')  # 'mysql' ou 'postgresql'
    
    if DATABASE_TYPE == 'mysql':
        SQLALCHEMY_DATABASE_URI = f'mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}'
    else:
        SQLALCHEMY_DATABASE_URI = f'postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}'

class TestingConfig(Config):
    """Configuração para ambiente de testes"""
    DEBUG = True
    TESTING = True
    
    # SQLite em memória para testes rápidos
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    WTF_CSRF_ENABLED = False

# Dicionário de configurações disponíveis
config_dict = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}

def get_config(config_name='default'):
    """
    Retorna a configuração apropriada baseada no nome
    
    Args:
        config_name (str): Nome da configuração ('development', 'production', 'testing')
    
    Returns:
        Config: Classe de configuração
    """
    return config_dict.get(config_name, DevelopmentConfig)
