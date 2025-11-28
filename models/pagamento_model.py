# models/pagamento_model.py
"""
Modelo de Pagamento - Registros de pagamentos das locações
"""
from datetime import datetime
from models import db


class Pagamento(db.Model):
    """
    Modelo de Pagamento - Representa um pagamento relacionado a uma locação
    """
    __tablename__ = 'pagamento'
    
    # Campos da tabela
    id = db.Column(db.Integer, primary_key=True)
    locacao_id = db.Column(db.Integer, db.ForeignKey('locacao.id'), nullable=False, index=True)
    data_pagamento = db.Column(db.DateTime, default=datetime.now)
    valor_pago = db.Column(db.Numeric(10, 2), nullable=False)
    forma_pagamento = db.Column(db.String(50))
    status_pagamento = db.Column(db.String(20), default='Pendente')
    comprovante_path = db.Column(db.String(255))
    observacoes = db.Column(db.Text)
    
    def get_forma_pagamento_display(self):
        """Retorna o nome formatado da forma de pagamento"""
        formas = {
            'Dinheiro': 'Dinheiro',
            'Cartão Crédito': 'Cartão de Crédito',
            'Cartão Débito': 'Cartão de Débito',
            'PIX': 'PIX',
            'Transferência': 'Transferência Bancária'
        }
        return formas.get(self.forma_pagamento, self.forma_pagamento)
    
    def is_aprovado(self):
        """Verifica se o pagamento foi aprovado"""
        return self.status_pagamento == 'Aprovado'
    
    def is_pendente(self):
        """Verifica se o pagamento está pendente"""
        return self.status_pagamento == 'Pendente'
    
    def __repr__(self):
        return f'<Pagamento {self.id} - R$ {self.valor_pago}>'
