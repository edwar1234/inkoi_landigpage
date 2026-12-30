import './styles/main.css';
import './styles/effects.css';

import { DATOS_PERSONALES } from './datos-personales.js';
import { ICONS } from './components/icons.js';
import { renderBackgroundHTML, initBackgroundEffects } from './components/background.js';
import { renderHeroHTML, initHeroVideo } from './components/hero.js';
import { initAudioPlayer } from './components/audioPlayer.js';
import { initTattooCursor } from './components/cursor.js';
import { renderGalleryHTML, initGallery } from './components/gallery.js';
import { renderQuoterHTML, initQuoter } from './components/quoter.js';

function createToast() {
  const toast = document.createElement('div');
  toast.className = 'toast';
  toast.setAttribute('role', 'status');
  toast.setAttribute('aria-live', 'polite');
  document.body.appendChild(toast);

  let timer = null;
  return (msg) => {
    toast.textContent = msg;
    toast.classList.add('is-visible');
    clearTimeout(timer);
    timer = setTimeout(() => toast.classList.remove('is-visible'), 2600);
  };
}

function renderNavbarHTML(datos) {
  const waMain = datos.whatsapp[0];
  const waUrl = waMain
    ? `https://wa.me/${waMain.numeroLimpio}?text=${encodeURIComponent(
        `Hola ${datos.artista.nombre}, te escribo desde la web de ${datos.artista.marca} para consultar por un tatuaje.`,
      )}`
    : '#contacto';

  return `
    <header id="navbar" class="navbar">
      <div class="container navbar__inner">
        <a href="#inicio" class="navbar__brand" aria-label="${datos.artista.marca} inicio">
          <img
            src="${datos.multimedia.logoBlanco}"
            alt="INKOI Logo"
            class="navbar__logo logo-blend"
          />
        </a>

        <nav aria-label="Navegación principal">
          <ul class="navbar__links">
            <li><a href="#inicio" class="navbar__link">Inicio</a></li>
            <li><a href="#artista" class="navbar__link">Artista</a></li>
            <li><a href="#especialidades" class="navbar__link">Estilos</a></li>
            <li><a href="#portafolio" class="navbar__link">Portafolio</a></li>
            <li><a href="#reels" class="navbar__link">Reels</a></li>
            <li><a href="#cotizar" class="navbar__link">Cotizar</a></li>
            <li><a href="#contacto" class="navbar__link">Contacto</a></li>
          </ul>
        </nav>

        <div class="navbar__actions">
          <button
            type="button"
            class="icon-pill"
            data-audio-toggle
            data-audio-style="compact"
            title="Activar/Pausar Limp Bizkit — Boiler"
            aria-pressed="false"
          >
            <span data-icon-play>${ICONS.play}</span>
            <span data-icon-pause style="display:none">${ICONS.pause}</span>
            <span data-audio-label>Boiler</span>
          </button>

          <button
            type="button"
            class="icon-pill icon-pill--cursor is-active"
            data-cursor-toggle
            title="Activar o desactivar cursor de máquina de tatuaje"
            aria-pressed="true"
          >
            ${ICONS.cursorMachine}
            <span data-cursor-label>Cursor: ON</span>
          </button>

          <a href="${waUrl}" target="_blank" rel="noopener noreferrer" class="btn btn--whatsapp btn--sm">
            ${ICONS.whatsapp}
            <span>WhatsApp</span>
          </a>

          <button
            type="button"
            id="mobile-menu-toggle"
            class="navbar__toggle"
            aria-label="Abrir menú"
            aria-expanded="false"
          >
            ${ICONS.menu}
          </button>
        </div>
      </div>
    </header>

    <div id="mobile-drawer" class="mobile-drawer" aria-hidden="true">
      <a href="#inicio" class="mobile-drawer__link">Inicio</a>
      <a href="#artista" class="mobile-drawer__link">Artista</a>
      <a href="#especialidades" class="mobile-drawer__link">Estilos</a>
      <a href="#portafolio" class="mobile-drawer__link">Portafolio</a>
      <a href="#reels" class="mobile-drawer__link">Reels</a>
      <a href="#cotizar" class="mobile-drawer__link">Cotizar</a>
      <a href="#contacto" class="mobile-drawer__link">Contacto</a>
      <a href="${waUrl}" target="_blank" rel="noopener noreferrer" class="btn btn--whatsapp" style="margin-top:12px;">
        ${ICONS.whatsapp}
        <span>Escribir por WhatsApp</span>
      </a>
    </div>
  `;
}

