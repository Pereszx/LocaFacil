# controllers/admin_controller.py
"""
Controller Administrativo
Gerencia usuários, relatórios e consultas complexas
"""
from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_required, current_user
from functools import wraps
from models import db
from models.user_model import Usuario, Cliente, Funcionario
from models.veiculo_model import Veiculo
from models.locacao_model import Locacao
from models.pagamento_model import Pagamento
from models.multa_model import Multa
from sqlalchemy import func, and_, or_

# Cria o blueprint
admin_bp = Blueprint('admin', __name__, url_prefix='/admin')


def admin_required(f):
    """
    Decorator para exigir permissão de administrador
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin():
            flash('Acesso restrito a administradores.', 'danger')
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated_function


@admin_bp.route('/dashboard', methods=['GET'])
@login_required
@admin_required
def dashboard():
    """
    Dashboard administrativo com estatísticas
    Usa consultas complexas com agregação
    """
    # Estatísticas gerais
    total_usuarios = Usuario.query.count()
    total_clientes = Cliente.query.count()
    total_veiculos = db.session.query(func.count(Veiculo.id)).scalar()
    veiculos_disponiveis = Veiculo.query.filter_by(status='Disponível').count()
    veiculos_locados = Veiculo.query.filter_by(status='Locado').count()
    
    # Locações por status
    locacoes_ativas = Locacao.query.filter_by(status='Ativa').count()
    locacoes_pendentes = Locacao.query.filter_by(status='Pendente').count()
    locacoes_concluidas = Locacao.query.filter_by(status='Concluída').count()
    
    # Receita total (consulta com agregação)
    receita_prevista = db.session.query(func.sum(Locacao.valor_total_previsto))\
        .filter(Locacao.status == 'Ativa').scalar() or 0
    
    receita_recebida = db.session.query(func.sum(Pagamento.valor_pago))\
        .filter(Pagamento.status_pagamento == 'Aprovado').scalar() or 0
    
    multas_pendentes = db.session.query(func.sum(Multa.valor_multa))\
        .filter(Multa.status == 'Pendente').scalar() or 0
    
    # Monta dados para o dashboard
    stats = {
        'total_usuarios': total_usuarios,
        'total_clientes': total_clientes,
        'total_veiculos': total_veiculos,
        'veiculos_disponiveis': veiculos_disponiveis,
        'veiculos_locados': veiculos_locados,
        'locacoes_ativas': locacoes_ativas,
        'locacoes_pendentes': locacoes_pendentes,
        'locacoes_concluidas': locacoes_concluidas,
        'receita_prevista': float(receita_prevista),
        'receita_recebida': float(receita_recebida),
        'multas_pendentes': float(multas_pendentes)
    }
    
    return render_template('admin/dashboard.html', stats=stats)


@admin_bp.route('/usuarios', methods=['GET'])
@login_required
@admin_required
def listar_usuarios():
    """
    Lista todos os usuários
    """
    usuarios = Usuario.query.all()
    return render_template('admin/usuarios.html', usuarios=usuarios)


@admin_bp.route('/usuarios/criar', methods=['GET', 'POST'])
@login_required
@admin_required
def criar_usuario():
    """
    Cria novo usuário (funcionário ou admin)
    """
    if request.method == 'POST':
        try:
            nome = request.form.get('nome', '').strip()
            email = request.form.get('email', '').strip()
            password = request.form.get('password', '')
            tipo_usuario = request.form.get('tipo_usuario')
            
            # Validações
            if not all([nome, email, password, tipo_usuario]):
                flash('Todos os campos são obrigatórios.', 'danger')
                return redirect(url_for('admin.criar_usuario'))
            
            if Usuario.query.filter_by(email=email).first():
                flash('Este email já está cadastrado.', 'danger')
                return redirect(url_for('admin.criar_usuario'))
            
            # Cria usuário
            novo_usuario = Usuario(
                nome=nome,
                email=email,
                tipo_usuario=tipo_usuario
            )
            novo_usuario.set_password(password)
            db.session.add(novo_usuario)
            db.session.flush()
            
            # Se for funcionário, cria registro de funcionário
            if tipo_usuario in ['Funcionario', 'Administrador']:
                matricula = request.form.get('matricula', '').strip()
                departamento = request.form.get('departamento', '').strip()
                
                novo_funcionario = Funcionario(
                    usuario_id=novo_usuario.id,
                    matricula=matricula,
                    departamento=departamento
                )
                db.session.add(novo_funcionario)
            
            db.session.commit()
            flash('Usuário criado com sucesso!', 'success')
            return redirect(url_for('admin.listar_usuarios'))
        
        except Exception as e:
            db.session.rollback()
            flash(f'Erro ao criar usuário: {str(e)}', 'danger')
    
    return render_template('admin/criar_usuario.html')


@admin_bp.route('/usuarios/editar/<int:id>', methods=['GET', 'POST'])
@login_required
@admin_required
def editar_usuario(id):
    """
    Edita usuário existente
    """
    usuario = Usuario.query.get_or_404(id)
    
    if request.method == 'POST':
        try:
            usuario.nome = request.form.get('nome', '').strip()
            usuario.email = request.form.get('email', '').strip()
            usuario.tipo_usuario = request.form.get('tipo_usuario')
            usuario.ativo = request.form.get('ativo') == 'on'
            
            # Atualiza senha se fornecida
            new_password = request.form.get('new_password', '')
            if new_password:
                usuario.set_password(new_password)
            
            db.session.commit()
            flash('Usuário atualizado com sucesso!', 'success')
            return redirect(url_for('admin.listar_usuarios'))
        
        except Exception as e:
            db.session.rollback()
            flash(f'Erro ao atualizar usuário: {str(e)}', 'danger')
    
    return render_template('admin/editar_usuario.html', usuario=usuario)


@admin_bp.route('/relatorios/locacoes', methods=['GET'])
@login_required
@admin_required
def relatorio_locacoes():
    """
    Relatório de locações com consulta complexa usando JOIN
    Demonstra uso de JOIN em múltiplas tabelas
    """
    # Consulta complexa com JOIN em 3 tabelas
    locacoes = db.session.query(
        Locacao,
        Cliente,
        Usuario,
        Veiculo
    ).join(
        Cliente, Locacao.cliente_id == Cliente.id
    ).join(
        Usuario, Cliente.usuario_id == Usuario.id
    ).join(
        Veiculo, Locacao.veiculo_id == Veiculo.id
    ).order_by(
        Locacao.data_criacao.desc()
    ).all()
    
    return render_template('admin/relatorio_locacoes.html', locacoes=locacoes)


@admin_bp.route('/relatorios/financeiro', methods=['GET'])
@login_required
@admin_required
def relatorio_financeiro():
    """
    Relatório financeiro com consultas complexas
    Demonstra uso de SUBQUERY e agregação
    """
    # Consulta com subquery: locações com saldo pendente
    locacoes_pendentes = db.session.query(
        Locacao,
        Usuario.nome.label('cliente_nome'),
        Veiculo.modelo.label('veiculo_modelo'),
        Locacao.valor_total_previsto,
        func.coalesce(
            db.session.query(func.sum(Pagamento.valor_pago))
            .filter(and_(
                Pagamento.locacao_id == Locacao.id,
                Pagamento.status_pagamento == 'Aprovado'
            ))
            .correlate(Locacao)
            .scalar_subquery(),
            0
        ).label('total_pago')
    ).join(
        Cliente, Locacao.cliente_id == Cliente.id
    ).join(
        Usuario, Cliente.usuario_id == Usuario.id
    ).join(
        Veiculo, Locacao.veiculo_id == Veiculo.id
    ).filter(
        Locacao.status.in_(['Ativa', 'Concluída'])
    ).all()
    
    # Calcula saldo pendente
    relatorio = []
    for loc, cliente_nome, veiculo_modelo, valor_previsto, total_pago in locacoes_pendentes:
        saldo = float(valor_previsto) - float(total_pago)
        if saldo > 0:
            relatorio.append({
                'locacao': loc,
                'cliente_nome': cliente_nome,
                'veiculo_modelo': veiculo_modelo,
                'valor_previsto': float(valor_previsto),
                'total_pago': float(total_pago),
                'saldo_pendente': saldo
            })
    
    return render_template('admin/relatorio_financeiro.html', relatorio=relatorio)


@admin_bp.route('/relatorios/veiculos-populares', methods=['GET'])
@login_required
@admin_required
def relatorio_veiculos_populares():
    """
    Relatório de veículos mais locados
    Demonstra uso de GROUP BY e agregação
    """
    # Consulta com agregação
    veiculos_ranking = db.session.query(
        Veiculo,
        func.count(Locacao.id).label('total_locacoes'),
        func.sum(Locacao.valor_total_previsto).label('receita_total'),
        func.avg(Locacao.valor_total_previsto).label('receita_media')
    ).outerjoin(
        Locacao, Veiculo.id == Locacao.veiculo_id
    ).group_by(
        Veiculo.id
    ).order_by(
        func.count(Locacao.id).desc()
    ).limit(10).all()
    
    return render_template('admin/relatorio_veiculos_populares.html', 
                         veiculos_ranking=veiculos_ranking)


@admin_bp.route('/relatorios/clientes-pcd', methods=['GET'])
@login_required
@admin_required
def relatorio_clientes_pcd():
    """
    Relatório de clientes PCD e veículos adaptados
    Demonstra consulta específica para o requisito de filtro PCD
    """
    # Consulta de clientes PCD com suas locações de veículos adaptados
    clientes_pcd = db.session.query(
        Usuario.nome,
        Cliente.cpf,
        Cliente.is_pcd,
        func.count(Locacao.id).label('total_locacoes'),
        func.sum(Locacao.valor_total_previsto).label('valor_total')
    ).join(
        Cliente, Usuario.id == Cliente.usuario_id
    ).outerjoin(
        Locacao, Cliente.id == Locacao.cliente_id
    ).outerjoin(
        Veiculo, Locacao.veiculo_id == Veiculo.id
    ).filter(
        and_(
            Cliente.is_pcd == True,
            or_(Veiculo.is_adaptado == True, Veiculo.is_adaptado == None)
        )
    ).group_by(
        Usuario.nome, Cliente.cpf, Cliente.is_pcd
    ).all()
    
    return render_template('admin/relatorio_clientes_pcd.html', 
                         clientes_pcd=clientes_pcd)
