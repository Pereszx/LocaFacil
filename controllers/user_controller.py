from flask import Blueprint, render_template, redirect, url_for
from flask_login import login_required, current_user

user_bp = Blueprint('user', __name__)

@user_bp.route('/perfil')
@login_required
def perfil():
    if current_user.is_cliente():
        # Lógica para perfil de cliente
        return render_template('user/perfil_cliente.html')
    elif current_user.is_funcionario():
        # Lógica para perfil de funcionário
        return render_template('user/perfil_funcionario.html')
    elif current_user.is_admin():
        # Lógica para perfil de administrador
        return render_template('user/perfil_admin.html')
    else:
        return redirect(url_for('main.index'))