function renderMarqueeHTML(datos) {
  const items = [
    'Blackwork',
    'Cybersigilism',
    'Dark Anime',
    'Pepper Shading',
    'Turmero • Aragua',
    datos.artista.nombre,
    datos.artista.marca,
    'Solo Tinta Negra',
  ];
  const track = [...items, ...items]
    .map(
      (txt) => `
        <span class="marquee__item">
          <span>${txt}</span>
          <span class="marquee__sep">✦</span>
        </span>`,
    )
    .join('');

  return `
    <div class="marquee" aria-hidden="true">
      <div class="marquee__track">${track}</div>
    </div>
  `;
}

function renderAboutHTML(datos) {
  const { artista, multimedia } = datos;
  const paragraphs = artista.bioLarga.map((p) => `<p>${p}</p>`).join('');
  const pillars = artista.pilares
    .map(
      (pil) => `
        <div class="pillar-card">
          <h3 class="pillar-card__title">${pil.titulo}</h3>
          <p class="pillar-card__text">${pil.texto}</p>
        </div>`,
    )
    .join('');
  const stats = artista.estadisticas
    .map(
      (st) => `
        <div class="stat-item">
          <div class="stat-item__val">${st.valor}</div>
          <div class="stat-item__label">${st.etiqueta}</div>
        </div>`,
    )
    .join('');

  return `
    <section id="artista" class="section">
      <div class="container about-grid">
        <div class="about-visual reveal">
          <div class="about-stamp" title="${artista.marca} — ${artista.nombre}">
            <img src="${multimedia.avatarIlustrado}" alt="Ilustración de ${artista.marca}" loading="lazy" decoding="async" />
          </div>
          <div class="about-portrait frame-ornament">
            <img src="${multimedia.retratoArtista}" alt="${artista.nombre} tatuando en estudio" loading="lazy" decoding="async" />
          </div>
          <div class="about-subphoto">
            <img src="${multimedia.fotoEstudio}" alt="Sesión de tatuaje en ${artista.marca}" loading="lazy" decoding="async" />
          </div>
        </div>

        <div class="reveal">
          <span class="eyebrow">Sobre el Artista</span>
          <h2 class="section-title">${artista.nombre} <span class="accent">/ ${artista.marca}</span></h2>
          <p class="gothic-accent" style="font-size:1.35rem;color:var(--ink-silver);margin:10px 0 22px;">
            ${artista.titulo} — ${artista.ubicacion}
          </p>

          <div class="about-content__text">${paragraphs}</div>

          <div class="about-pillars">${pillars}</div>
          <div class="stats-row">${stats}</div>
        </div>
      </div>
    </section>
  `;
}

function renderSpecialtiesHTML(datos) {
  const cards = datos.especialidades
    .map(
      (sp) => `
        <article class="spec-card frame-ornament reveal">
          <div class="spec-card__icon">${ICONS[sp.icono] || ICONS.ink}</div>
          <span class="spec-card__tag">${sp.etiqueta}</span>
          <h3 class="spec-card__title">${sp.titulo}</h3>
          <p class="spec-card__desc">${sp.descripcion}</p>
        </article>`,
    )
    .join('');

  return `
    <section id="especialidades" class="section section--compact">
      <div class="container">
        <div class="section-header section-header--center reveal">
          <span class="eyebrow">Especialidades</span>
          <h2 class="section-title">El Arte del <span class="accent">Negro Puro</span></h2>
          <p class="section-subtitle">
            Estilos curados con estética dark, old school y precisión de aguja.
          </p>
        </div>

        <div class="specialties-grid">${cards}</div>
      </div>
    </section>
  `;
}

