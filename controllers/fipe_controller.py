# controllers/fipe_controller.py
"""
Controller para integração com a API FIPE e página de consulta restrita.
"""
import requests
from flask import Blueprint, render_template, redirect, url_for, flash, jsonify, request
from flask_login import login_required, current_user

# URL base da API FIPE (usando a API pública da parallelum.com.br)
FIPE_API_BASE_URL = "https://fipe.parallelum.com.br/api/v2"
# A chave API foi removida para usar o acesso público.
FIPE_API_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1c2VySWQiOiI5YTNjM2MxMS1lMDQ0LTQ5NmItOGM2ZS05YmI1ZmQ0NDYzNTYiLCJlbWFpbCI6ImthdWFwZXJlc3N1ZHJlMTNAZ21haWwuY29tIiwiaWF0IjoxNzY0MzU3ODQwfQ.aHrab0OjH0_OumW-nGf38GqOcHEbrHR08qeXF3_sdog" 

fipe_bp = Blueprint('fipe', __name__, url_prefix='/fipe' )

def get_fipe_data(endpoint):
    """Função auxiliar para fazer requisições à API FIPE (acesso público)."""
    url = f"{FIPE_API_BASE_URL}/{endpoint}"
    
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Erro ao acessar a API FIPE ({url}): {e}")
        # Retorna uma estrutura de erro para ser tratada pelos endpoints
        return {'error': f'Erro ao acessar a API FIPE. Tente novamente mais tarde. Detalhes: {e}'}

@fipe_bp.route('/consulta', methods=['GET'])
@login_required
def consulta():
    """
    Página de consulta FIPE.
    Restrita a usuários com perfil Admin ou Funcionário.
    """
    if not (current_user.is_admin() or current_user.is_funcionario()):
        flash('Acesso restrito a Administradores e Funcionários.', 'danger')
        return redirect(url_for('main.index'))
    
    # Tipos de veículos que a API suporta (cars, motorcycles, trucks)
    tipos_veiculos = [
        {'id': 'cars', 'nome': 'Carros'},
        {'id': 'motorcycles', 'nome': 'Motos'},
        {'id': 'trucks', 'nome': 'Caminhões'}
    ]
    
    return render_template('fipe/consulta.html', tipos_veiculos=tipos_veiculos)

@fipe_bp.route('/marcas/<tipo_veiculo>', methods=['GET'])
@login_required
def get_marcas(tipo_veiculo):
    """Endpoint para buscar marcas de um tipo de veículo."""
    if not (current_user.is_admin() or current_user.is_funcionario()):
        return jsonify({'error': 'Acesso negado'}), 403
    
    # Endpoint: /{vehicleType}/brands
    marcas = get_fipe_data(f"{tipo_veiculo}/brands")
    
    if 'error' in marcas:
        return jsonify(marcas), 500
    
    # A API retorna uma lista de objetos com 'code' e 'name'.
    # O front-end espera 'id' e 'name'. Vou mapear 'code' para 'id'.
    marcas_formatadas = [{'id': item['code'], 'name': item['name']} for item in marcas]
    
    return jsonify(marcas_formatadas)

@fipe_bp.route('/modelos/<tipo_veiculo>/<id_marca>', methods=['GET'])
@login_required
def get_modelos(tipo_veiculo, id_marca):
    """Endpoint para buscar modelos de uma marca."""
    if not (current_user.is_admin() or current_user.is_funcionario()):
        return jsonify({'error': 'Acesso negado'}), 403
    
    # Endpoint: /{vehicleType}/brands/{brandId}/models
    modelos_data = get_fipe_data(f"{tipo_veiculo}/brands/{id_marca}/models")
    
    if 'error' in modelos_data:
        return jsonify(modelos_data), 500
    
    # A API retorna um objeto com a chave 'models'
    modelos = modelos_data.get('models', [])
    
    # O front-end espera 'id_modelo' e 'name'. Vou mapear 'code' para 'id_modelo'.
    modelos_formatados = [{'id_modelo': item['code'], 'name': item['name']} for item in modelos]
    
    return jsonify(modelos_formatados)

@fipe_bp.route('/anos/<tipo_veiculo>/<id_marca>/<id_modelo>', methods=['GET'])
@login_required
def get_anos(tipo_veiculo, id_marca, id_modelo):
    """Endpoint para buscar anos/combustíveis de um modelo."""
    if not (current_user.is_admin() or current_user.is_funcionario()):
        return jsonify({'error': 'Acesso negado'}), 403
    
    # Endpoint: /{vehicleType}/brands/{brandId}/models/{modelId}/years
    anos = get_fipe_data(f"{tipo_veiculo}/brands/{id_marca}/models/{id_modelo}/years")
    
    if 'error' in anos:
        return jsonify(anos), 500
    
    # O front-end espera 'id' e 'name'. Vou mapear 'code' para 'id'.
    # O código do ano (code) é o que a API anterior chamava de id_modelo_ano (ex: 2022-3)
    anos_formatados = [{'id': item['code'], 'name': item['name']} for item in anos]
    
    return jsonify(anos_formatados)

@fipe_bp.route('/valor/<tipo_veiculo>/<id_marca>/<id_modelo>/<id_modelo_ano>', methods=['GET'])
@login_required
def get_valor(tipo_veiculo, id_marca, id_modelo, id_modelo_ano):
    """Endpoint para buscar o valor FIPE de um veículo específico."""
    if not (current_user.is_admin() or current_user.is_funcionario()):
        return jsonify({'error': 'Acesso negado'}), 403
    
    # Endpoint: /{vehicleType}/brands/{brandId}/models/{modelId}/years/{yearId}
    valor = get_fipe_data(f"{tipo_veiculo}/brands/{id_marca}/models/{id_modelo}/years/{id_modelo_ano}")
    
    if 'error' in valor:
        return jsonify(valor), 500
    
    # A API retorna um objeto com as informações.
    # Vou mapear para o formato que o front-end espera.
    valor_formatado = {
        'marca': valor.get('brand'),
        'modelo': valor.get('model'),
        'ano': valor.get('modelYear'),
        'combustivel': valor.get('fuel'),
        'fipe_codigo': valor.get('codeFipe'),
        'preco': valor.get('price'),
        'mes_referencia': valor.get('referenceMonth')
    }
    
    return jsonify(valor_formatado)
