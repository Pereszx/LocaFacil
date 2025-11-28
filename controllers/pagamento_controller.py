# controllers/pagamento_controller.py
"""
Controller de Pagamentos
Gerencia pagamentos e upload de comprovantes
"""
from flask import Blueprint, render_template, redirect, url_for, request, flash, send_from_directory
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from models import db
from models.pagamento_model import Pagamento
from models.locacao_model import Locacao
from models.user_model import Cliente
from datetime import datetime
import os

# Cria o blueprint
pagamento_bp = Blueprint('pagamento', __name__, url_prefix='/pagamentos')

# Configurações de upload
UPLOAD_FOLDER = 'static/uploads/comprovantes'
ALLOWED_EXTENSIONS = {'pdf', 'png', 'jpg', 'jpeg'}


def allowed_file(filename):
    """
    Verifica se a extensão do arquivo é permitida
    
    Args:
        filename (str): Nome do arquivo
    
    Returns:
        bool: True se extensão permitida, False caso contrário
    """
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@pagamento_bp.route('/registrar/<int:locacao_id>', methods=['GET', 'POST'])
@login_required
def registrar(locacao_id):
    """
    Registra novo pagamento para uma locação
    Inclui upload de comprovante (requisito obrigatório)
    """
    locacao = Locacao.query.get_or_404(locacao_id)
    
    # Verifica permissão
    if current_user.is_cliente():
        cliente = Cliente.query.filter_by(usuario_id=current_user.id).first()
        if not cliente or locacao.cliente_id != cliente.id:
            flash('Você não tem permissão para pagar esta locação.', 'danger')
            return redirect(url_for('index'))
    elif not current_user.is_funcionario():
        flash('Acesso negado.', 'danger')
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        try:
            # Coleta dados
            valor_pago = request.form.get('valor_pago', '').strip()
            forma_pagamento = request.form.get('forma_pagamento')
            observacoes = request.form.get('observacoes', '').strip()
            
            # Validações
            if not all([valor_pago, forma_pagamento]):
                flash('Valor e forma de pagamento são obrigatórios.', 'danger')
                return redirect(url_for('pagamento.registrar', locacao_id=locacao_id))
            
            # Converte valor
            try:
                valor_pago = float(valor_pago.replace(',', '.'))
            except ValueError:
                flash('Valor inválido.', 'danger')
                return redirect(url_for('pagamento.registrar', locacao_id=locacao_id))
            
            if valor_pago <= 0:
                flash('Valor deve ser maior que zero.', 'danger')
                return redirect(url_for('pagamento.registrar', locacao_id=locacao_id))
            
            # Processa upload de comprovante
            comprovante_path = None
            if 'comprovante' in request.files:
                file = request.files['comprovante']
                
                if file and file.filename != '':
                    if allowed_file(file.filename):
                        # Cria nome seguro para o arquivo
                        filename = secure_filename(file.filename)
                        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                        filename = f'comprovante_{locacao_id}_{timestamp}_{filename}'
                        
                        # Cria diretório se não existir
                        upload_dir = os.path.join('static', 'uploads', 'comprovantes')
                        os.makedirs(upload_dir, exist_ok=True)
                        
                        # Salva arquivo
                        filepath = os.path.join(upload_dir, filename)
                        file.save(filepath)
                        comprovante_path = filepath
                    else:
                        flash('Tipo de arquivo não permitido. Use PDF, PNG ou JPG.', 'danger')
                        return redirect(url_for('pagamento.registrar', locacao_id=locacao_id))
            
            # Cria pagamento
            novo_pagamento = Pagamento(
                locacao_id=locacao.id,
                valor_pago=valor_pago,
                forma_pagamento=forma_pagamento,
                status_pagamento='Pendente',
                comprovante_path=comprovante_path,
                observacoes=observacoes
            )
            
            db.session.add(novo_pagamento)
            db.session.commit()
            
            flash('Pagamento registrado com sucesso! Aguarde aprovação.', 'success')
            
            if current_user.is_cliente():
                return redirect(url_for('locacao.minhas_locacoes'))
            else:
                return redirect(url_for('locacao.listar_todas'))
        
        except Exception as e:
            db.session.rollback()
            flash(f'Erro ao registrar pagamento: {str(e)}', 'danger')
    
    return render_template('pagamentos/registrar.html', locacao=locacao)


