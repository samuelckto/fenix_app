from flask import Blueprint, jsonify, request
from flask_login import login_required
from app.models.producto  import Producto
from app.models.cliente   import Cliente
from app.models.parametro import Parametro

api_bp = Blueprint('api', __name__)

@api_bp.route('/productos/buscar')
@login_required
def buscar_productos():
    q = request.args.get('q', '').strip()
    # Si no hay busqueda, devuelve todos (hasta 30)
    query = Producto.query.filter(Producto.activo == True)
    if q:
        query = query.filter(Producto.nombre.ilike(f'%{q}%'))
    productos = query.order_by(Producto.categoria, Producto.nombre).limit(30).all()
    return jsonify([p.to_dict() for p in productos])

@api_bp.route('/productos/<int:id>')
@login_required
def get_producto(id):
    p = Producto.query.get_or_404(id)
    return jsonify(p.to_dict())

@api_bp.route('/clientes/buscar')
@login_required
def buscar_clientes():
    q = request.args.get('q', '')
    clientes = Cliente.query.filter(
        Cliente.nombre.ilike(f'%{q}%') |
        Cliente.empresa.ilike(f'%{q}%')
    ).limit(10).all()
    return jsonify([c.to_dict() for c in clientes])

@api_bp.route('/parametros')
@login_required
def get_parametros():
    params = Parametro.query.all()
    return jsonify({p.nombre: float(p.valor) for p in params})
