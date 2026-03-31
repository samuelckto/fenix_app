from flask import (Blueprint, render_template, request, redirect,
                   url_for, flash, jsonify, send_file)
from flask_login import login_required, current_user
from app import db
from app.models.cotizacion import Cotizacion, DetalleCotizacion, generar_folio
from app.models.cliente    import Cliente
from app.models.producto   import Producto
from app.models.parametro  import Parametro
from app.services.pdf_service   import generar_pdf
from app.services.email_service import enviar_cotizacion
import io, copy

cotizaciones_bp = Blueprint('cotizaciones', __name__)

def _get_params():
    return {
        'iva':        Parametro.get('IVA', 0.16),
        'indirectos': Parametro.get('indirectos', 0.10),
        'utilidad':   Parametro.get('utilidad', 0.20),
    }

@cotizaciones_bp.route('/')
@login_required
def index():
    estado = request.args.get('estado', '')
    q      = request.args.get('q', '')
    query  = Cotizacion.query.join(Cliente)
    if estado:
        query = query.filter(Cotizacion.estado == estado)
    if q:
        query = query.filter(Cliente.nombre.ilike(f'%{q}%') |
                             Cotizacion.folio.ilike(f'%{q}%'))
    cotizaciones = query.order_by(Cotizacion.created_at.desc()).all()
    return render_template('cotizaciones/index.html',
        cotizaciones=cotizaciones, estado=estado, q=q)

@cotizaciones_bp.route('/nueva', methods=['GET', 'POST'])
@login_required
def nueva():
    if request.method == 'POST':
        # --- Cliente: buscar o crear ---
        cliente_id = request.form.get('cliente_id')
        if not cliente_id or cliente_id == 'nuevo':
            cliente = Cliente(
                nombre   = request.form['cliente_nombre'].strip(),
                empresa  = request.form.get('cliente_empresa', '').strip(),
                email    = request.form.get('cliente_email', '').strip(),
                telefono = request.form.get('cliente_telefono', '').strip(),
                rfc      = request.form.get('cliente_rfc', '').strip(),
            )
            db.session.add(cliente)
            db.session.flush()
        else:
            cliente = Cliente.query.get_or_404(int(cliente_id))

        params = _get_params()
        cot = Cotizacion(
            folio      = generar_folio(),
            cliente_id = cliente.id,
            estado     = 'borrador',
            notas      = request.form.get('notas', '').strip(),
            creado_por = current_user.id,
        )
        db.session.add(cot)
        db.session.flush()

        # --- Detalles ---
        productos_ids   = request.form.getlist('producto_id[]')
        cantidades      = request.form.getlist('cantidad[]')
        precios         = request.form.getlist('precio_base[]')

        for pid, qty, precio in zip(productos_ids, cantidades, precios):
            if not pid or not qty:
                continue
            qty    = float(qty)
            precio = float(precio)
            d = DetalleCotizacion(
                cotizacion_id = cot.id,
                producto_id   = int(pid),
                cantidad      = qty,
                precio_base   = precio,
                importe_base  = qty * precio,
            )
            db.session.add(d)

        db.session.flush()
        db.session.refresh(cot)
        cot.calcular_totales(params['iva'])
        db.session.commit()

        flash(f'Cotización {cot.folio} creada exitosamente.', 'success')
        return redirect(url_for('cotizaciones.ver', id=cot.id))

    clientes   = Cliente.query.order_by(Cliente.nombre).all()
    productos  = Producto.query.filter_by(activo=True).order_by(Producto.nombre).all()
    params     = _get_params()
    return render_template('cotizaciones/form.html',
        cotizacion=None, clientes=clientes, productos=productos, params=params)

@cotizaciones_bp.route('/<int:id>')
@login_required
def ver(id):
    cot    = Cotizacion.query.get_or_404(id)
    params = _get_params()
    detalles = [d.to_dict(params['iva']) for d in cot.detalles]
    return render_template('cotizaciones/ver.html',
        cot=cot, params=params, detalles=detalles)

