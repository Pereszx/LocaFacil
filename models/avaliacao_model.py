# models/avaliacao_model.py
"""
Modelo de Avaliação - Avaliações dos clientes sobre as locações
"""
from datetime import datetime
from models import db


class Avaliacao(db.Model):
    """
    Modelo de Avaliação - Representa uma avaliação feita por um cliente sobre uma locação
    """
    __tablename__ = 'avaliacao'
    
    # Campos da tabela
    id = db.Column(db.Integer, primary_key=True)
    locacao_id = db.Column(db.Integer, db.ForeignKey('locacao.id'), unique=True, nullable=False)
    nota = db.Column(db.Integer, nullable=False)
    comentario = db.Column(db.Text)
    data_avaliacao = db.Column(db.DateTime, default=datetime.now)
    
    def get_estrelas(self):
        """
        Retorna representação em estrelas da nota
        
        Returns:
            str: String com estrelas (★) e estrelas vazias (☆)
        """
        estrelas_cheias = '★' * self.nota
        estrelas_vazias = '☆' * (5 - self.nota)
        return estrelas_cheias + estrelas_vazias
    
    def __repr__(self):
        return f'<Avaliacao {self.id} - Nota: {self.nota}>'
