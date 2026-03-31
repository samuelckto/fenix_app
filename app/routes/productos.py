from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from app import db
from app.models.producto import Producto
import pandas as pd
import io

productos_bp = Blueprint('productos', __name__)

@productos_bp.route('/')
@login_required
def index():
    q        = request.args.get('q', '')
    categoria = request.args.get('categoria', '')
    
    query = Producto.query.filter_by(activo=True)
    if q:
        query = query.filter(Producto.nombre.ilike(f'%{q}%'))
    if categoria:
        query = query.filter_by(categoria=categoria)
    
    productos   = query.order_by(Producto.categoria, Producto.nombre).all()
    categorias  = db.session.query(Producto.categoria).filter_by(activo=True)\
                    .distinct().order_by(Producto.categoria).all()
    categorias  = [c[0] for c in categorias]

    return render_template('productos/index.html',
        productos=productos, categorias=categorias,
        q=q, categoria=categoria)

@productos_bp.route('/nuevo', methods=['GET', 'POST'])
@login_required
def nuevo():
    if request.method == 'POST':
        producto = Producto(
            nombre      = request.form['nombre'].strip(),
            categoria   = request.form['categoria'].strip(),
            unidad      = request.form['unidad'].strip(),
            precio_base = float(request.form['precio_base']),
            descripcion = request.form.get('descripcion', '').strip(),
        )
        db.session.add(producto)
        db.session.commit()
        flash('Producto creado correctamente.', 'success')
        return redirect(url_for('productos.index'))
    
    categorias = db.session.query(Producto.categoria)\
                   .filter_by(activo=True).distinct().all()
    categorias = [c[0] for c in categorias]
    return render_template('productos/form.html', producto=None, categorias=categorias)

@productos_bp.route('/editar/<int:id>', methods=['GET', 'POST'])
@login_required
def editar(id):
    producto = Producto.query.get_or_404(id)
    
    if request.method == 'POST':
        # Password verified via JS before submit
        producto.nombre      = request.form['nombre'].strip()
        producto.categoria   = request.form['categoria'].strip()
        producto.unidad      = request.form['unidad'].strip()
        producto.precio_base = float(request.form['precio_base'])
        producto.descripcion = request.form.get('descripcion', '').strip()
        db.session.commit()
        flash('Producto actualizado.', 'success')
        return redirect(url_for('productos.index'))
    
    categorias = db.session.query(Producto.categoria)\
                   .filter_by(activo=True).distinct().all()
    categorias = [c[0] for c in categorias]
    return render_template('productos/form.html', producto=producto, categorias=categorias)

@productos_bp.route('/eliminar/<int:id>', methods=['POST'])
@login_required
def eliminar(id):
    producto = Producto.query.get_or_404(id)
    producto.activo = False   # soft delete
    db.session.commit()
    flash('Producto eliminado.', 'info')
    return redirect(url_for('productos.index'))

@productos_bp.route('/importar', methods=['POST'])
@login_required
def importar():
    archivo = request.files.get('archivo')
    if not archivo:
        flash('Selecciona un archivo.', 'warning')
        return redirect(url_for('productos.index'))
    
    try:
        if archivo.filename.endswith('.csv'):
            df = pd.read_csv(io.BytesIO(archivo.read()))
        else:
            df = pd.read_excel(io.BytesIO(archivo.read()))
        
        # Normalize columns
        df.columns = [c.lower().strip().replace(' ', '_') for c in df.columns]
        required = {'nombre', 'categoria', 'unidad', 'precio_base'}
        if not required.issubset(set(df.columns)):
            flash(f'El archivo debe tener columnas: {", ".join(required)}', 'danger')
            return redirect(url_for('productos.index'))
        
        count = 0
        for _, row in df.iterrows():
            p = Producto(
                nombre      = str(row['nombre']).strip(),
                categoria   = str(row['categoria']).strip(),
                unidad      = str(row['unidad']).strip(),
                precio_base = float(row['precio_base']),
                descripcion = str(row.get('descripcion', '')).strip(),
            )
            db.session.add(p)
            count += 1
        
        db.session.commit()
        flash(f'{count} productos importados exitosamente.', 'success')
    except Exception as e:
        flash(f'Error al importar: {str(e)}', 'danger')
    
    return redirect(url_for('productos.index'))
