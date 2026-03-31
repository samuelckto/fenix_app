"""
PDF Service — Grupo Fénix
Genera cotizaciones en PDF con espaciado correcto y sin empalmes.
"""
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle,
    Paragraph, Spacer, HRFlowable, Image
)
from reportlab.lib.enums import TA_CENTER, TA_RIGHT, TA_LEFT
import io, os

# ── Colores de marca ──────────────────────────────
AZUL       = colors.HexColor('#1B2A6B')
AZUL_MID   = colors.HexColor('#2D42A0')
AZUL_LIGHT = colors.HexColor('#E8EBF7')
GRIS       = colors.HexColor('#6B7280')
GRIS_CLARO = colors.HexColor('#F9FAFB')
GRIS_BORDE = colors.HexColor('#E2E8F0')
BLANCO     = colors.white
NEGRO      = colors.HexColor('#1F2937')

PAGE_W, PAGE_H = letter
MARGIN_H  = 1.6 * cm
MARGIN_V  = 1.8 * cm
CONTENT_W = PAGE_W - 2 * MARGIN_H

LOGO_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    'static', 'img', 'logo.png'
)

def fmt(val):
    return "$" + f"{float(val):,.2f}"

def _p(text, style):
    return Paragraph(str(text) if text else " ", style)

def _s(name, **kw):
    return ParagraphStyle(name, **kw)


def generar_pdf(cotizacion, params):
    buf      = io.BytesIO()
    iva_rate = float(params.get('iva', 0.16))

    doc = SimpleDocTemplate(
        buf,
        pagesize=letter,
        leftMargin=MARGIN_H,
        rightMargin=MARGIN_H,
        topMargin=MARGIN_V,
        bottomMargin=2 * cm,
        title=f"Cotizacion {cotizacion.folio}",
        author="Grupo Fenix",
    )

    story = []

    # 1 — ENCABEZADO
    story.append(_header(cotizacion))
    story.append(Spacer(1, 8))
    story.append(HRFlowable(width=CONTENT_W, thickness=2, color=AZUL,
                             spaceAfter=10, spaceBefore=0))

    # 2 — DATOS CLIENTE
    story.append(_cliente(cotizacion))
    story.append(Spacer(1, 16))

    # 3 — PRODUCTOS
    story.append(_productos(cotizacion, iva_rate))
    story.append(Spacer(1, 14))

    # 4 — TOTALES
    story.append(_totales(cotizacion, iva_rate))

    # 5 — NOTAS
    if cotizacion.notas and cotizacion.notas.strip():
        story.append(Spacer(1, 14))
        story.append(_notas(cotizacion.notas))

    # 6 — FOOTER
    story.append(Spacer(1, 24))
    story.append(_footer())

    doc.build(story)
    return buf.getvalue()


