from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required
from app import db
from app.models.parametro import Parametro
from app.models.usuario   import Usuario
from app.models.cliente   import Cliente

admin_bp = Blueprint('admin', __name__)

@admin_bp.route('/')
@login_required
def index():
    parametros = Parametro.query.all()
    usuarios   = Usuario.query.all()
    return render_template('admin/index.html', parametros=parametros, usuarios=usuarios)

@admin_bp.route('/parametros/editar', methods=['POST'])
@login_required
def editar_parametros():
    for key, val in request.form.items():
        if key.startswith('param_'):
            nombre = key[6:]
            p = Parametro.query.filter_by(nombre=nombre).first()
            if p:
                p.valor = float(val)
    db.session.commit()
    flash('Parámetros actualizados correctamente.', 'success')
    return redirect(url_for('admin.index'))

@admin_bp.route('/usuarios/nuevo', methods=['POST'])
@login_required
def nuevo_usuario():
    nombre   = request.form['nombre'].strip()
    email    = request.form['email'].strip()
    password = request.form['password']
    rol      = request.form.get('rol', 'admin')

    if Usuario.query.filter_by(email=email).first():
        flash('Ya existe un usuario con ese correo.', 'danger')
        return redirect(url_for('admin.index'))

    u = Usuario(nombre=nombre, email=email, rol=rol)
    u.set_password(password)
    db.session.add(u)
    db.session.commit()
    flash(f'Usuario {nombre} creado.', 'success')
    return redirect(url_for('admin.index'))

@admin_bp.route('/usuarios/<int:id>/eliminar', methods=['POST'])
@login_required
def eliminar_usuario(id):
    u = Usuario.query.get_or_404(id)
    u.activo = False
    db.session.commit()
    flash('Usuario desactivado.', 'info')
    return redirect(url_for('admin.index'))

@admin_bp.route('/clientes')
@login_required
def clientes():
    lista = Cliente.query.order_by(Cliente.nombre).all()
    return render_template('admin/clientes.html', clientes=lista)

@admin_bp.route('/clientes/editar/<int:id>', methods=['GET', 'POST'])
@login_required
def editar_cliente(id):
    c = Cliente.query.get_or_404(id)
    if request.method == 'POST':
        c.nombre   = request.form['nombre'].strip()
        c.empresa  = request.form.get('empresa', '').strip()
        c.email    = request.form.get('email', '').strip()
        c.telefono = request.form.get('telefono', '').strip()
        c.rfc      = request.form.get('rfc', '').strip()
        db.session.commit()
        flash('Cliente actualizado.', 'success')
        return redirect(url_for('admin.clientes'))
    return render_template('admin/form_cliente.html', cliente=c)
