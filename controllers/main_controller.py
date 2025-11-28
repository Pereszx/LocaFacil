from flask import Blueprint, render_template, request, flash, redirect, url_for
from flask_login import login_required, current_user
from models.veiculo_model import Veiculo

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def index():
    # Seleciona 4 veículos em destaque (simulação)
    veiculos_destaque = Veiculo.query.filter_by(status='Disponível').limit(4).all()
    return render_template('index.html', veiculos_destaque=veiculos_destaque)

@main_bp.route('/dashboard')
@login_required
def dashboard():
    if current_user.is_admin():
        return render_template('admin/dashboard.html')
    elif current_user.is_funcionario():
        return render_template('funcionario/dashboard.html')
    else:
        return render_template('cliente/dashboard.html')

@main_bp.route('/sobre')
def sobre():
    return render_template('sobre.html')

@main_bp.route('/contato', methods=['GET', 'POST'])
def contato():
    if request.method == 'POST':
        # Simulação de envio de e-mail
        nome = request.form.get('nome')
        email = request.form.get('email')
        assunto = request.form.get('assunto')
        mensagem = request.form.get('mensagem')
        
        # O e-mail de destino é fixo, conforme solicitado
        email_destino = 'kauaperessudre13@gmail.com'
        
        # Em um ambiente real, aqui seria a lógica de envio de e-mail (ex: com Flask-Mail)
        # Como estamos em um ambiente simulado, apenas exibiremos uma mensagem de sucesso.
        
        print(f"--- SIMULAÇÃO DE ENVIO DE E-MAIL ---")
        print(f"De: {nome} <{email}>")
        print(f"Para: {email_destino}")
        print(f"Assunto: [CONTATO LOCAFÁCIL] {assunto}")
        print(f"Mensagem: {mensagem}")
        print(f"------------------------------------")
        
        flash('Mensagem enviada com sucesso! Entraremos em contato em breve.', 'success')
        return redirect(url_for('main.contato'))
        
    return render_template('contato.html')