function renderReelsHTML(reels) {
  const cards = reels
    .map(
      (r) => `
        <article class="reel-card frame-ornament reveal" data-reel-card role="button" tabindex="0" aria-label="Reproducir reel: ${r.titulo}">
          <video
            src="${r.src}"
            poster="${r.poster}"
            muted
            loop
            playsinline
            preload="none"
          ></video>
          <span class="reel-card__play">${ICONS.play}</span>
          <div class="reel-card__overlay">
            <h3 class="reel-card__title">${r.titulo}</h3>
            <p class="reel-card__sub">${r.subtitulo}</p>
          </div>
        </article>`,
    )
    .join('');

  return `
    <section id="reels" class="section section--compact">
      <div class="container">
        <div class="section-header section-header--center reveal">
          <span class="eyebrow">Proceso en Vivo</span>
          <h2 class="section-title">Reels de <span class="accent">Cabina</span></h2>
          <p class="section-subtitle">
            Mira la máquina en acción. Pulsa cualquier video para reproducir o pausar (en silencio para no interrumpir la música de fondo).
          </p>
        </div>

        <div class="reels-grid">${cards}</div>
      </div>
    </section>
  `;
}

function renderContactHTML(datos) {
  const { whatsapp, redes, artista, multimedia } = datos;

  const waCards = whatsapp
    .map((wa, idx) => {
      const url = `https://wa.me/${wa.numeroLimpio}?text=${encodeURIComponent(
        `Hola ${wa.responsable}, te escribo desde la web de ${artista.marca} para agendar o cotizar un tatuaje.`,
      )}`;
      return `
        <article class="contact-card contact-card--wa frame-ornament reveal">
          <div>
            <span class="contact-card__badge">
              ${ICONS.whatsapp}
              <span>Línea WhatsApp ${idx + 1}</span>
            </span>
            <h3 class="contact-card__title">${wa.etiqueta}</h3>
            <div class="contact-card__number">${wa.numeroDisplay}</div>
            <p class="contact-card__desc">${wa.descripcion}</p>
          </div>
          <div class="contact-card__actions">
            <a href="${url}" target="_blank" rel="noopener noreferrer" class="btn btn--whatsapp btn--sm">
              ${ICONS.whatsapp}
              <span>Escribir</span>
            </a>
            <button type="button" class="btn btn--ghost btn--sm" data-copy-text="${wa.numeroDisplay}">
              ${ICONS.copy}
              <span>Copiar</span>
            </button>
          </div>
        </article>`;
    })
    .join('');

  return `
    <section id="contacto" class="section">
      <div class="container">
        <div class="section-header section-header--center reveal">
          <span class="eyebrow">Agenda Directa</span>
          <h2 class="section-title">WhatsApp & <span class="accent">Ubicación</span></h2>
          <p class="section-subtitle">
            Comunícate directo con Jeremy Martinez para consultar disponibilidad, ideas personalizadas o reservar tu fecha en Turmero.
          </p>
        </div>

        <div class="contact-grid">
          ${waCards}

          <article class="contact-card frame-ornament reveal">
            <div>
              <span class="contact-card__badge contact-card__badge--studio">
                ${ICONS.mapPin}
                <span>Estudio INKOI</span>
              </span>
              <h3 class="contact-card__title">Turmero, Aragua</h3>

              <div class="studio-info-list">
                <div class="studio-info-row">
                  ${ICONS.mapPin}
                  <span>${artista.direccionEstudio}</span>
                </div>
                <div class="studio-info-row">
                  ${ICONS.clock}
                  <span>${artista.horarios}</span>
                </div>
                <div class="studio-info-row">
                  ${ICONS.mail}
                  <span>${redes.email}</span>
                </div>
              </div>
            </div>

            <div>
              <div class="social-links">
                <a href="${redes.instagram.url}" target="_blank" rel="noopener noreferrer" class="btn btn--ghost btn--sm">
                  ${ICONS.instagram}
                  <span>${redes.instagram.usuario}</span>
                </a>
                <a href="${redes.tiktok.url}" target="_blank" rel="noopener noreferrer" class="btn btn--ghost btn--sm">
                  ${ICONS.tiktok}
                  <span>TikTok</span>
                </a>
                <a href="${redes.mapsUrl}" target="_blank" rel="noopener noreferrer" class="btn btn--ghost btn--sm">
                  ${ICONS.mapPin}
                  <span>Mapa</span>
                </a>
              </div>

              <div class="studio-avatar-row">
                <img src="${multimedia.avatarIlustrado}" alt="Avatar ${artista.marca}" class="studio-avatar" loading="lazy" decoding="async" />
                <div>
                  <strong style="display:block;font-size:0.9rem;">${artista.nombre}</strong>
                  <span style="font-size:0.78rem;color:var(--ink-muted);">Tatuador Blackwork • ${artista.marca}</span>
                </div>
              </div>
            </div>
          </article>
        </div>
      </div>
    </section>
  `;
}

