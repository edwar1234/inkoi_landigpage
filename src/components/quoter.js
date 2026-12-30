import { ICONS } from './icons.js';

/**
 * Cotizador interactivo de Blackwork con cálculo estimado en vivo
 * y envío directo a TODOS los números de WhatsApp configurados en `datos-personales.js`.
 */

export function renderQuoterHTML(datos) {
  const { cotizador, whatsapp } = datos;
  const moneda = cotizador.moneda || '$';

  const estilosHTML = cotizador.estilos
    .map(
      (est, idx) => `
        <button
          type="button"
          class="option-pill ${idx === 0 ? 'is-selected' : ''}"
          data-group="estilo"
          data-value="${est.id}"
        >
          ${est.nombre}
        </button>`,
    )
    .join('');

  const zonasHTML = cotizador.zonas
    .map(
      (zona, idx) => `
        <button
          type="button"
          class="option-pill ${idx === 0 ? 'is-selected' : ''}"
          data-group="zona"
          data-value="${zona.id}"
        >
          ${zona.nombre}
        </button>`,
    )
    .join('');

  const tamanosHTML = cotizador.tamanos
    .map(
      (tam, idx) => `
        <button
          type="button"
          class="size-card ${idx === 1 ? 'is-selected' : ''}"
          data-group="tamano"
          data-value="${tam.id}"
        >
          <div class="size-card__name">${tam.nombre}</div>
          <div class="size-card__measure">${tam.medida}</div>
          <div class="size-card__price">Desde ${moneda}${tam.min}</div>
        </button>`,
    )
    .join('');

  const detallesHTML = cotizador.detalles
    .map(
      (det, idx) => `
        <button
          type="button"
          class="detail-card ${idx === 1 ? 'is-selected' : ''}"
          data-group="detalle"
          data-value="${det.id}"
        >
          <div class="detail-card__name">${det.nombre}</div>
          <div class="detail-card__desc">${det.desc}</div>
        </button>`,
    )
    .join('');

  const whatsappButtonsHTML = whatsapp
    .map(
      (wa, idx) => `
        <button
          type="button"
          class="btn ${idx === 0 ? 'btn--whatsapp' : 'btn--secondary'}"
          data-send-wa="${wa.id}"
        >
          ${ICONS.whatsapp}
          <span>Enviar a ${idx === 0 ? 'WhatsApp Principal' : wa.etiqueta.split('(')[0].trim()}</span>
        </button>`,
    )
    .join('');

  return `
    <section id="cotizar" class="section">
      <div class="container">
        <div class="section-header section-header--center reveal">
          <span class="eyebrow">Presupuesto Estimado</span>
          <h2 class="section-title">Cotiza tu <span class="accent">Tatuaje</span></h2>
          <p class="section-subtitle">
            Selecciona el estilo, zona, tamaño y nivel de sombra. Obtén un estimado al instante y envía tu ficha directo por WhatsApp.
          </p>
        </div>

        <div class="quoter-layout">
          <div class="quoter-panel frame-ornament reveal">
            <div>
              <div class="quoter-step__label">
                <span class="quoter-step__num">1</span>
                <span>Estilo de Blackwork</span>
              </div>
              <div class="option-grid">${estilosHTML}</div>
            </div>

            <div>
              <div class="quoter-step__label">
                <span class="quoter-step__num">2</span>
                <span>Zona del Cuerpo</span>
              </div>
              <div class="option-grid">${zonasHTML}</div>
            </div>

            <div>
              <div class="quoter-step__label">
                <span class="quoter-step__num">3</span>
                <span>Tamaño Aproximado</span>
              </div>
              <div class="size-grid">${tamanosHTML}</div>
            </div>

            <div>
              <div class="quoter-step__label">
                <span class="quoter-step__num">4</span>
                <span>Densidad y Sombreado</span>
              </div>
              <div class="detail-grid">${detallesHTML}</div>
            </div>

            <div>
              <div class="quoter-step__label">
                <span class="quoter-step__num">5</span>
                <span>Cuéntanos tu Idea</span>
              </div>
              <div class="form-grid">
                <div class="field">
                  <label for="quote-client-name">Tu Nombre</label>
                  <input id="quote-client-name" type="text" placeholder="Ej: Carlos Pérez" />
                </div>
                <div class="field">
                  <label for="quote-client-city">Ciudad / Disponibilidad</label>
                  <input id="quote-client-city" type="text" placeholder="Ej: Turmero, fines de semana" />
                </div>
                <div class="field field--full">
                  <label for="quote-client-idea">Descripción o referencia</label>
                  <textarea
                    id="quote-client-idea"
                    placeholder="Ej: Quiero un cráneo dark blackwork con detalles de espinas en el antebrazo..."
                  ></textarea>
                </div>
              </div>
            </div>
          </div>

          <aside class="quote-summary frame-ornament reveal">
            <div class="quote-summary__head">
              <div>
                <span class="eyebrow" style="margin-bottom:4px;">Resumen INKOI</span>
                <h3 class="quote-summary__title">Tu Cotización</h3>
              </div>
            </div>

            <div class="quote-price-box">
              <div class="quote-price-box__label">Rango Referencial Estimado</div>
              <div id="quote-price-range" class="quote-price-box__range">${moneda}55 – ${moneda}85</div>
              <div class="quote-price-box__currency">USD Referencial • Blackwork</div>
            </div>

            <div class="quote-list">
              <div class="quote-list__row">
                <span>Estilo</span>
                <span id="sum-estilo">—</span>
              </div>
              <div class="quote-list__row">
                <span>Zona</span>
                <span id="sum-zona">—</span>
              </div>
              <div class="quote-list__row">
                <span>Tamaño</span>
                <span id="sum-tamano">—</span>
              </div>
              <div class="quote-list__row">
                <span>Acabado</span>
                <span id="sum-detalle">—</span>
              </div>
            </div>

            <p class="quote-note">${cotizador.notaDeposito}</p>

            <div class="quote-actions">
              ${whatsappButtonsHTML}
              <button type="button" id="btn-copy-quote" class="btn btn--ghost">
                ${ICONS.copy}
                <span>Copiar resumen de cotización</span>
              </button>
            </div>
          </aside>
        </div>
      </div>
    </section>
  `;
}

