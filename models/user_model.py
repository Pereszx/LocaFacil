# models/user_model.py
"""
Modelos relacionados a usuários do sistema
Inclui: Usuario, Cliente e Funcionario
"""
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
from models import db


class Usuario(db.Model, UserMixin):
    """
    Modelo de Usuário - Classe base para todos os usuários do sistema
    Herda de UserMixin para integração com Flask-Login
    """
    __tablename__ = 'usuario'
    
    # Campos da tabela
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False, index=True)
    senha_hash = db.Column(db.String(128), nullable=False)
    tipo_usuario = db.Column(db.String(50), default='Cliente', nullable=False)
    data_criacao = db.Column(db.DateTime, default=datetime.now)
    ativo = db.Column(db.Boolean, default=True)
    
    # Relacionamentos
    cliente = db.relationship('Cliente', backref='usuario', uselist=False, cascade='all, delete-orphan')
    funcionario = db.relationship('Funcionario', backref='usuario', uselist=False, cascade='all, delete-orphan')
    
    def set_password(self, password):
        """
        Define a senha do usuário usando hash
        
        Args:
            password (str): Senha em texto plano
        """
        self.senha_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """
        Verifica se a senha fornecida está correta
        
        Args:
            password (str): Senha em texto plano para verificar
        
        Returns:
            bool: True se a senha estiver correta, False caso contrário
        """
        return check_password_hash(self.senha_hash, password)
    
    def is_admin(self):
        """Verifica se o usuário é administrador"""
        return self.tipo_usuario == 'Administrador'
    
    def is_funcionario(self):
        """Verifica se o usuário é funcionário ou administrador"""
        return self.tipo_usuario in ['Funcionario', 'Administrador']
    
    def is_cliente(self):
        """Verifica se o usuário é cliente"""
        return self.tipo_usuario == 'Cliente'
    
    def can_manage_vehicles(self):
        """Verifica se o usuário pode gerenciar veículos"""
        return self.is_funcionario()
    
    def can_manage_users(self):
        """Verifica se o usuário pode gerenciar outros usuários"""
        return self.is_admin()
    
    def __repr__(self):
        return f'<Usuario {self.nome} - {self.email}>'


class Cliente(db.Model):
    """
    Modelo de Cliente - Dados específicos de clientes
    Relacionamento 1:1 com Usuario
    """
    __tablename__ = 'cliente'
    
    # Campos da tabela
    id = db.Column(db.Integer, primary_key=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuario.id'), unique=True, nullable=False)
    cpf = db.Column(db.String(14), unique=True, index=True)
    telefone = db.Column(db.String(15))
    endereco = db.Column(db.Text)
    is_pcd = db.Column(db.Boolean, default=False)
    cnh = db.Column(db.String(20))
    data_nascimento = db.Column(db.Date)
    data_cadastro = db.Column(db.DateTime, default=datetime.now)
    
    # Relacionamentos
    locacoes = db.relationship('Locacao', backref='cliente', lazy='dynamic')
    
    def get_total_locacoes(self):
        """Retorna o total de locações do cliente"""
        return self.locacoes.count()
    
    def get_locacoes_ativas(self):
        """Retorna as locações ativas do cliente"""
        return self.locacoes.filter_by(status='Ativa').all()
    
    def __repr__(self):
        return f'<Cliente {self.usuario.nome if self.usuario else "Sem usuário"}>'


class Funcionario(db.Model):
    """
    Modelo de Funcionário - Dados específicos de funcionários
    Relacionamento 1:1 com Usuario
    """
    __tablename__ = 'funcionario'
    
    # Campos da tabela
    id = db.Column(db.Integer, primary_key=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuario.id'), unique=True, nullable=False)
    matricula = db.Column(db.String(20), unique=True)
    departamento = db.Column(db.String(50))
    data_admissao = db.Column(db.Date)
    salario = db.Column(db.Numeric(10, 2))
    
    # Relacionamentos
    manutencoes = db.relationship('Manutencao', backref='funcionario', lazy='dynamic')
    
    def get_total_manutencoes(self):
        """Retorna o total de manutenções realizadas pelo funcionário"""
        return self.manutencoes.count()
    
    def __repr__(self):
        return f'<Funcionario {self.usuario.nome if self.usuario else "Sem usuário"}>'
