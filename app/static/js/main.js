/* ═══════════════════════════════════════════════
   GRUPO FÉNIX — main.js
   ═══════════════════════════════════════════════ */

/* ─── Auto-close alerts ──────────────────────── */
document.querySelectorAll('.alert-close').forEach(btn => {
  btn.addEventListener('click', () => btn.closest('.alert').remove());
});
setTimeout(() => {
  document.querySelectorAll('.alert').forEach(a => {
    a.style.transition = 'opacity .4s';
    a.style.opacity = '0';
    setTimeout(() => a.remove(), 400);
  });
}, 5000);

/* ─── Password-confirm modal ─────────────────── */
// Usamos cloneNode para eliminar listeners anteriores del boton confirmar
// y asi evitar que callbacks de llamadas previas interfieran.
let _passCallback = null;

function openPasswordModal(onConfirm) {
  const overlay = document.getElementById('passModal');
  const input   = document.getElementById('passModalInput');
  const errMsg  = document.getElementById('passModalError');
  const dots    = document.querySelectorAll('.pass-dot');

  // Guardar callback actual
  _passCallback = onConfirm;

  overlay.classList.add('open');
  input.value = '';
  errMsg.textContent = '';
  dots.forEach(d => d.classList.remove('filled'));
  setTimeout(() => input.focus(), 100);

  // Actualizar puntos al escribir
  input.oninput = () => {
    const len = Math.min(input.value.length, dots.length);
    dots.forEach((d, i) => d.classList.toggle('filled', i < len));
  };

  // Permitir confirmar con Enter
  input.onkeydown = (e) => {
    if (e.key === 'Enter') { e.preventDefault(); _doVerify(); }
  };

  // Cerrar con cancelar
  document.getElementById('passModalCancel').onclick  = _closePassModal;
  document.getElementById('passModalCancel2').onclick = _closePassModal;
  overlay.onclick = (e) => { if (e.target === overlay) _closePassModal(); };

  // Boton confirmar — reemplazamos el nodo para limpiar listeners anteriores
  const oldBtn = document.getElementById('passModalConfirm');
  const newBtn = oldBtn.cloneNode(true);
  oldBtn.parentNode.replaceChild(newBtn, oldBtn);
  newBtn.addEventListener('click', _doVerify);
}

function _closePassModal() {
  document.getElementById('passModal').classList.remove('open');
  _passCallback = null;
}

async function _doVerify() {
  const input  = document.getElementById('passModalInput');
  const errMsg = document.getElementById('passModalError');
  const btn    = document.getElementById('passModalConfirm');
  const password = input.value.trim();

  if (!password) { errMsg.textContent = 'Ingresa tu contraseña.'; return; }

  btn.disabled = true;
  btn.innerHTML = '<span class="spinner" style="width:16px;height:16px;border-color:rgba(255,255,255,.3);border-top-color:#fff;display:inline-block"></span>';
  errMsg.textContent = '';

  try {
    const res  = await fetch('/verify-password', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ password })
    });
    const data = await res.json();

    if (data.ok) {
      _closePassModal();
      if (_passCallback) { const cb = _passCallback; _passCallback = null; cb(); }
    } else {
      errMsg.textContent = 'Contraseña incorrecta. Intenta de nuevo.';
      input.value = '';
      document.querySelectorAll('.pass-dot').forEach(d => d.classList.remove('filled'));
      input.focus();
    }
  } catch(e) {
    errMsg.textContent = 'Error de conexion. Intenta de nuevo.';
  } finally {
    btn.disabled = false;
    btn.textContent = 'Confirmar';
  }
}

/* ─── Protected delete/edit links ────────────── */
function protectedAction(formId) {
  openPasswordModal(() => {
    const form = document.getElementById(formId);
    if (form) form.submit();
  });
}

function protectedLink(url) {
  openPasswordModal(() => { window.location.href = url; });
}