# ─────────────────────────────────────────────────
def _header(cot):
    # Logo
    if os.path.exists(LOGO_PATH):
        logo = Image(LOGO_PATH, width=3.0*cm, height=1.9*cm, kind='proportional')
    else:
        logo = _p("FENIX", _s('Lx', fontName='Helvetica-Bold', fontSize=18, textColor=AZUL))

    # Centro: nombre empresa
    nom_s   = _s('HN', fontName='Helvetica-Bold', fontSize=18, textColor=AZUL, leading=22)
    sub_s   = _s('HS', fontName='Helvetica', fontSize=8, textColor=GRIS, leading=11)
    empresa = [
        _p("GRUPO FENIX", nom_s),
        _p("INGENIERIA, PROYECTOS Y CONSTRUCCIONES", sub_s),
        Spacer(1, 4),
        _p("Ing. Juan Miguel V. Elizondo  (844) 122 40 14", sub_s),
        _p("Ing. Jose Luis Farias           (844) 110 05 24", sub_s),
        _p("ventasipcfenix@outlook.com  |  ipcfenix@gmail.com  |  (844) 122 40 14", sub_s),
    ]

    # Derecha: folio / fecha / estado
    estado_col = {
        'borrador':  GRIS,
        'enviada':   AZUL_MID,
        'aceptada':  colors.HexColor('#059669'),
        'rechazada': colors.HexColor('#DC2626'),
    }.get(cot.estado, GRIS)

    r_tit = _s('RTit', fontName='Helvetica-Bold', fontSize=15, textColor=AZUL,
               alignment=TA_RIGHT, leading=19)
    r_med = _s('RMed', fontName='Helvetica', fontSize=8.5, textColor=NEGRO,
               alignment=TA_RIGHT, leading=12)
    r_sml = _s('RSml', fontName='Helvetica', fontSize=8, textColor=GRIS,
               alignment=TA_RIGHT, leading=11)
    r_est = _s('REst', fontName='Helvetica-Bold', fontSize=8, textColor=estado_col,
               alignment=TA_RIGHT, leading=11)

    folio = [
        _p("COTIZACION", r_tit),
        Spacer(1, 4),
        _p(f"<b>Folio:</b>  {cot.folio}", r_med),
        _p(f"<b>Fecha:</b>  {cot.created_at.strftime('%d/%m/%Y')}", r_sml),
        _p(f"<b>Estado:</b>  {cot.estado.upper()}", r_est),
    ]

    cw = [3.2*cm, CONTENT_W - 3.2*cm - 5.0*cm, 5.0*cm]
    t  = Table([[logo, empresa, folio]], colWidths=cw)
    t.setStyle(TableStyle([
        ('VALIGN',        (0,0), (-1,-1), 'MIDDLE'),
        ('LEFTPADDING',   (0,0), (-1,-1), 0),
        ('RIGHTPADDING',  (0,0), (-1,-1), 0),
        ('TOPPADDING',    (0,0), (-1,-1), 0),
        ('BOTTOMPADDING', (0,0), (-1,-1), 0),
        ('LEFTPADDING',   (1,0), (1,0),  10),
    ]))
    return t


def _cliente(cot):
    c = cot.cliente
    tit_s  = _s('CliTit', fontName='Helvetica-Bold', fontSize=6.5, textColor=AZUL,
                leading=9, spaceAfter=4)
    nom_s  = _s('CliNom', fontName='Helvetica-Bold', fontSize=11, textColor=NEGRO, leading=14)
    det_s  = _s('CliDet', fontName='Helvetica', fontSize=8.5, textColor=NEGRO, leading=12)
    gry_s  = _s('CliGry', fontName='Helvetica', fontSize=8, textColor=GRIS, leading=11)

    left = [_p("DATOS DEL CLIENTE", tit_s),
            _p(f"<b>{c.nombre}</b>", nom_s)]
    if c.empresa:  left.append(_p(c.empresa, det_s))
    if c.rfc:      left.append(_p(f"RFC: {c.rfc}", gry_s))
    if c.email:    left.append(_p(f"Email:   {c.email}", det_s))
    if c.telefono: left.append(_p(f"Tel:      {c.telefono}", det_s))

    cond_tit = _s('CondTit', fontName='Helvetica-Bold', fontSize=6.5, textColor=AZUL,
                  leading=9, spaceAfter=4)
    cond_det = _s('CondDet', fontName='Helvetica', fontSize=8.5, textColor=NEGRO, leading=12)

    right = [
        _p("CONDICIONES", cond_tit),
        _p("Vigencia: <b>30 dias</b>", cond_det),
        _p("Moneda: <b>MXN</b>", cond_det),
        _p("Precios <b>incluyen IVA</b>", cond_det),
    ]

    cw = [CONTENT_W * 0.58, CONTENT_W * 0.42]
    t  = Table([[left, right]], colWidths=cw)
    t.setStyle(TableStyle([
        ('BACKGROUND',    (0,0), (-1,-1), AZUL_LIGHT),
        ('VALIGN',        (0,0), (-1,-1), 'TOP'),
        ('TOPPADDING',    (0,0), (-1,-1), 10),
        ('BOTTOMPADDING', (0,0), (-1,-1), 10),
        ('LEFTPADDING',   (0,0), (-1,-1), 12),
        ('RIGHTPADDING',  (0,0), (-1,-1), 12),
        ('LINEAFTER',     (0,0), (0,0),   0.5, GRIS_BORDE),
        ('BOX',           (0,0), (-1,-1), 0.5, GRIS_BORDE),
    ]))
    return t