export function initQuoter(datos, showToast) {
  const { cotizador, whatsapp, artista } = datos;
  const moneda = cotizador.moneda || '$';

  const state = {
    estilo: cotizador.estilos[0]?.id,
    zona: cotizador.zonas[0]?.id,
    tamano: cotizador.tamanos[1]?.id || cotizador.tamanos[0]?.id,
    detalle: cotizador.detalles[1]?.id || cotizador.detalles[0]?.id,
  };

  const priceEl = document.getElementById('quote-price-range');
  const sumEstilo = document.getElementById('sum-estilo');
  const sumZona = document.getElementById('sum-zona');
  const sumTamano = document.getElementById('sum-tamano');
  const sumDetalle = document.getElementById('sum-detalle');
  const nameInput = document.getElementById('quote-client-name');
  const cityInput = document.getElementById('quote-client-city');
  const ideaInput = document.getElementById('quote-client-idea');
  const copyBtn = document.getElementById('btn-copy-quote');

  const round5 = (n) => Math.max(5, Math.round(n / 5) * 5);

  const getSelection = () => {
    const est = cotizador.estilos.find((x) => x.id === state.estilo) || cotizador.estilos[0];
    const zona = cotizador.zonas.find((x) => x.id === state.zona) || cotizador.zonas[0];
    const tam = cotizador.tamanos.find((x) => x.id === state.tamano) || cotizador.tamanos[0];
    const det = cotizador.detalles.find((x) => x.id === state.detalle) || cotizador.detalles[0];

    const mult = est.factor * zona.factor * det.factor;
    const minPrice = round5(tam.min * mult);
    const maxPrice = round5(tam.max * mult);

    return { est, zona, tam, det, minPrice, maxPrice };
  };

  const syncSummary = () => {
    const { est, zona, tam, det, minPrice, maxPrice } = getSelection();
    if (priceEl) priceEl.textContent = `${moneda}${minPrice} – ${moneda}${maxPrice}`;
    if (sumEstilo) sumEstilo.textContent = est.nombre;
    if (sumZona) sumZona.textContent = zona.nombre;
    if (sumTamano) sumTamano.textContent = `${tam.nombre} (${tam.medida})`;
    if (sumDetalle) sumDetalle.textContent = det.nombre;
  };

  const buildMessage = () => {
    const { est, zona, tam, det, minPrice, maxPrice } = getSelection();
    const cliente = nameInput?.value.trim() || 'No especificado';
    const disponibilidad = cityInput?.value.trim() || 'Por coordinar';
    const idea = ideaInput?.value.trim() || 'Envío referencia por este chat.';

    return [
      `Hola ${artista.nombre} (${artista.marca}), quiero cotizar un tatuaje Blackwork:`,
      '',
      `• Nombre: ${cliente}`,
      `• Estilo: ${est.nombre}`,
      `• Zona: ${zona.nombre}`,
      `• Tamaño: ${tam.nombre} (${tam.medida})`,
      `• Sombreado: ${det.nombre}`,
      `• Rango estimado en web: ${moneda}${minPrice} – ${moneda}${maxPrice} USD`,
      `• Ciudad / Disponibilidad: ${disponibilidad}`,
      `• Idea: ${idea}`,
      '',
      '¡Quedo atento para confirmar precio final y fecha!',
    ].join('\n');
  };

  const selectGroupValue = (group, value) => {
    if (!group || !value) return;
    state[group] = value;
    const buttons = document.querySelectorAll(`[data-group="${group}"]`);
    buttons.forEach((btn) => {
      btn.classList.toggle('is-selected', btn.dataset.value === value);
    });
    syncSummary();
  };

  document.querySelectorAll('[data-group]').forEach((btn) => {
    btn.addEventListener('click', () => {
      selectGroupValue(btn.dataset.group, btn.dataset.value);
    });
  });

  document.querySelectorAll('[data-send-wa]').forEach((btn) => {
    btn.addEventListener('click', () => {
      const waId = btn.dataset.sendWa;
      const line = whatsapp.find((w) => w.id === waId) || whatsapp[0];
      if (!line) return;
      const url = `https://wa.me/${line.numeroLimpio}?text=${encodeURIComponent(buildMessage())}`;
      window.open(url, '_blank', 'noopener,noreferrer');
    });
  });

  copyBtn?.addEventListener('click', async () => {
    const text = buildMessage();
    try {
      await navigator.clipboard.writeText(text);
      showToast('Resumen copiado al portapapeles');
    } catch {
      showToast('No se pudo copiar automáticamente');
    }
  });

  syncSummary();

  // API para preseleccionar un estilo desde el Lightbox del portafolio
  return {
    preselectFromPortfolio(item) {
      if (item.estiloCotizador) {
        selectGroupValue('estilo', item.estiloCotizador);
      }
      if (ideaInput) {
        ideaInput.value = `Me interesa un tatuaje estilo similar a "${item.titulo}" (${item.etiqueta}).`;
      }
      document.getElementById('cotizar')?.scrollIntoView({ behavior: 'smooth' });
      showToast(`Estilo "${item.etiqueta}" cargado en el cotizador`);
    },
  };
}