/* ─── Cotización: dynamic rows ───────────────── */
const CotizacionForm = (() => {
  let IVA = 0.16;
  let rowCount = 0;

  async function init() {
    // Load params
    try {
      const res  = await fetch('/api/parametros');
      const data = await res.json();
      IVA = data.IVA || 0.16;
    } catch(e) {}

    // FIX: wrap in arrow fn so Event object is NOT passed as productoData
    document.getElementById('addRowBtn')?.addEventListener('click', () => addRow(null));
    updateTotals();
  }

  function addRow(productoData) {
    // FIX: if productoData is an Event or falsy, treat as null
    if (!productoData || typeof productoData !== 'object' || productoData instanceof Event) {
      productoData = null;
    }

    rowCount++;
    const tbody = document.getElementById('productosBody');
    const tr = document.createElement('tr');
    tr.className = 'producto-row-tr';
    tr.dataset.rowId = rowCount;

    const pid    = productoData?.id    || '';
    const pnom   = productoData?.nombre   ? productoData.nombre.replace(/"/g, '&quot;') : '';
    const punid  = productoData?.unidad   || '—';
    const pqty   = productoData?.cantidad || '';
    const pprecio = productoData?.precio_base || '';

    tr.innerHTML = `
      <td style="padding:8px 10px;min-width:220px">
        <div class="autocomplete-wrapper">
          <input type="hidden" name="producto_id[]" class="producto-id-field" value="${pid}">
          <input type="text" class="form-control producto-search" placeholder="Escribe para buscar..."
            autocomplete="off" value="${pnom}" style="font-size:.85rem">
          <div class="autocomplete-list"></div>
        </div>
      </td>
      <td style="padding:8px 6px;text-align:center;font-size:.8rem;color:#6B7280" class="td-unidad">
        ${punid}
      </td>
      <td style="padding:8px 6px">
        <input type="number" name="cantidad[]" class="form-control cantidad-field"
          placeholder="0" min="0.01" step="0.01" value="${pqty}"
          style="font-size:.85rem;text-align:right">
      </td>
      <td style="padding:8px 6px">
        <input type="number" name="precio_base[]" class="form-control precio-field"
          placeholder="0.00" min="0" step="0.0001" value="${pprecio}"
          style="font-size:.85rem;text-align:right">
      </td>
      <td style="padding:8px 6px;text-align:right;font-weight:700;color:var(--azul)" class="td-precio-iva">
        $0.00
      </td>
      <td style="padding:8px 6px;text-align:right;font-weight:700;color:var(--azul-dark)" class="td-importe">
        $0.00
      </td>
      <td style="padding:8px 6px;text-align:center">
        <button type="button" class="btn-icon btn-remove-row" title="Eliminar fila">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M18 6L6 18M6 6l12 12"/>
          </svg>
        </button>
      </td>
    `;

    tbody.appendChild(tr);

    // Setup autocomplete
    setupAutocomplete(tr);

    // Setup calculation listeners
    tr.querySelector('.cantidad-field').addEventListener('input', () => calcRow(tr));
    tr.querySelector('.precio-field').addEventListener('input', () => calcRow(tr));

    // Remove row
    tr.querySelector('.btn-remove-row').addEventListener('click', () => {
      tr.remove();
      updateTotals();
    });

    if (productoData) calcRow(tr);
  }

  function setupAutocomplete(tr) {
    const input   = tr.querySelector('.producto-search');
    const list    = tr.querySelector('.autocomplete-list');
    const idField = tr.querySelector('.producto-id-field');
    let timer;

    function doSearch() {
      clearTimeout(timer);
      const q = input.value.trim();
      // Empty query shows all products (up to 20)
      timer = setTimeout(() => fetchSuggestions(q, list, input, idField, tr), 200);
    }

    // Trigger on typing
    input.addEventListener('input', doSearch);
    // Also trigger on focus/click so products appear immediately
    input.addEventListener('focus', doSearch);

    input.addEventListener('blur', () => {
      setTimeout(() => list.classList.remove('open'), 220);
    });

    // Keyboard navigation
    input.addEventListener('keydown', (e) => {
      const items = list.querySelectorAll('.autocomplete-item');
      const sel   = list.querySelector('.autocomplete-item.selected');
      if (e.key === 'ArrowDown') {
        e.preventDefault();
        const next = sel ? sel.nextElementSibling : items[0];
        if (next) { sel?.classList.remove('selected'); next.classList.add('selected'); next.scrollIntoView({block:'nearest'}); }
      } else if (e.key === 'ArrowUp') {
        e.preventDefault();
        const prev = sel ? sel.previousElementSibling : items[items.length - 1];
        if (prev) { sel?.classList.remove('selected'); prev.classList.add('selected'); prev.scrollIntoView({block:'nearest'}); }
      } else if (e.key === 'Enter' && sel) {
        e.preventDefault();
        sel.dispatchEvent(new Event('mousedown'));
      } else if (e.key === 'Escape') {
        list.classList.remove('open');
      }
    });
  }

  async function fetchSuggestions(q, list, input, idField, tr) {
    try {
      const res  = await fetch(`/api/productos/buscar?q=${encodeURIComponent(q)}`);
      const data = await res.json();
      list.innerHTML = '';
      if (!data.length) { list.classList.remove('open'); return; }
      data.forEach(p => {
        const item = document.createElement('div');
        item.className = 'autocomplete-item';
        item.innerHTML = `
          <div>
            <div class="item-name">${p.nombre}</div>
            <div class="item-cat">${p.categoria} · ${p.unidad}</div>
          </div>
          <div class="item-price">$${p.precio_base.toFixed(2)}</div>
        `;
        item.addEventListener('mousedown', () => {
          input.value   = p.nombre;
          idField.value = p.id;
          tr.querySelector('.td-unidad').textContent = p.unidad;
          tr.querySelector('.precio-field').value = p.precio_base.toFixed(4);
          list.classList.remove('open');
          calcRow(tr);
          tr.querySelector('.cantidad-field').focus();
        });
        list.appendChild(item);
      });
      list.classList.add('open');
    } catch(e) {}
  }

  function calcRow(tr) {
    const qty     = parseFloat(tr.querySelector('.cantidad-field').value) || 0;
    const precio  = parseFloat(tr.querySelector('.precio-field').value)   || 0;
    const precioIva = precio * (1 + IVA);
    const importe   = qty * precioIva;

    tr.querySelector('.td-precio-iva').textContent = fmt(precioIva);
    tr.querySelector('.td-importe').textContent    = fmt(importe);
    updateTotals();
  }

  function updateTotals() {
    let subtotal = 0;
    document.querySelectorAll('.producto-row-tr').forEach(tr => {
      const qty    = parseFloat(tr.querySelector('.cantidad-field')?.value) || 0;
      const precio = parseFloat(tr.querySelector('.precio-field')?.value)   || 0;
      subtotal += qty * precio;
    });
    const ivaMonto = subtotal * IVA;
    const total    = subtotal + ivaMonto;

    const set = (id, val) => { const el = document.getElementById(id); if(el) el.textContent = fmt(val); };
    set('subtotalDisplay', subtotal);
    set('ivaDisplay', ivaMonto);
    set('totalDisplay', total);
  }

  function fmt(val) {
    return '$' + val.toLocaleString('es-MX', {minimumFractionDigits:2, maximumFractionDigits:2});
  }

  return { init, addRow };
})();

// Only auto-init if NOT on the edit form (edit form calls it manually via await)
if (document.getElementById('productosBody')) {
  if (!document.querySelector('.producto-row-tr[data-init]')) {
    CotizacionForm.init();
  }
}

/* ─── PDF Preview ────────────────────────────── */
function loadPdfPreview(url) {
  const iframe = document.getElementById('pdfPreviewFrame');
  if (!iframe) return;
  iframe.src = url;
}

/* ─── Sidebar mobile toggle ──────────────────── */
document.getElementById('sidebarToggle')?.addEventListener('click', () => {
  document.querySelector('.sidebar').classList.toggle('open');
});

/* ─── Format currency inputs ─────────────────── */
document.querySelectorAll('input[data-currency]').forEach(input => {
  input.addEventListener('blur', () => {
    const val = parseFloat(input.value);
    if (!isNaN(val)) input.value = val.toFixed(2);
  });
});