@pagamento_bp.route('/aprovar/<int:id>', methods=['POST'])
@login_required
def aprovar(id):
    """
    Aprova um pagamento
    Apenas para funcionários
    """
    if not current_user.is_funcionario():
        flash('Acesso restrito a funcionários.', 'danger')
        return redirect(url_for('index'))
    
    pagamento = Pagamento.query.get_or_404(id)
    
    if pagamento.status_pagamento != 'Pendente':
        flash('Este pagamento não está pendente.', 'danger')
        return redirect(url_for('pagamento.listar_pendentes'))
    
    try:
        pagamento.status_pagamento = 'Aprovado'
        db.session.commit()
        flash('Pagamento aprovado com sucesso!', 'success')
    
    except Exception as e:
        db.session.rollback()
        flash(f'Erro ao aprovar pagamento: {str(e)}', 'danger')
    
    return redirect(url_for('pagamento.listar_pendentes'))


@pagamento_bp.route('/recusar/<int:id>', methods=['POST'])
@login_required
def recusar(id):
    """
    Recusa um pagamento
    Apenas para funcionários
    """
    if not current_user.is_funcionario():
        flash('Acesso restrito a funcionários.', 'danger')
        return redirect(url_for('index'))
    
    pagamento = Pagamento.query.get_or_404(id)
    
    if pagamento.status_pagamento != 'Pendente':
        flash('Este pagamento não está pendente.', 'danger')
        return redirect(url_for('pagamento.listar_pendentes'))
    
    try:
        pagamento.status_pagamento = 'Recusado'
        db.session.commit()
        flash('Pagamento recusado.', 'info')
    
    except Exception as e:
        db.session.rollback()
        flash(f'Erro ao recusar pagamento: {str(e)}', 'danger')
    
    return redirect(url_for('pagamento.listar_pendentes'))


@pagamento_bp.route('/pendentes', methods=['GET'])
@login_required
def listar_pendentes():
    """
    Lista pagamentos pendentes
    Apenas para funcionários
    """
    if not current_user.is_funcionario():
        flash('Acesso restrito a funcionários.', 'danger')
        return redirect(url_for('index'))
    
    # Busca pagamentos pendentes com JOIN
    pagamentos = db.session.query(Pagamento)\
        .join(Locacao)\
        .filter(Pagamento.status_pagamento == 'Pendente')\
        .order_by(Pagamento.data_pagamento.desc())\
        .all()
    
    return render_template('pagamentos/pendentes.html', pagamentos=pagamentos)


@pagamento_bp.route('/download/<int:id>', methods=['GET'])
@login_required
def download_comprovante(id):
    """
    Download de comprovante de pagamento
    Requisito de sistema de download
    """
    pagamento = Pagamento.query.get_or_404(id)
    
    # Verifica permissão
    if current_user.is_cliente():
        cliente = Cliente.query.filter_by(usuario_id=current_user.id).first()
        if not cliente or pagamento.locacao.cliente_id != cliente.id:
            flash('Você não tem permissão para acessar este comprovante.', 'danger')
            return redirect(url_for('index'))
    elif not current_user.is_funcionario():
        flash('Acesso negado.', 'danger')
        return redirect(url_for('index'))
    
    if not pagamento.comprovante_path:
        flash('Este pagamento não possui comprovante.', 'info')
        return redirect(request.referrer or url_for('index'))
    
    # Verifica se arquivo existe
    if not os.path.exists(pagamento.comprovante_path):
        flash('Arquivo de comprovante não encontrado.', 'danger')
        return redirect(request.referrer or url_for('index'))
    
    # Envia arquivo
    directory = os.path.dirname(pagamento.comprovante_path)
    filename = os.path.basename(pagamento.comprovante_path)
    
    return send_from_directory(directory, filename, as_attachment=True)
