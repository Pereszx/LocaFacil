# models/midia_model.py
"""
Modelo de Mídia de Veículo - Fotos e Documentos
"""
from models import db
from datetime import datetime

class VeiculoMidia(db.Model):
    """
    Modelo para armazenar informações sobre fotos e documentos de veículos.
    """
    __tablename__ = 'veiculo_midia'
    
    # Campos da tabela
    id = db.Column(db.Integer, primary_key=True)
    veiculo_id = db.Column(db.Integer, db.ForeignKey('veiculo.id'), nullable=False)
    caminho_arquivo = db.Column(db.String(255), nullable=False)
    tipo = db.Column(db.String(50), nullable=False) # 'foto' ou 'documento'
    data_upload = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<VeiculoMidia {self.tipo} - Veiculo {self.veiculo_id}>'

    @property
    def is_foto(self):
        return self.tipo == 'foto'

    @property
    def is_documento(self):
        return self.tipo == 'documento'
