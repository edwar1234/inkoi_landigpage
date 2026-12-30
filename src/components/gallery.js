import { ICONS } from './icons.js';

/**
 * Portafolio filtrable + Lightbox en pantalla completa con navegación por teclado
 * y botón "Cotizar un diseño similar" conectado al cotizador interactivo.
 */

const FILTERS = [
  { id: 'todos', label: 'Todos' },
  { id: 'blackwork', label: 'Dark Blackwork' },
  { id: 'cybersigilism', label: 'Cybersigilism' },
  { id: 'anime', label: 'Anime & Dark Pop' },
  { id: 'estudio', label: 'En Sesión' },
];

export function renderGalleryHTML(portafolio) {
  const filtersHTML = FILTERS.map(
    (f, idx) => `
      <button
        type="button"
        class="filter-btn ${idx === 0 ? 'is-active' : ''}"
        data-filter="${f.id}"
      >
        ${f.label}
      </button>`,
  ).join('');

  const itemsHTML = portafolio
    .map(
      (item, idx) => `
        <article
          class="gallery-item reveal"
          data-index="${idx}"
          data-category="${item.categoria}"
          role="button"
          tabindex="0"
          aria-label="Ver diseño: ${item.titulo}"
        >
          <img src="${item.src}" alt="${item.titulo}" loading="lazy" decoding="async" />
          <span class="gallery-item__zoom">${ICONS.zoom}</span>
          <div class="gallery-item__overlay">
            <span class="gallery-item__tag">${item.etiqueta}</span>
            <h3 class="gallery-item__title">${item.titulo}</h3>
          </div>
        </article>`,
    )
    .join('');

  return `
    <section id="portafolio" class="section">
      <div class="container">
        <div class="section-header section-header--center reveal">
          <span class="eyebrow">Tinta en Piel</span>
          <h2 class="section-title">Portafolio <span class="accent">Blackwork</span></h2>
          <p class="section-subtitle">
            Selección de piezas reales, flujos cybersigilism, anime oscuro y momentos en cabina realizados en INKOI.
          </p>
        </div>

        <div class="filter-bar reveal" style="justify-content:center;">
          ${filtersHTML}
        </div>

        <div id="gallery-grid" class="gallery-grid">
          ${itemsHTML}
        </div>
      </div>
    </section>

    <!-- Lightbox modal -->
    <div id="lightbox" class="lightbox" role="dialog" aria-modal="true" aria-label="Vista ampliada del tatuaje">
      <button type="button" class="lightbox__close" id="lightbox-close" aria-label="Cerrar">
        ${ICONS.close}
      </button>
      <div class="lightbox__dialog">
        <div class="lightbox__media">
          <button type="button" class="lightbox__nav lightbox__nav--prev" id="lightbox-prev" aria-label="Anterior">
            ${ICONS.chevronLeft}
          </button>
          <img id="lightbox-img" src="" alt="" />
          <button type="button" class="lightbox__nav lightbox__nav--next" id="lightbox-next" aria-label="Siguiente">
            ${ICONS.chevronRight}
          </button>
        </div>
        <div class="lightbox__info">
          <div>
            <span id="lightbox-tag" class="gallery-item__tag"></span>
            <h3 id="lightbox-title" class="lightbox__title"></h3>
            <p class="lightbox__meta">
              Pieza ejecutada en tinta negra por Jeremy Martinez (INKOI) — Turmero, Edo. Aragua.
            </p>
          </div>
          <div class="lightbox__actions">
            <button type="button" id="lightbox-quote-btn" class="btn btn--primary">
              ${ICONS.whatsapp}
              <span>Cotizar diseño similar</span>
            </button>
            <span id="lightbox-counter" style="font-size:0.78rem;color:var(--ink-muted);text-align:center;"></span>
          </div>
        </div>
      </div>
    </div>
  `;
}

