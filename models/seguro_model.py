# models/seguro_model.py
"""
Modelo de Seguro - Seguros contratados para locações
"""
from datetime import datetime
from models import db


class Seguro(db.Model):
    """
    Modelo de Seguro - Representa um seguro contratado para uma locação
    """
    __tablename__ = 'seguro'
    
    # Campos da tabela
    id = db.Column(db.Integer, primary_key=True)
    locacao_id = db.Column(db.Integer, db.ForeignKey('locacao.id'), unique=True, nullable=False)
    tipo_seguro = db.Column(db.String(50))
    numero_apolice = db.Column(db.String(50))
    valor_seguro = db.Column(db.Numeric(10, 2), nullable=False)
    cobertura = db.Column(db.Text)
    data_inicio = db.Column(db.DateTime, nullable=False)
    data_fim = db.Column(db.DateTime, nullable=False)
    
    def get_tipo_display(self):
        """Retorna o nome formatado do tipo de seguro"""
        tipos = {
            'Básico': 'Seguro Básico',
            'Completo': 'Seguro Completo',
            'Premium': 'Seguro Premium'
        }
        return tipos.get(self.tipo_seguro, self.tipo_seguro)
    
    def __repr__(self):
        return f'<Seguro {self.id} - {self.tipo_seguro}>'
