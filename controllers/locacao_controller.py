# controllers/locacao_controller.py
"""
Controller de Locações
Gerencia CRUD de locações de veículos
"""
from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_required, current_user
from models import db
from models.locacao_model import Locacao
from models.veiculo_model import Veiculo
from models.user_model import Cliente
from datetime import datetime, timedelta

# Cria o blueprint
locacao_bp = Blueprint('locacao', __name__, url_prefix='/locacoes')


@locacao_bp.route('/sucesso', methods=['GET'])
@login_required
def sucesso():
    """Página de sucesso da locação com link para download da documentação."""
    return render_template('locacao/sucesso.html')

@locacao_bp.route('/minhas-locacoes', methods=['GET'])
@login_required
def minhas_locacoes():
    """
    Lista locações do cliente logado
    Apenas para clientes
    """
    if not current_user.is_cliente():
        flash('Acesso restrito a clientes.', 'danger')
        return redirect(url_for('index'))
    
    # Busca cliente
    cliente = Cliente.query.filter_by(usuario_id=current_user.id).first()
    
    if not cliente:
        flash('Perfil de cliente não encontrado.', 'danger')
        return redirect(url_for('index'))
    
    # Busca locações do cliente
    locacoes = Locacao.query.filter_by(cliente_id=cliente.id)\
        .order_by(Locacao.data_criacao.desc()).all()
    
    return render_template('locacoes/minhas_locacoes.html', locacoes=locacoes)


@locacao_bp.route('/solicitar/<int:veiculo_id>', methods=['GET', 'POST'])
@login_required
def solicitar(veiculo_id):
    """
    Solicita nova locação de veículo
    Apenas para clientes
    """
    if not current_user.is_cliente():
        flash('Apenas clientes podem solicitar locações.', 'danger')
        return redirect(url_for('index'))
    
    # Busca veículo
    veiculo = Veiculo.query.get_or_404(veiculo_id)
    
    # Verifica disponibilidade
    if veiculo.status != 'Disponível':
        flash('Este veículo não está disponível no momento.', 'danger')
        return redirect(url_for('veiculo.listar'))
    
    # Busca cliente
    cliente = Cliente.query.filter_by(usuario_id=current_user.id).first()
    
    if not cliente:
        flash('Perfil de cliente não encontrado.', 'danger')
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        try:
            # Coleta dados do formulário
            data_retirada_str = request.form.get('data_retirada')
            data_devolucao_str = request.form.get('data_devolucao')
            
            # Validações
            if not all([data_retirada_str, data_devolucao_str]):
                flash('Informe as datas de retirada e devolução.', 'danger')
                return redirect(url_for('locacao.solicitar', veiculo_id=veiculo_id))
            
            # Converte strings para datetime
            data_retirada = datetime.strptime(data_retirada_str, '%Y-%m-%d')
            data_devolucao = datetime.strptime(data_devolucao_str, '%Y-%m-%d')
            
            # Validações de datas
            if data_retirada < datetime.now():
                flash('Data de retirada não pode ser no passado.', 'danger')
                return redirect(url_for('locacao.solicitar', veiculo_id=veiculo_id))
            
            if data_devolucao <= data_retirada:
                flash('Data de devolução deve ser posterior à data de retirada.', 'danger')
                return redirect(url_for('locacao.solicitar', veiculo_id=veiculo_id))
            
            # Calcula dias e valor
            dias = (data_devolucao - data_retirada).days
            if dias < 1:
                dias = 1
            
            valor_total = veiculo.calcular_valor_locacao(dias)
            
            # Cria locação
            nova_locacao = Locacao(
                veiculo_id=veiculo.id,
                cliente_id=cliente.id,
                data_retirada=data_retirada,
                data_devolucao_prevista=data_devolucao,
                valor_diaria=veiculo.valor_diaria,
                valor_total_previsto=valor_total,
                status='Pendente'
            )
            
            db.session.add(nova_locacao)
            db.session.commit()
            
            flash('Locação solicitada com sucesso! Faça o download da documentação.', 'success')
            return redirect(url_for('locacao.sucesso'))
            
        except ValueError:
            flash('Formato de data inválido.', 'danger')
        except Exception as e:
            db.session.rollback()
            flash(f'Erro ao solicitar locação: {str(e)}', 'danger')
    
    return render_template('locacoes/solicitar.html', veiculo=veiculo)


@locacao_bp.route('/cancelar/<int:id>', methods=['POST'])
@login_required
def cancelar(id):
    """
    Cancela uma locação
    Apenas o cliente dono da locação pode cancelar
    """
    locacao = Locacao.query.get_or_404(id)
    
    # Busca cliente
    cliente = Cliente.query.filter_by(usuario_id=current_user.id).first()
    
    # Verifica se é o dono da locação
    if not cliente or locacao.cliente_id != cliente.id:
        flash('Você não tem permissão para cancelar esta locação.', 'danger')
        return redirect(url_for('locacao.minhas_locacoes'))
    
    # Verifica se pode cancelar
    if locacao.status not in ['Pendente', 'Ativa']:
        flash('Esta locação não pode ser cancelada.', 'danger')
        return redirect(url_for('locacao.minhas_locacoes'))
    
    try:
        locacao.status = 'Cancelada'
        locacao.data_cancelamento = datetime.now()
        
        # Libera veículo se estava locado
        if locacao.veiculo.status == 'Locado':
            locacao.veiculo.status = 'Disponível'
        
        db.session.commit()
        flash('Locação cancelada com sucesso.', 'info')
    
    except Exception as e:
        db.session.rollback()
        flash(f'Erro ao cancelar locação: {str(e)}', 'danger')
    
    return redirect(url_for('locacao.minhas_locacoes'))


