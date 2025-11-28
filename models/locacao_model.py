# models/locacao_model.py
"""
Modelo de Locação - Registros de locações de veículos
"""
from datetime import datetime
from models import db


class Locacao(db.Model):
    """
    Modelo de Locação - Representa uma locação de veículo por um cliente
    """
    __tablename__ = 'locacao'
    
    # Campos da tabela
    id = db.Column(db.Integer, primary_key=True)
    
    # Chaves estrangeiras
    veiculo_id = db.Column(db.Integer, db.ForeignKey('veiculo.id'), nullable=False, index=True)
    cliente_id = db.Column(db.Integer, db.ForeignKey('cliente.id'), nullable=False, index=True)
    
    # Datas importantes
    data_criacao = db.Column(db.DateTime, default=datetime.now)
    data_retirada = db.Column(db.DateTime, nullable=False)
    data_devolucao_prevista = db.Column(db.DateTime, nullable=False)
    data_devolucao_real = db.Column(db.DateTime)
    data_cancelamento = db.Column(db.DateTime)
    
    # Valores financeiros
    valor_diaria = db.Column(db.Numeric(10, 2), nullable=False)
    valor_total_previsto = db.Column(db.Numeric(10, 2), nullable=False)
    valor_total_real = db.Column(db.Numeric(10, 2))
    valor_multa = db.Column(db.Numeric(10, 2), default=0)
    desconto = db.Column(db.Numeric(10, 2), default=0)
    
    # Status e informações
    status = db.Column(db.String(20), default='Pendente', index=True)
    quilometragem_inicial = db.Column(db.Integer)
    quilometragem_final = db.Column(db.Integer)
    observacoes = db.Column(db.Text)
    
    # Relacionamentos
    pagamentos = db.relationship('Pagamento', backref='locacao', lazy='dynamic', cascade='all, delete-orphan')
    seguro = db.relationship('Seguro', backref='locacao', uselist=False, cascade='all, delete-orphan')
    multas = db.relationship('Multa', backref='locacao', lazy='dynamic', cascade='all, delete-orphan')
    avaliacao = db.relationship('Avaliacao', backref='locacao', uselist=False, cascade='all, delete-orphan')
    
    def calcular_dias_locacao(self):
        """
        Calcula o número de dias da locação
        
        Returns:
            int: Número de dias entre retirada e devolução prevista
        """
        if self.data_retirada and self.data_devolucao_prevista:
            delta = self.data_devolucao_prevista - self.data_retirada
            return max(1, delta.days)
        return 0
    
    def calcular_dias_reais(self):
        """
        Calcula o número de dias reais da locação (se já devolvido)
        
        Returns:
            int: Número de dias entre retirada e devolução real
        """
        if self.data_retirada and self.data_devolucao_real:
            delta = self.data_devolucao_real - self.data_retirada
            return max(1, delta.days)
        return 0
    
    def calcular_atraso(self):
        """
        Calcula o número de dias de atraso na devolução
        
        Returns:
            int: Número de dias de atraso (0 se não houver atraso)
        """
        if self.data_devolucao_real and self.data_devolucao_prevista:
            if self.data_devolucao_real > self.data_devolucao_prevista:
                delta = self.data_devolucao_real - self.data_devolucao_prevista
                return delta.days
        return 0
    
    def get_total_pago(self):
        """
        Calcula o total já pago na locação
        
        Returns:
            float: Soma de todos os pagamentos aprovados
        """
        total = db.session.query(db.func.sum(db.cast(db.text('pagamento.valor_pago'), db.Numeric)))\
            .filter(db.text('pagamento.locacao_id = :locacao_id AND pagamento.status_pagamento = :status'))\
            .params(locacao_id=self.id, status='Aprovado')\
            .scalar()
        return float(total) if total else 0.0
    
    def get_saldo_pendente(self):
        """
        Calcula o saldo pendente de pagamento
        
        Returns:
            float: Valor total previsto menos o total já pago
        """
        total_pago = self.get_total_pago()
        valor_previsto = float(self.valor_total_previsto) if self.valor_total_previsto else 0.0
        return valor_previsto - total_pago
    
    def is_ativa(self):
        """Verifica se a locação está ativa"""
        return self.status == 'Ativa'
    
    def is_concluida(self):
        """Verifica se a locação está concluída"""
        return self.status == 'Concluída'
    
    def is_cancelada(self):
        """Verifica se a locação foi cancelada"""
        return self.status == 'Cancelada'
    
    def pode_avaliar(self):
        """Verifica se a locação pode receber avaliação"""
        return self.is_concluida() and not self.avaliacao
    
    def __repr__(self):
        return f'<Locacao {self.id} - {self.status}>'
