# models/veiculo_model.py
"""
Modelos relacionados a veículos
Inclui: Veiculo e Adaptacao
"""
from datetime import datetime
from models import db


# Tabela de Associação N:N entre Veiculo e Adaptacao
veiculo_adaptacao_assoc = db.Table('veiculo_adaptacao_assoc',
    db.Column('id_veiculo', db.Integer, db.ForeignKey('veiculo.id'), primary_key=True),
    db.Column('id_adaptacao', db.Integer, db.ForeignKey('adaptacao.id'), primary_key=True)
)


class Adaptacao(db.Model):
    """
    Modelo de Adaptação - Tipos de adaptações para veículos PCD
    """
    __tablename__ = 'adaptacao'
    
    # Campos da tabela
    id = db.Column(db.Integer, primary_key=True)
    tipo_adaptacao = db.Column(db.String(100), unique=True, nullable=False)
    descricao = db.Column(db.Text)
    
    def __repr__(self):
        return f'<Adaptacao {self.tipo_adaptacao}>'


class Veiculo(db.Model):
    """
    Modelo de Veículo - Catálogo de veículos disponíveis para locação
    """
    __tablename__ = 'veiculo'
    
    # Campos da tabela
    id = db.Column(db.Integer, primary_key=True)
    placa = db.Column(db.String(7), unique=True, nullable=False, index=True)
    marca = db.Column(db.String(50), nullable=False)
    modelo = db.Column(db.String(50), nullable=False)
    ano = db.Column(db.Integer)
    cor = db.Column(db.String(20))
    valor_diaria = db.Column(db.Numeric(10, 2), nullable=False)
    status = db.Column(db.String(20), default='Disponível', index=True)
    quilometragem = db.Column(db.Integer, default=0)
    combustivel = db.Column(db.String(20), default='Flex')
    numero_portas = db.Column(db.Integer, default=4)
    capacidade_passageiros = db.Column(db.Integer, default=5)
    descricao = db.Column(db.Text)
    is_adaptado = db.Column(db.Boolean, default=False)
    
    # Relacionamento com mídias (fotos e documentos)
    midias = db.relationship('VeiculoMidia', backref='veiculo', lazy='dynamic', cascade='all, delete-orphan')
    
    # Relacionamentos
    adaptacoes = db.relationship('Adaptacao', 
                                secondary=veiculo_adaptacao_assoc, 
                                backref=db.backref('veiculos_compativeis', lazy='dynamic'))
    locacoes = db.relationship('Locacao', backref='veiculo', lazy='dynamic')
    manutencoes = db.relationship('Manutencao', backref='veiculo', lazy='dynamic')
    
    def is_disponivel(self):
        """Verifica se o veículo está disponível para locação"""
        return self.status == 'Disponível'
    
    def get_adaptacoes_lista(self):
        """Retorna lista de adaptações em formato de texto"""
        if not self.adaptacoes:
            return 'Nenhuma'
        return ', '.join([a.tipo_adaptacao for a in self.adaptacoes])
    
    def get_total_locacoes(self):
        """Retorna o total de locações do veículo"""
        return self.locacoes.count()
    
    def get_locacao_ativa(self):
        """Retorna a locação ativa do veículo, se houver"""
        return self.locacoes.filter_by(status='Ativa').first()
    
    def calcular_valor_locacao(self, dias):
        """
        Calcula o valor total da locação baseado no número de dias
        
        Args:
            dias (int): Número de dias da locação
        
        Returns:
            float: Valor total da locação
        """
        if dias <= 0:
            return 0
        return float(self.valor_diaria) * dias
    
    def __repr__(self):
        return f'<Veiculo {self.marca} {self.modelo} - {self.placa}>'