def _productos(cot, iva_rate):
    # Anchos: # | descripcion | unidad | cantidad | p.base | p.iva | importe
    cw = [
        0.55*cm,
        CONTENT_W * 0.36,
        1.5*cm,
        1.7*cm,
        2.3*cm,
        2.3*cm,
        2.5*cm,
    ]

    th    = _s('TH',  fontName='Helvetica-Bold', fontSize=7.5, textColor=BLANCO, leading=10, alignment=TA_CENTER)
    th_l  = _s('THL', fontName='Helvetica-Bold', fontSize=7.5, textColor=BLANCO, leading=10)
    th_r  = _s('THR', fontName='Helvetica-Bold', fontSize=7.5, textColor=BLANCO, leading=10, alignment=TA_RIGHT)
    td    = _s('TD',  fontName='Helvetica',      fontSize=8,   textColor=NEGRO,  leading=11)
    td_c  = _s('TDC', fontName='Helvetica',      fontSize=8,   textColor=NEGRO,  leading=11, alignment=TA_CENTER)
    td_r  = _s('TDR', fontName='Helvetica',      fontSize=8,   textColor=NEGRO,  leading=11, alignment=TA_RIGHT)
    td_rb = _s('TDRB',fontName='Helvetica-Bold', fontSize=8,   textColor=AZUL,   leading=11, alignment=TA_RIGHT)
    td_g  = _s('TDG', fontName='Helvetica',      fontSize=8,   textColor=GRIS,   leading=11, alignment=TA_CENTER)

    rows = [[
        _p('#',           th),
        _p('DESCRIPCION', th_l),
        _p('UNIDAD',      th),
        _p('CANT.',       th),
        _p('P. BASE',     th_r),
        _p('P. c/IVA',    th_r),
        _p('IMPORTE',     th_r),
    ]]

    for i, det in enumerate(cot.detalles, 1):
        nombre = det.producto.nombre if det.producto else '---'
        unidad = det.producto.unidad if det.producto else '---'
        precio_iva  = float(det.precio_base) * (1 + iva_rate)
        importe_iva = float(det.cantidad)    * precio_iva
        rows.append([
            _p(str(i),                          td_g),
            _p(nombre,                          td),
            _p(unidad,                          td_c),
            _p(f"{float(det.cantidad):,.2f}",   td_c),
            _p(fmt(det.precio_base),            td_r),
            _p(fmt(precio_iva),                 td_r),
            _p(fmt(importe_iva),                td_rb),
        ])

    # Row backgrounds
    row_cmds = []
    for idx in range(1, len(rows)):
        bg = BLANCO if idx % 2 == 1 else GRIS_CLARO
        row_cmds.append(('BACKGROUND', (0, idx), (-1, idx), bg))

    t = Table(rows, colWidths=cw, repeatRows=1)
    t.setStyle(TableStyle([
        # Header
        ('BACKGROUND',    (0,0), (-1,0), AZUL),
        ('TOPPADDING',    (0,0), (-1,0), 8),
        ('BOTTOMPADDING', (0,0), (-1,0), 8),
        ('LEFTPADDING',   (0,0), (-1,0), 5),
        ('RIGHTPADDING',  (0,0), (-1,0), 5),
        # Rows
        ('TOPPADDING',    (0,1), (-1,-1), 7),
        ('BOTTOMPADDING', (0,1), (-1,-1), 7),
        ('LEFTPADDING',   (0,1), (-1,-1), 5),
        ('RIGHTPADDING',  (0,1), (-1,-1), 5),
        ('VALIGN',        (0,0), (-1,-1), 'MIDDLE'),
        # Borders
        ('LINEBELOW',     (0,0), (-1,-1), 0.3, GRIS_BORDE),
        ('BOX',           (0,0), (-1,-1), 0.6, GRIS_BORDE),
    ] + row_cmds))
    return t


