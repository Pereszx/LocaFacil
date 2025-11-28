# controllers/__init__.py
"""
Módulo de controladores do sistema LocaFácil
Contém todas as classes de controle (Controller) da arquitetura MVC
"""

# Importa todos os blueprints para facilitar o registro no app
from controllers.auth_controller import auth_bp
from controllers.veiculo_controller import veiculo_bp
from controllers.locacao_controller import locacao_bp
from controllers.admin_controller import admin_bp
from controllers.pagamento_controller import pagamento_bp

# Lista de todos os blueprints
__all__ = [
    'auth_bp',
    'veiculo_bp',
    'locacao_bp',
    'admin_bp',
    'pagamento_bp'
]