export function initGallery(portafolio, onQuoteSimilar) {
  const filterButtons = Array.from(document.querySelectorAll('.filter-btn'));
  const items = Array.from(document.querySelectorAll('.gallery-item'));
  const lightbox = document.getElementById('lightbox');
  const lbImg = document.getElementById('lightbox-img');
  const lbTag = document.getElementById('lightbox-tag');
  const lbTitle = document.getElementById('lightbox-title');
  const lbCounter = document.getElementById('lightbox-counter');
  const lbClose = document.getElementById('lightbox-close');
  const lbPrev = document.getElementById('lightbox-prev');
  const lbNext = document.getElementById('lightbox-next');
  const lbQuoteBtn = document.getElementById('lightbox-quote-btn');

  if (!lightbox || !lbImg) return;

  let currentFilter = 'todos';
  let visibleIndices = portafolio.map((_, i) => i);
  let activeIndex = 0;

  const applyFilter = (filterId) => {
    currentFilter = filterId;
    visibleIndices = [];

    for (const btn of filterButtons) {
      btn.classList.toggle('is-active', btn.dataset.filter === filterId);
    }

    items.forEach((el) => {
      const idx = Number(el.dataset.index);
      const matches = filterId === 'todos' || el.dataset.category === filterId;
      el.classList.toggle('is-hidden', !matches);
      if (matches) {
        visibleIndices.push(idx);
      }
    });
  };

  const renderLightbox = () => {
    const data = portafolio[activeIndex];
    if (!data) return;
    lbImg.src = data.src;
    lbImg.alt = data.titulo;
    if (lbTag) lbTag.textContent = data.etiqueta;
    if (lbTitle) lbTitle.textContent = data.titulo;
    if (lbCounter) {
      const pos = visibleIndices.indexOf(activeIndex) + 1;
      lbCounter.textContent = `${pos > 0 ? pos : activeIndex + 1} / ${visibleIndices.length || portafolio.length}`;
    }
  };

  const openLightbox = (index) => {
    activeIndex = index;
    renderLightbox();
    lightbox.classList.add('is-open');
    document.body.style.overflow = 'hidden';
  };

  const closeLightbox = () => {
    lightbox.classList.remove('is-open');
    document.body.style.overflow = '';
  };

  const stepLightbox = (dir) => {
    const list = visibleIndices.length > 0 ? visibleIndices : portafolio.map((_, i) => i);
    const currentPos = list.indexOf(activeIndex);
    const nextPos = (currentPos + dir + list.length) % list.length;
    activeIndex = list[nextPos];
    renderLightbox();
  };

  for (const btn of filterButtons) {
    btn.addEventListener('click', () => applyFilter(btn.dataset.filter || 'todos'));
  }

  for (const el of items) {
    const idx = Number(el.dataset.index);
    el.addEventListener('click', () => openLightbox(idx));
    el.addEventListener('keydown', (e) => {
      if (e.key === 'Enter' || e.key === ' ') {
        e.preventDefault();
        openLightbox(idx);
      }
    });
  }

  lbClose?.addEventListener('click', closeLightbox);
  lbPrev?.addEventListener('click', () => stepLightbox(-1));
  lbNext?.addEventListener('click', () => stepLightbox(1));

  lightbox.addEventListener('click', (e) => {
    if (e.target === lightbox) closeLightbox();
  });

  lbQuoteBtn?.addEventListener('click', () => {
    const item = portafolio[activeIndex];
    closeLightbox();
    if (item && typeof onQuoteSimilar === 'function') {
      onQuoteSimilar(item);
    }
  });

  document.addEventListener('keydown', (e) => {
    if (!lightbox.classList.contains('is-open')) return;
    if (e.key === 'Escape') closeLightbox();
    if (e.key === 'ArrowLeft') stepLightbox(-1);
    if (e.key === 'ArrowRight') stepLightbox(1);
  });

  applyFilter(currentFilter);
}