def _totales(cot, iva_rate):
    subtotal  = float(cot.subtotal)
    iva_monto = float(cot.iva_total)
    total     = float(cot.total)
    pct       = int(round(iva_rate * 100))

    left_w  = CONTENT_W * 0.48
    label_w = CONTENT_W * 0.30
    val_w   = CONTENT_W * 0.22

    lbl = _s('TLbl', fontName='Helvetica',      fontSize=9,  textColor=GRIS,  alignment=TA_RIGHT, leading=12)
    val = _s('TVal', fontName='Helvetica',      fontSize=9,  textColor=NEGRO, alignment=TA_RIGHT, leading=12)
    tl  = _s('TTL',  fontName='Helvetica-Bold', fontSize=11, textColor=AZUL,  alignment=TA_RIGHT, leading=14)
    tv  = _s('TTV',  fontName='Helvetica-Bold', fontSize=13, textColor=AZUL,  alignment=TA_RIGHT, leading=16)

    rows = [
        ['', _p('Subtotal (sin IVA)',  lbl), _p(fmt(subtotal),  val)],
        ['', _p(f'IVA ({pct}%)',        lbl), _p(fmt(iva_monto), val)],
        ['', _p('TOTAL',               tl),  _p(fmt(total),     tv)],
    ]

    t = Table(rows, colWidths=[left_w, label_w, val_w])
    t.setStyle(TableStyle([
        ('VALIGN',        (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING',    (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
        ('LEFTPADDING',   (0,0), (-1,-1), 4),
        ('RIGHTPADDING',  (0,0), (-1,-1), 4),
        ('LINEABOVE',     (1,2), (-1,2),  1.5, AZUL),
        ('BACKGROUND',    (1,2), (-1,2),  AZUL_LIGHT),
        ('TOPPADDING',    (0,2), (-1,2),  9),
        ('BOTTOMPADDING', (0,2), (-1,2),  9),
    ]))
    return t


def _notas(texto):
    tit = _s('NTit', fontName='Helvetica-Bold', fontSize=7.5, textColor=AZUL, leading=10)
    txt = _s('NTxt', fontName='Helvetica',      fontSize=8,   textColor=NEGRO, leading=12)
    rows = [
        [_p('Notas y condiciones:', tit)],
        [_p(texto, txt)],
    ]
    t = Table(rows, colWidths=[CONTENT_W])
    t.setStyle(TableStyle([
        ('BOX',           (0,0), (-1,-1), 0.5, GRIS_BORDE),
        ('BACKGROUND',    (0,0), (-1,-1), GRIS_CLARO),
        ('TOPPADDING',    (0,0), (-1,-1), 8),
        ('BOTTOMPADDING', (0,0), (-1,-1), 8),
        ('LEFTPADDING',   (0,0), (-1,-1), 10),
        ('RIGHTPADDING',  (0,0), (-1,-1), 10),
        ('LINEBELOW',     (0,0), (0,0),   0.5, GRIS_BORDE),
    ]))
    return t


def _footer():
    s = _s('Foot', fontName='Helvetica', fontSize=7, textColor=GRIS,
           alignment=TA_CENTER, leading=10)
    rows = [
        [_p('GRUPO FENIX  -  Ingenieria, Proyectos y Construcciones', s)],
        [_p('ventasipcfenix@outlook.com  |  ipcfenix@gmail.com  |  (844) 122 40 14  |  Este documento es valido por 30 dias.', s)],
    ]
    t = Table(rows, colWidths=[CONTENT_W])
    t.setStyle(TableStyle([
        ('LINEABOVE',     (0,0), (0,0),   1.2, AZUL),
        ('TOPPADDING',    (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
        ('LEFTPADDING',   (0,0), (-1,-1), 0),
        ('RIGHTPADDING',  (0,0), (-1,-1), 0),
    ]))
    return t
