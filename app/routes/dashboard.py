from flask import Blueprint, render_template
from flask_login import login_required
from app.models.cotizacion import Cotizacion
from app.models.producto   import Producto
from app.models.cliente    import Cliente
from app.models.parametro  import Parametro
from app import db
from sqlalchemy import func
from datetime import datetime, timedelta

dashboard_bp = Blueprint('dashboard', __name__)

@dashboard_bp.route('/dashboard')
@login_required
def index():
    # Stats
    total_cotizaciones = Cotizacion.query.count()
    total_productos    = Producto.query.filter_by(activo=True).count()
    total_clientes     = Cliente.query.count()

    # Revenue last 30 days
    hace_30 = datetime.utcnow() - timedelta(days=30)
    ingresos = db.session.query(func.sum(Cotizacion.total))\
        .filter(Cotizacion.created_at >= hace_30).scalar() or 0

    # Recent quotations
    recientes = Cotizacion.query.order_by(Cotizacion.created_at.desc()).limit(8).all()

    # Estado counts
    estados = db.session.query(Cotizacion.estado, func.count(Cotizacion.id))\
        .group_by(Cotizacion.estado).all()
    estados_dict = {e: c for e, c in estados}

    # Monthly totals (last 6 months) for chart
    meses = []
    for i in range(5, -1, -1):
        inicio = datetime.utcnow().replace(day=1) - timedelta(days=30*i)
        fin    = (inicio + timedelta(days=32)).replace(day=1)
        total_mes = db.session.query(func.sum(Cotizacion.total))\
            .filter(Cotizacion.created_at >= inicio, Cotizacion.created_at < fin)\
            .scalar() or 0
        meses.append({'mes': inicio.strftime('%b'), 'total': float(total_mes)})

    return render_template('dashboard.html',
        total_cotizaciones=total_cotizaciones,
        total_productos=total_productos,
        total_clientes=total_clientes,
        ingresos=float(ingresos),
        recientes=recientes,
        estados_dict=estados_dict,
        meses=meses,
    )