function renderFooterHTML(datos) {
  const year = new Date().getFullYear();
  return `
    <footer class="footer">
      <div class="container">
        <div class="footer__top">
          <a href="#inicio" aria-label="${datos.artista.marca}">
            <img src="${datos.multimedia.logoBlanco}" alt="INKOI Logo" class="footer__logo logo-blend" />
          </a>
          <ul class="footer__links">
            <li><a href="#inicio">Inicio</a></li>
            <li><a href="#artista">Artista</a></li>
            <li><a href="#portafolio">Portafolio</a></li>
            <li><a href="#reels">Reels</a></li>
            <li><a href="#cotizar">Cotizar</a></li>
            <li><a href="#contacto">Contacto</a></li>
          </ul>
          <button type="button" class="icon-pill is-active" data-cursor-toggle aria-pressed="true">
            ${ICONS.cursorMachine}
            <span data-cursor-label>Cursor: ON</span>
          </button>
        </div>
        <div class="footer__bottom">
          <span>© ${year} ${datos.artista.marca} — ${datos.artista.nombre}. ${datos.artista.ubicacion}.</span>
          <span>Edita tus datos personales en <code>src/datos-personales.js</code></span>
        </div>
      </div>
    </footer>
  `;
}

function renderFloatingWhatsAppHTML(datos) {
  const linesHTML = datos.whatsapp
    .map((wa) => {
      const url = `https://wa.me/${wa.numeroLimpio}?text=${encodeURIComponent(
        `Hola ${datos.artista.nombre}, quiero consultar sobre un tatuaje en ${datos.artista.marca}.`,
      )}`;
      return `
        <a href="${url}" target="_blank" rel="noopener noreferrer" class="wa-fab__item">
          <div>
            <div class="wa-fab__item-title">${wa.etiqueta}</div>
            <div class="wa-fab__item-num">${wa.numeroDisplay}</div>
          </div>
          <span style="color:#4ade80;width:20px;height:20px;display:inline-flex;">${ICONS.whatsapp}</span>
        </a>`;
    })
    .join('');

  return `
    <div id="wa-fab" class="wa-fab">
      <div class="wa-fab__panel" aria-label="Números de WhatsApp">
        <div class="wa-fab__head">Escríbenos por WhatsApp</div>
        ${linesHTML}
        <a href="#cotizar" class="btn btn--primary btn--sm" id="wa-fab-quote">
          Ir al Cotizador
        </a>
      </div>
      <button type="button" id="wa-fab-toggle" class="wa-fab__btn" aria-label="Abrir números de WhatsApp" aria-expanded="false">
        ${ICONS.whatsapp}
      </button>
    </div>
  `;
}

