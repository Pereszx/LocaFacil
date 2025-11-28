# models/manutencao_model.py
"""
Modelo de Manutenção - Histórico de manutenções dos veículos
"""
from datetime import datetime
from models import db


class Manutencao(db.Model):
    """
    Modelo de Manutenção - Representa uma manutenção realizada em um veículo
    """
    __tablename__ = 'manutencao'
    
    # Campos da tabela
    id = db.Column(db.Integer, primary_key=True)
    veiculo_id = db.Column(db.Integer, db.ForeignKey('veiculo.id'), nullable=False, index=True)
    funcionario_id = db.Column(db.Integer, db.ForeignKey('funcionario.id'))
    data_manutencao = db.Column(db.DateTime, default=datetime.now)
    tipo_manutencao = db.Column(db.String(50))
    descricao = db.Column(db.Text, nullable=False)
    custo = db.Column(db.Numeric(10, 2), default=0)
    quilometragem_manutencao = db.Column(db.Integer)
    status = db.Column(db.String(20), default='Concluída')
    
    def get_tipo_display(self):
        """Retorna o nome formatado do tipo de manutenção"""
        tipos = {
            'Preventiva': 'Manutenção Preventiva',
            'Corretiva': 'Manutenção Corretiva',
            'Revisão': 'Revisão',
            'Limpeza': 'Limpeza',
            'Outros': 'Outros'
        }
        return tipos.get(self.tipo_manutencao, self.tipo_manutencao)
    
    def __repr__(self):
        return f'<Manutencao {self.id} - {self.tipo_manutencao}>'