@locacao_bp.route('/detalhes/<int:id>', methods=['GET'])
@login_required
def detalhes(id):
    """
    Exibe detalhes de uma locação
    """
    locacao = Locacao.query.get_or_404(id)
    
    # Verifica permissão
    if current_user.is_cliente():
        cliente = Cliente.query.filter_by(usuario_id=current_user.id).first()
        if not cliente or locacao.cliente_id != cliente.id:
            flash('Você não tem permissão para ver esta locação.', 'danger')
            return redirect(url_for('index'))
    elif not current_user.is_funcionario():
        flash('Acesso negado.', 'danger')
        return redirect(url_for('index'))
    
    return render_template('locacoes/detalhes.html', locacao=locacao)


@locacao_bp.route('/todas', methods=['GET'])
@login_required
def listar_todas():
    """
    Lista todas as locações
    Apenas para funcionários
    """
    if not current_user.is_funcionario():
        flash('Acesso restrito a funcionários.', 'danger')
        return redirect(url_for('index'))
    
    # Busca todas as locações com JOIN para otimizar
    locacoes = db.session.query(Locacao)\
        .join(Cliente)\
        .join(Veiculo)\
        .order_by(Locacao.data_criacao.desc())\
        .all()
        
    locacoes_pendentes = Locacao.query.filter_by(status='Pendente').order_by(Locacao.data_criacao.asc()).all()
    
    return render_template('locacoes/listar_todas.html', 
                         locacoes=locacoes,
                         locacoes_pendentes=locacoes_pendentes)


@locacao_bp.route('/aprovar/<int:id>', methods=['POST'])
@login_required
def aprovar(id):
    """
    Aprova uma locação pendente
    Apenas para funcionários
    """
    if not current_user.is_funcionario():
        flash('Acesso restrito a funcionários.', 'danger')
        return redirect(url_for('index'))
    
    locacao = Locacao.query.get_or_404(id)
    
    if locacao.status != 'Pendente':
        flash('Esta locação não está pendente.', 'danger')
        return redirect(url_for('locacao.listar_todas'))
    
    try:
        locacao.status = 'Ativa'
        locacao.veiculo.status = 'Locado'
        locacao.quilometragem_inicial = locacao.veiculo.quilometragem
        locacao.data_aprovacao = datetime.now() # Adicionado para rastreamento
        
        db.session.commit()
        flash('Locação aprovada com sucesso!', 'success')
    
    except Exception as e:
        db.session.rollback()
        flash(f'Erro ao aprovar locação: {str(e)}', 'danger')
    
    return redirect(url_for('locacao.listar_todas'))

@locacao_bp.route('/rejeitar/<int:id>', methods=['POST'])
@login_required
def rejeitar(id):
    """
    Rejeita uma locação pendente
    Apenas para funcionários
    """
    if not current_user.is_funcionario():
        flash('Acesso restrito a funcionários.', 'danger')
        return redirect(url_for('index'))
    
    locacao = Locacao.query.get_or_404(id)
    
    if locacao.status != 'Pendente':
        flash('Esta locação não está pendente.', 'danger')
        return redirect(url_for('locacao.listar_todas'))
    
    try:
        locacao.status = 'Rejeitada'
        locacao.data_rejeicao = datetime.now() # Adicionado para rastreamento
        
        db.session.commit()
        flash('Locação rejeitada com sucesso!', 'success')
    
    except Exception as e:
        db.session.rollback()
        flash(f'Erro ao rejeitar locação: {str(e)}', 'danger')
    
    return redirect(url_for('locacao.listar_todas'))


@locacao_bp.route('/finalizar/<int:id>', methods=['GET', 'POST'])
@login_required
def finalizar(id):
    """
    Finaliza uma locação ativa
    Apenas para funcionários
    """
    if not current_user.is_funcionario():
        flash('Acesso restrito a funcionários.', 'danger')
        return redirect(url_for('index'))
    
    locacao = Locacao.query.get_or_404(id)
    
    if locacao.status != 'Ativa':
        flash('Esta locação não está ativa.', 'danger')
        return redirect(url_for('locacao.listar_todas'))
    
    if request.method == 'POST':
        try:
            quilometragem_final = int(request.form.get('quilometragem_final', 0))
            
            # Validações
            if quilometragem_final < locacao.quilometragem_inicial:
                flash('Quilometragem final não pode ser menor que a inicial.', 'danger')
                return redirect(url_for('locacao.finalizar', id=id))
            
            # Atualiza locação
            locacao.data_devolucao_real = datetime.now()
            locacao.quilometragem_final = quilometragem_final
            locacao.status = 'Concluída'
            
            # Atualiza veículo
            locacao.veiculo.quilometragem = quilometragem_final
            locacao.veiculo.status = 'Disponível'
            
            # Calcula valor real
            dias_reais = locacao.calcular_dias_reais()
            locacao.valor_total_real = float(locacao.valor_diaria) * dias_reais
            
            # Verifica atraso e aplica multa se necessário
            dias_atraso = locacao.calcular_atraso()
            if dias_atraso > 0:
                from models.multa_model import Multa
                valor_multa_atraso = dias_atraso * float(locacao.valor_diaria) * 0.5
                
                multa = Multa(
                    locacao_id=locacao.id,
                    tipo_multa='Atraso',
                    valor_multa=valor_multa_atraso,
                    descricao=f'Multa por atraso de {dias_atraso} dia(s)',
                    status='Pendente'
                )
                db.session.add(multa)
            
            db.session.commit()
            flash('Locação finalizada com sucesso!', 'success')
            return redirect(url_for('locacao.listar_todas'))
        
        except Exception as e:
            db.session.rollback()
            flash(f'Erro ao finalizar locação: {str(e)}', 'danger')
    
    return render_template('locacoes/finalizar.html', locacao=locacao)
