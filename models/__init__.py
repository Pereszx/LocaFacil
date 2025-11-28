# models/__init__.py
"""
Módulo de modelos do sistema LocaFácil
Contém todas as classes de modelo (Model) da arquitetura MVC
"""
from flask_sqlalchemy import SQLAlchemy

# Instância do SQLAlchemy (será inicializada no app.py)
db = SQLAlchemy()

# Importa todos os modelos para facilitar o acesso
from models.user_model import Usuario, Cliente, Funcionario
from models.veiculo_model import Veiculo, Adaptacao
from models.midia_model import VeiculoMidia
from models.locacao_model import Locacao
from models.pagamento_model import Pagamento
from models.manutencao_model import Manutencao
from models.seguro_model import Seguro
from models.multa_model import Multa
from models.avaliacao_model import Avaliacao

# Lista de todos os modelos (útil para criar tabelas)
__all__ = [
    'db',
    'Usuario',
    'Cliente',
    'Funcionario',
    'Veiculo',
    'Adaptacao',
    'VeiculoMidia',
    'Locacao',
    'Pagamento',
    'Manutencao',
    'Seguro',
    'Multa',
    'Avaliacao'
]