@cotizaciones_bp.route('/<int:id>/editar', methods=['GET', 'POST'])
@login_required
def editar(id):
    cot    = Cotizacion.query.get_or_404(id)
    params = _get_params()

    if request.method == 'POST':
        cot.notas  = request.form.get('notas', '').strip()
        cot.estado = request.form.get('estado', cot.estado)

        # Delete old details
        for d in cot.detalles:
            db.session.delete(d)
        db.session.flush()

        productos_ids = request.form.getlist('producto_id[]')
        cantidades    = request.form.getlist('cantidad[]')
        precios       = request.form.getlist('precio_base[]')

        for pid, qty, precio in zip(productos_ids, cantidades, precios):
            if not pid or not qty:
                continue
            qty    = float(qty)
            precio = float(precio)
            d = DetalleCotizacion(
                cotizacion_id = cot.id,
                producto_id   = int(pid),
                cantidad      = qty,
                precio_base   = precio,
                importe_base  = qty * precio,
            )
            db.session.add(d)

        db.session.flush()
        db.session.refresh(cot)
        cot.calcular_totales(params['iva'])
        db.session.commit()
        flash('Cotización actualizada.', 'success')
        return redirect(url_for('cotizaciones.ver', id=cot.id))

    clientes  = Cliente.query.order_by(Cliente.nombre).all()
    productos = Producto.query.filter_by(activo=True).order_by(Producto.nombre).all()
    return render_template('cotizaciones/form.html',
        cotizacion=cot, clientes=clientes, productos=productos, params=params)

@cotizaciones_bp.route('/<int:id>/eliminar', methods=['POST'])
@login_required
def eliminar(id):
    cot = Cotizacion.query.get_or_404(id)
    db.session.delete(cot)
    db.session.commit()
    flash('Cotización eliminada.', 'info')
    return redirect(url_for('cotizaciones.index'))

@cotizaciones_bp.route('/<int:id>/duplicar', methods=['POST'])
@login_required
def duplicar(id):
    original = Cotizacion.query.get_or_404(id)
    params   = _get_params()

    nueva = Cotizacion(
        folio      = generar_folio(),
        cliente_id = original.cliente_id,
        estado     = 'borrador',
        notas      = original.notas,
        creado_por = current_user.id,
    )
    db.session.add(nueva)
    db.session.flush()

    for d in original.detalles:
        db.session.add(DetalleCotizacion(
            cotizacion_id = nueva.id,
            producto_id   = d.producto_id,
            cantidad      = d.cantidad,
            precio_base   = d.precio_base,
            importe_base  = d.importe_base,
        ))

    db.session.flush()
    db.session.refresh(nueva)
    nueva.calcular_totales(params['iva'])
    db.session.commit()
    flash(f'Cotización duplicada como {nueva.folio}.', 'success')
    return redirect(url_for('cotizaciones.ver', id=nueva.id))

@cotizaciones_bp.route('/<int:id>/pdf')
@login_required
def pdf(id):
    cot    = Cotizacion.query.get_or_404(id)
    params = _get_params()
    buf    = generar_pdf(cot, params)
    return send_file(
        io.BytesIO(buf),
        mimetype='application/pdf',
        as_attachment=True,
        download_name=f'{cot.folio}.pdf'
    )

@cotizaciones_bp.route('/<int:id>/pdf-preview')
@login_required
def pdf_preview(id):
    cot    = Cotizacion.query.get_or_404(id)
    params = _get_params()
    buf    = generar_pdf(cot, params)
    return send_file(
        io.BytesIO(buf),
        mimetype='application/pdf'
    )

@cotizaciones_bp.route('/<int:id>/enviar', methods=['POST'])
@login_required
def enviar(id):
    cot    = Cotizacion.query.get_or_404(id)
    email  = request.form.get('email') or cot.cliente.email
    if not email:
        flash('El cliente no tiene correo registrado.', 'warning')
        return redirect(url_for('cotizaciones.ver', id=id))
    params = _get_params()
    buf    = generar_pdf(cot, params)
    try:
        enviar_cotizacion(email, cot, buf)
        cot.estado = 'enviada'
        db.session.commit()
        flash(f'Cotización enviada a {email}.', 'success')
    except Exception as e:
        flash(f'Error al enviar: {str(e)}', 'danger')
    return redirect(url_for('cotizaciones.ver', id=id))

@cotizaciones_bp.route('/<int:id>/estado', methods=['POST'])
@login_required
def cambiar_estado(id):
    cot    = Cotizacion.query.get_or_404(id)
    estado = request.form.get('estado')
    if estado in ('borrador', 'enviada', 'aceptada', 'rechazada'):
        cot.estado = estado
        db.session.commit()
    return redirect(url_for('cotizaciones.ver', id=id))
