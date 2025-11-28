# models/multa_model.py
"""
Modelo de Multa - Multas aplicadas às locações
"""
from datetime import datetime
from models import db


class Multa(db.Model):
    """
    Modelo de Multa - Representa uma multa aplicada a uma locação
    """
    __tablename__ = 'multa'
    
    # Campos da tabela
    id = db.Column(db.Integer, primary_key=True)
    locacao_id = db.Column(db.Integer, db.ForeignKey('locacao.id'), nullable=False, index=True)
    tipo_multa = db.Column(db.String(50))
    valor_multa = db.Column(db.Numeric(10, 2), nullable=False)
    data_multa = db.Column(db.DateTime, default=datetime.now)
    descricao = db.Column(db.Text)
    status = db.Column(db.String(20), default='Pendente')
    
    def get_tipo_display(self):
        """Retorna o nome formatado do tipo de multa"""
        tipos = {
            'Atraso': 'Multa por Atraso',
            'Danos': 'Multa por Danos',
            'Trânsito': 'Multa de Trânsito',
            'Outros': 'Outras Multas'
        }
        return tipos.get(self.tipo_multa, self.tipo_multa)
    
    def is_paga(self):
        """Verifica se a multa foi paga"""
        return self.status == 'Paga'
    
    def is_pendente(self):
        """Verifica se a multa está pendente"""
        return self.status == 'Pendente'
    
    def __repr__(self):
        return f'<Multa {self.id} - {self.tipo_multa}>'
