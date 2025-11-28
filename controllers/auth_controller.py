# controllers/auth_controller.py
"""
Controller de Autenticação
Gerencia login, registro e logout de usuários
"""
from flask import Blueprint, render_template, redirect, url_for, request, flash, session
from flask_login import login_user, logout_user, login_required, current_user
from models import db
from models.user_model import Usuario, Cliente
import requests
from flask import current_app
from datetime import datetime

# Cria o blueprint
auth_bp = Blueprint('auth', __name__)




@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """
    Rota de login
    GET: Exibe formulário de login
    POST: Processa login do usuário
    """
    # Se já estiver autenticado, redireciona
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
    
    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        remember = True if request.form.get('remember') else False
        
        # Validação de campos vazios
        if not email or not password:
            flash('Email e senha são obrigatórios.', 'danger')
            return redirect(url_for('auth.login'))
        
        # Busca usuário no banco
        user = Usuario.query.filter_by(email=email, ativo=True).first()
        
        # Verifica credenciais
        if user and user.check_password(password):
            # Faz login
            login_user(user, remember=remember)
            session.permanent = remember
            
            flash(f'Bem-vindo(a), {user.nome}!', 'success')
            
            # Redireciona baseado no tipo de usuário
            next_page = request.args.get('next')
            if next_page:
                return redirect(next_page)
            elif user.is_admin():
                return redirect(url_for('admin.dashboard'))
            elif user.is_funcionario():
                return redirect(url_for('locacao.listar_todas'))
            else:
                return redirect(url_for("main.index"))
        else:
            flash('Email ou senha inválidos.', 'danger')
    
    return render_template('auth/login.html')




@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    """
    Rota de registro
    GET: Exibe formulário de cadastro
    POST: Processa cadastro de novo cliente
    """
    # Se já estiver autenticado, redireciona
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
    
    if request.method == 'POST':
        # Coleta dados do formulário
        nome = request.form.get('nome', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        password_confirm = request.form.get('password_confirm', '')
        cpf = request.form.get('cpf', '').strip()
        telefone = request.form.get('telefone', '').strip()
        is_pcd = request.form.get('is_pcd') == 'on'
        
        # Validação de campos obrigatórios
        if not all([nome, email, password, cpf]):
            flash('Todos os campos obrigatórios devem ser preenchidos.', 'danger')
            return redirect(url_for('auth.register'))
        
        # Validação de confirmação de senha
        if password != password_confirm:
            flash('As senhas não coincidem.', 'danger')
            return redirect(url_for('auth.register'))
        
        # Validação de tamanho da senha
        if len(password) < 6:
            flash('A senha deve ter no mínimo 6 caracteres.', 'danger')
            return redirect(url_for('auth.register'))
        
        # Verifica se email já existe
        if Usuario.query.filter_by(email=email).first():
            flash('Este email já está cadastrado.', 'danger')
            return redirect(url_for('auth.register'))
        
        # Verifica se CPF já existe
        if Cliente.query.filter_by(cpf=cpf).first():
            flash('Este CPF já está cadastrado.', 'danger')
            return redirect(url_for('auth.register'))
        
        try:
            # Cria o usuário
            new_user = Usuario(
                nome=nome,
                email=email,
                tipo_usuario='Cliente'
            )
            new_user.set_password(password)
            db.session.add(new_user)
            db.session.flush()
            
            # Cria o cliente
            new_client = Cliente(
                usuario_id=new_user.id,
                cpf=cpf,
                telefone=telefone,
                is_pcd=is_pcd
            )
            db.session.add(new_client)
            db.session.commit()
            
            flash('Cadastro realizado com sucesso! Faça login para continuar.', 'success')
            return redirect(url_for('auth.login'))
            
        except Exception as e:
            db.session.rollback()
            flash(f'Erro ao cadastrar: {str(e)}', 'danger')
    
    return render_template('auth/register.html')


@auth_bp.route('/logout')
@login_required
def logout():
    """
    Rota de logout
    Encerra a sessão do usuário
    """
    logout_user()
    session.clear()
    flash('Sessão encerrada com sucesso.', 'info')
    return redirect(url_for('main.index'))


@auth_bp.route('/esqueci-senha', methods=['GET', 'POST'])
def esqueci_senha():
    """
    Rota de recuperação de senha
    Funcionalidade de "Lembrar senha"
    """
    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        
        if not email:
            flash('Por favor, informe seu email.', 'danger')
            return redirect(url_for('auth.esqueci_senha'))
        
        # Busca usuário
        user = Usuario.query.filter_by(email=email).first()
        
        if user:
            # Em produção, enviaria email com link de recuperação
            # Para fins acadêmicos, apenas mostra mensagem
            flash('Instruções de recuperação de senha foram enviadas para seu email.', 'info')
        else:
            # Não revela se o email existe ou não (segurança)
            flash('Se o email estiver cadastrado, você receberá instruções de recuperação.', 'info')
        
        return redirect(url_for('auth.login'))
    
    return render_template('auth/esqueci_senha.html')