function initInteractions(showToast) {
  // Navbar sticky scroll state
  const navbar = document.getElementById('navbar');
  const syncNavbar = () => {
    navbar?.classList.toggle('is-scrolled', window.scrollY > 36);
  };
  syncNavbar();
  window.addEventListener('scroll', syncNavbar, { passive: true });

  // Mobile drawer
  const menuBtn = document.getElementById('mobile-menu-toggle');
  const drawer = document.getElementById('mobile-drawer');
  const setDrawer = (open) => {
    drawer?.classList.toggle('is-open', open);
    drawer?.setAttribute('aria-hidden', String(!open));
    menuBtn?.setAttribute('aria-expanded', String(open));
    if (menuBtn) menuBtn.innerHTML = open ? ICONS.close : ICONS.menu;
    document.body.style.overflow = open ? 'hidden' : '';
  };

  menuBtn?.addEventListener('click', () => {
    const isOpen = drawer?.classList.contains('is-open');
    setDrawer(!isOpen);
  });
  drawer?.querySelectorAll('a').forEach((a) => {
    a.addEventListener('click', () => setDrawer(false));
  });

  // Reels play/pause + hover preview on desktop
  const reelCards = Array.from(document.querySelectorAll('[data-reel-card]'));
  const pauseOtherReels = (except) => {
    reelCards.forEach((card) => {
      if (card === except) return;
      const vid = card.querySelector('video');
      if (vid && !vid.paused) {
        vid.pause();
        card.classList.remove('is-playing');
      }
    });
  };

  reelCards.forEach((card) => {
    const vid = card.querySelector('video');
    if (!vid) return;

    const toggleReel = () => {
      if (vid.paused) {
        pauseOtherReels(card);
        vid.play().catch(() => {});
        card.classList.add('is-playing');
      } else {
        vid.pause();
        card.classList.remove('is-playing');
      }
    };

    card.addEventListener('click', toggleReel);
    card.addEventListener('keydown', (e) => {
      if (e.key === 'Enter' || e.key === ' ') {
        e.preventDefault();
        toggleReel();
      }
    });
  });

  // Copy buttons (WhatsApp numbers)
  document.querySelectorAll('[data-copy-text]').forEach((btn) => {
    btn.addEventListener('click', async () => {
      const value = btn.dataset.copyText || '';
      try {
        await navigator.clipboard.writeText(value);
        showToast(`Número copiado: ${value}`);
      } catch {
        showToast('No se pudo copiar el número');
      }
    });
  });

  // Floating WhatsApp widget
  const fab = document.getElementById('wa-fab');
  const fabToggle = document.getElementById('wa-fab-toggle');
  const fabQuote = document.getElementById('wa-fab-quote');
  fabToggle?.addEventListener('click', () => {
    const open = fab?.classList.toggle('is-open');
    fabToggle.setAttribute('aria-expanded', String(Boolean(open)));
  });
  fabQuote?.addEventListener('click', () => fab?.classList.remove('is-open'));
  document.addEventListener('click', (e) => {
    if (fab && e.target instanceof Node && !fab.contains(e.target)) {
      fab.classList.remove('is-open');
      fabToggle?.setAttribute('aria-expanded', 'false');
    }
  });

  // Scroll reveal observer
  const revealEls = document.querySelectorAll('.reveal');
  if ('IntersectionObserver' in window) {
    const io = new IntersectionObserver(
      (entries) => {
        for (const entry of entries) {
          if (entry.isIntersecting) {
            entry.target.classList.add('is-revealed');
            io.unobserve(entry.target);
          }
        }
      },
      { threshold: 0.02, rootMargin: '0px 0px 80px 0px' },
    );
    revealEls.forEach((el) => io.observe(el));
  } else {
    revealEls.forEach((el) => el.classList.add('is-revealed'));
  }
}

// Bootstrap app
const app = document.getElementById('app');
if (app) {
  app.innerHTML = `
    ${renderBackgroundHTML()}
    <div class="site-shell">
      ${renderNavbarHTML(DATOS_PERSONALES)}
      <main>
        ${renderHeroHTML(DATOS_PERSONALES)}
        ${renderMarqueeHTML(DATOS_PERSONALES)}
        ${renderAboutHTML(DATOS_PERSONALES)}
        ${renderSpecialtiesHTML(DATOS_PERSONALES)}
        ${renderGalleryHTML(DATOS_PERSONALES.portafolio)}
        ${renderReelsHTML(DATOS_PERSONALES.reels)}
        ${renderQuoterHTML(DATOS_PERSONALES)}
        ${renderContactHTML(DATOS_PERSONALES)}
      </main>
      ${renderFooterHTML(DATOS_PERSONALES)}
    </div>
    ${renderFloatingWhatsAppHTML(DATOS_PERSONALES)}
  `;

  const showToast = createToast();
  initBackgroundEffects();
  initHeroVideo();
  initAudioPlayer(DATOS_PERSONALES.musica);
  const quoterApi = initQuoter(DATOS_PERSONALES, showToast);
  initGallery(DATOS_PERSONALES.portafolio, (item) => quoterApi.preselectFromPortfolio(item));
  initTattooCursor();
  initInteractions(showToast);
}
