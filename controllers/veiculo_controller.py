# controllers/veiculo_controller.py
"""
Controller de Veículos
Gerencia CRUD de veículos e filtro para veículos adaptados (PCD)
"""
from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_required, current_user
from functools import wraps
from models import db
from models.veiculo_model import Veiculo, Adaptacao
from models.midia_model import VeiculoMidia
from datetime import datetime
from sqlalchemy import or_
from werkzeug.utils import secure_filename
from flask import send_from_directory, current_app, abort
import os
import uuid
from PIL import Image
from io import BytesIO

# Cria o blueprint
veiculo_bp = Blueprint('veiculo', __name__, url_prefix='/veiculos')


def staff_required(f):
    """
    Decorator para exigir permissão de funcionário/admin
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_funcionario():
            flash('Acesso restrito a funcionários.', 'danger')
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated_function


@veiculo_bp.route('/', methods=['GET'])
def listar():
    """
    Lista todos os veículos disponíveis com filtros
    Rota pública
    """
    query = Veiculo.query.filter_by(status='Disponível')
    
    # Filtro por termo de busca (marca, modelo, cor)
    termo = request.args.get('q', '').strip()
    if termo:
        query = query.filter(
            or_(
                Veiculo.marca.ilike(f'%{termo}%'),
                Veiculo.modelo.ilike(f'%{termo}%'),
                Veiculo.cor.ilike(f'%{termo}%')
            )
        )
        
    # Filtro por valor (mínimo e máximo)
    valor_min = request.args.get('valor_min')
    valor_max = request.args.get('valor_max')
    
    if valor_min:
        try:
            valor_min = float(valor_min.replace(',', '.'))
            query = query.filter(Veiculo.valor_diaria >= valor_min)
        except ValueError:
            flash('Valor mínimo inválido.', 'danger')
            
    if valor_max:
        try:
            valor_max = float(valor_max.replace(',', '.'))
            query = query.filter(Veiculo.valor_diaria <= valor_max)
        except ValueError:
            flash('Valor máximo inválido.', 'danger')
            
    veiculos = query.all()
    
    # Verifica se usuário pode gerenciar veículos
    can_manage = current_user.is_authenticated and current_user.is_funcionario()
    
    return render_template('veiculos/listar.html', 
                         veiculos=veiculos,
                         can_manage=can_manage,
                         termo=termo,
                         valor_min=valor_min,
                         valor_max=valor_max)


@veiculo_bp.route('/gerenciar', methods=['GET'])
@login_required
@staff_required
def listar_admin():
    """
    Lista todos os veículos (todos os status) para Admin/Funcionário
    """
    veiculos = Veiculo.query.all()
    return render_template('veiculos/listar_admin.html', veiculos=veiculos)


@veiculo_bp.route('/adicionar', methods=['GET', 'POST'])
@login_required
@staff_required
def adicionar():
    """
    Adiciona novo veículo
    Apenas para funcionários
    """
    if request.method == 'POST':
        try:
            # Coleta dados do formulário
            placa = request.form.get('placa', '').strip().upper()
            marca = request.form.get('marca', '').strip()
            modelo = request.form.get('modelo', '').strip()
            ano = request.form.get('ano', '').strip()
            cor = request.form.get('cor', '').strip()
            valor_diaria = request.form.get('valor_diaria', '').strip()
            quilometragem = request.form.get('quilometragem', '0').strip()
            combustivel = request.form.get('combustivel', 'Flex')
            is_adaptado = request.form.get('is_adaptado') == 'on'
            
            # Validações
            if not all([placa, marca, modelo, ano, cor, valor_diaria]):
                flash('Todos os campos obrigatórios devem ser preenchidos.', 'danger')
                return redirect(url_for('veiculo.adicionar'))
            
            # Verifica se placa já existe
            if Veiculo.query.filter_by(placa=placa).first():
                flash('Já existe um veículo com esta placa.', 'danger')
                return redirect(url_for('veiculo.adicionar'))
            
            # Converte valores numéricos
            try:
                ano = int(ano)
                valor_diaria = float(valor_diaria.replace(',', '.'))
                quilometragem = int(quilometragem)
            except ValueError:
                flash('Valores numéricos inválidos.', 'danger')
                return redirect(url_for('veiculo.adicionar'))
            
            # Validações de valores
            if ano < 1900 or ano > 2100:
                flash('Ano inválido.', 'danger')
                return redirect(url_for('veiculo.adicionar'))
            
            if valor_diaria <= 0:
                flash('Valor da diária deve ser maior que zero.', 'danger')
                return redirect(url_for('veiculo.adicionar'))
            
            if quilometragem < 0:
                flash('Quilometragem não pode ser negativa.', 'danger')
                return redirect(url_for('veiculo.adicionar'))
            
            # Cria novo veículo
            novo_veiculo = Veiculo(
                placa=placa,
                marca=marca,
                modelo=modelo,
                ano=ano,
                cor=cor,
                valor_diaria=valor_diaria,
                quilometragem=quilometragem,
                combustivel=combustivel,
                is_adaptado=is_adaptado,
                status='Disponível'
            )
            
            # Adiciona adaptações se for veículo adaptado
            if is_adaptado:
                adaptacoes_selecionadas = request.form.getlist('adaptacoes')
                for adapt_id in adaptacoes_selecionadas:
                    adaptacao = Adaptacao.query.get(adapt_id)
                    if adaptacao:
                        novo_veiculo.adaptacoes.append(adaptacao)
            
            db.session.add(novo_veiculo)
            db.session.commit()
            
            flash('Veículo cadastrado com sucesso!', 'success')
            return redirect(url_for('veiculo.listar_admin'))
            
        except Exception as e:
            db.session.rollback()
            flash(f'Erro ao cadastrar veículo: {str(e)}', 'danger')
    
    # Busca adaptações disponíveis
    adaptacoes = Adaptacao.query.all()
    return render_template('veiculos/form.html',
                         veiculo=None,
                         adaptacoes=adaptacoes,
                         action='Adicionar')


@veiculo_bp.route('/editar/<int:id>', methods=['GET', 'POST'])
@login_required
@staff_required
def editar(id):
    """
    Edita veículo existente
    Apenas para funcionários
    """
    veiculo = Veiculo.query.get_or_404(id)
    
    if request.method == 'POST':
        try:
            # Atualiza dados
            veiculo.placa = request.form.get('placa', '').strip().upper()
            veiculo.marca = request.form.get('marca', '').strip()
            veiculo.modelo = request.form.get('modelo', '').strip()
            veiculo.ano = int(request.form.get('ano', 0))
            veiculo.cor = request.form.get('cor', '').strip()
            veiculo.valor_diaria = float(request.form.get('valor_diaria', '0').replace(',', '.'))
            veiculo.quilometragem = int(request.form.get('quilometragem', 0))
            veiculo.combustivel = request.form.get('combustivel', 'Flex')
            veiculo.is_adaptado = request.form.get('is_adaptado') == 'on'
            veiculo.status = request.form.get('status', 'Disponível')
            
            # Atualiza adaptações
            veiculo.adaptacoes.clear()
            if veiculo.is_adaptado:
                adaptacoes_selecionadas = request.form.getlist('adaptacoes')
                for adapt_id in adaptacoes_selecionadas:
                    adaptacao = Adaptacao.query.get(adapt_id)
                    if adaptacao:
                        veiculo.adaptacoes.append(adaptacao)
            
            db.session.commit()
            flash('Veículo atualizado com sucesso!', 'success')
            return redirect(url_for('veiculo.listar_admin'))
            
        except Exception as e:
            db.session.rollback()
            flash(f'Erro ao atualizar veículo: {str(e)}', 'danger')
    
    adaptacoes = Adaptacao.query.all()
    return render_template('veiculos/form.html',
                         veiculo=veiculo,
                         adaptacoes=adaptacoes,
                         action='Editar')


@veiculo_bp.route('/deletar/<int:id>', methods=['POST'])
@login_required
@staff_required
def deletar(id):
    """
    Deleta veículo
    Apenas para funcionários
    """
    veiculo = Veiculo.query.get_or_404(id)
    
    try:
        # Verifica se há locações ativas
        from models.locacao_model import Locacao
        locacoes_ativas = Locacao.query.filter_by(veiculo_id=id, status='Ativa').first()
        
        if locacoes_ativas:
            flash('Não é possível deletar um veículo com locações ativas.', 'danger')
        else:
            db.session.delete(veiculo)
            db.session.commit()
            flash('Veículo removido com sucesso!', 'success')
    
    except Exception as e:
        db.session.rollback()
        flash(f'Erro ao remover veículo: {str(e)}', 'danger')
    
    return redirect(url_for('veiculo.listar_admin'))


@veiculo_bp.route('/filtrar-pcd', methods=['GET', 'POST'])
def filtrar_pcd():
    """
    Filtra veículos adaptados para PCD
    Rota pública - requisito importante do projeto
    """
    # Busca todas as adaptações disponíveis
    adaptacoes = Adaptacao.query.all()
    veiculos = []
    tipo_selecionado = None
    
    if request.method == 'POST':
        tipo_selecionado = request.form.get('tipo_deficiencia')
        
        if not tipo_selecionado:
            flash('Selecione o tipo de adaptação desejada.', 'warning')
        else:
            # Busca adaptação selecionada
            adaptacao_requerida = Adaptacao.query.filter_by(tipo_adaptacao=tipo_selecionado).first()
            
            if adaptacao_requerida:
                # Busca veículos compatíveis com a adaptação
                veiculos = adaptacao_requerida.veiculos_compativeis.filter_by(status='Disponível').all()
                
                if not veiculos:
                    flash('Nenhum veículo disponível com esta adaptação no momento.', 'info')
            else:
                flash('Tipo de adaptação não encontrado.', 'danger')
    
    return render_template('pcd/filtrar_pcd.html',
                         adaptacoes=adaptacoes,
                         veiculos=veiculos,
                         selecionado=tipo_selecionado)


@veiculo_bp.route('/detalhes/<int:id>', methods=['GET'])
def detalhes(id):
    """
    Exibe detalhes de um veículo
    Rota pública
    """
    veiculo = Veiculo.query.get_or_404(id)
    return render_template('veiculos/detalhes.html', veiculo=veiculo)

@veiculo_bp.route('/<int:veiculo_id>/upload_midia', methods=['POST'])
@login_required
@staff_required
def upload_midia(veiculo_id):
    """Rota para upload de fotos e documentos de um veículo."""
    veiculo = Veiculo.query.get_or_404(veiculo_id)
    
    if 'arquivo' not in request.files:
        flash('Nenhum arquivo selecionado.', 'danger')
        return redirect(url_for('veiculo.detalhes', id=veiculo_id))
    
    arquivo = request.files['arquivo']
    tipo_midia = request.form.get('tipo_midia') # 'foto' ou 'documento'
    
    if arquivo.filename == '':
        flash('Nenhum arquivo selecionado.', 'danger')
        return redirect(url_for('veiculo.detalhes', id=veiculo_id))
    
    if arquivo and tipo_midia in ['foto', 'documento']:
        # Validação de extensão
        # Validação de extensão
        if tipo_midia == 'foto':
            allowed_extensions = {'png', 'jpg', 'jpeg', 'gif'}
        elif tipo_midia == 'documento':
            allowed_extensions = {'pdf'}
        else:
            flash('Tipo de mídia inválido.', 'danger')
            return redirect(url_for('veiculo.detalhes', id=veiculo_id))
            
        if not allowed_file(arquivo.filename, allowed_extensions):
            flash(f'Tipo de arquivo não permitido para {tipo_midia}.', 'danger')
            return redirect(url_for('veiculo.detalhes', id=veiculo_id))
        
        # Gera nome de arquivo seguro e único
        filename = secure_filename(arquivo.filename)
        unique_filename = str(uuid.uuid4()) + os.path.splitext(filename)[1]
        
        # Define o caminho de salvamento
        upload_path = os.path.join(current_app.config['UPLOAD_FOLDER'], unique_filename)
        
        # Salva o arquivo
        if tipo_midia == 'foto':
            # REDIMENSIONAMENTO COM PILLOW
            # Abre a imagem
            img = Image.open(arquivo)
            
            # Define a largura máxima (800px) e calcula a altura proporcional
            MAX_WIDTH = 800
            if img.width > MAX_WIDTH:
                ratio = MAX_WIDTH / img.width
                new_height = int(img.height * ratio)
                # Redimensiona usando um algoritmo de alta qualidade (LANCZOS)
                img = img.resize((MAX_WIDTH, new_height), Image.Resampling.LANCZOS)
            
            # Salva a imagem redimensionada no caminho de upload
            img.save(upload_path)
        else:
            # Salva o arquivo original (documento)
            arquivo.save(upload_path)
        
        # Cria registro no banco de dados
        nova_midia = VeiculoMidia(
            veiculo_id=veiculo_id,
            caminho_arquivo=unique_filename, # Salva apenas o nome único
            tipo=tipo_midia,
            data_upload=datetime.now()
        )
        db.session.add(nova_midia)
        db.session.commit()
        
        flash(f'{tipo_midia.capitalize()} enviada com sucesso!', 'success')
        return redirect(url_for('veiculo.detalhes', id=veiculo_id))

def allowed_file(filename, allowed_extensions):
    return "." in filename and \
           filename.rsplit(".", 1)[1].lower() in allowed_extensions

@veiculo_bp.route('/<int:veiculo_id>/download_documento', methods=['GET'])
def download_documento(veiculo_id):
    """Rota para download de documentação em PDF."""
    veiculo = Veiculo.query.get_or_404(veiculo_id)
    
    # Busca o registro de mídia do tipo 'documento'
    documento = veiculo.midias.filter_by(tipo='documento').first()
    
    if not documento:
        flash('Documentação não encontrada para este veículo.', 'danger')
        return redirect(url_for('veiculo.detalhes', id=veiculo_id))
    
    # Usa send_from_directory para servir o arquivo de forma segura
    try:
        return send_from_directory(
            current_app.config['UPLOAD_FOLDER'],
            documento.caminho_arquivo,
            as_attachment=True,
            download_name=f'documentacao_{veiculo.placa}.pdf'
        )
    except FileNotFoundError:
        flash('Arquivo de documentação não encontrado no servidor.', 'danger')
        return redirect(url_for('veiculo.detalhes', id=veiculo_id))

@veiculo_bp.route('/midia/<int:midia_id>/visualizar', methods=['GET'])
def visualizar_midia(midia_id):
    """Rota para visualizar fotos de um veículo."""
    midia = VeiculoMidia.query.get_or_404(midia_id)
    
    if midia.tipo != 'foto':
        abort(404) # Apenas fotos podem ser visualizadas diretamente
        
    caminho_completo = os.path.join(current_app.config['UPLOAD_FOLDER'], midia.caminho_arquivo)
    
    if not os.path.exists(caminho_completo):
        abort(404)
        
    return send_from_directory(current_app.config['UPLOAD_FOLDER'], midia.caminho_arquivo)

@veiculo_bp.route('/buscar', methods=['GET'])
def buscar():
    """
    Busca veículos por marca, modelo ou características
    Rota pública
    """
    termo = request.args.get('q', '').strip()
    
    if termo:
        # Busca em múltiplos campos usando OR
        veiculos = Veiculo.query.filter(
            or_(
                Veiculo.marca.ilike(f'%{termo}%'),
                Veiculo.modelo.ilike(f'%{termo}%'),
                Veiculo.cor.ilike(f'%{termo}%')
            ),
            Veiculo.status == 'Disponível'
        ).all()
    else:
        veiculos = []
    
    return render_template('veiculos/buscar.html',
                         veiculos=veiculos,
                         termo=termo)
