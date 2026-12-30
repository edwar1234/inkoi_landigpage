import { ICONS } from './icons.js';

/**
 * Renderiza el Hero Cinema Video Banner con:
 * - Capa ambiental difuminada sincronizada con `v5.mp4`
 * - Marco principal HD con el video `v5.mp4` SIN atributo `loop` nativo
 *   para capturar el evento `ended` y revelar el logo INKOI al final.
 * - Barra inferior Old-School para la canción Limp Bizkit — Boiler.
 */
export function renderHeroHTML(datos) {
  const { artista, multimedia, musica } = datos;

  return `
    <section id="inicio" class="hero">
      <div class="hero__ambient" aria-hidden="true">
        <div class="hero__ambient-backdrop"></div>
        <div class="hero__ambient-vignette"></div>
      </div>

      <div class="container hero__grid">
        <div class="hero__copy">
          <div class="hero__badge">
            <span class="hero__badge-dot"></span>
            <span>${artista.ubicacion} • Agenda Abierta</span>
          </div>

          <div class="hero__title-wrap">
            <span class="hero__kicker">Blackwork Tattoo Studio</span>
            <h1 class="hero__title">${artista.marca}</h1>
            <p class="hero__artist">${artista.nombre}</p>
          </div>

          <p class="hero__desc">${artista.bioCorta}</p>

          <div class="hero__cta-row">
            <a href="#cotizar" class="btn btn--primary">
              ${ICONS.whatsapp}
              <span>Cotizar Tatuaje</span>
            </a>
            <a href="#portafolio" class="btn btn--secondary">
              <span>Ver Portafolio</span>
            </a>
          </div>

          <div class="hero__meta">
            <div class="hero__meta-item">
              <span class="hero__meta-value">Blackwork</span>
              <span class="hero__meta-label">Especialidad Pura</span>
            </div>
            <div class="hero__meta-item">
              <span class="hero__meta-value">Turmero</span>
              <span class="hero__meta-label">Estado Aragua</span>
            </div>
            <div class="hero__meta-item">
              <span class="hero__meta-value">Old School</span>
              <span class="hero__meta-label">Actitud & Contraste</span>
            </div>
          </div>
        </div>

        <div class="hero__stage">
          <div id="hero-video-frame" class="hero__video-frame frame-ornament">
            <video
              id="hero-main-video"
              class="hero__video"
              src="${multimedia.heroVideo}"
              poster="${multimedia.heroPoster}"
              autoplay
              muted
              playsinline
              preload="auto"
            ></video>

            <div class="hero__video-vignette"></div>

            <div class="hero__video-top">
              <span class="hero__chip">
                <span class="hero__badge-dot"></span>
                <span>En Cabina</span>
              </span>
              <button
                type="button"
                id="btn-preview-outro"
                class="hero__chip hero__chip-btn"
                title="Previsualizar cierre con el logo INKOI"
              >
                ✦ Ver Final INKOI
              </button>
            </div>

            <!-- Cierre cinematográfico integrado con el logo INKOI -->
            <div class="hero__outro" aria-live="polite">
              <span class="hero__outro-ring"></span>
              <div class="hero__outro-logo-wrap">
                <img
                  src="${multimedia.logoBlanco}"
                  alt="Logo INKOI"
                  class="hero__outro-logo logo-blend"
                />
                <span class="hero__outro-sweep"></span>
              </div>
              <span class="hero__outro-caption">${artista.nombre}</span>
              <span class="hero__outro-sub">Blackwork • Turmero</span>
            </div>

            <div class="hero__video-bottom">
              <div class="hero__progress-meta">
                <span id="hero-video-label">Reel principal → Final INKOI</span>
                <span id="hero-video-time">00:00</span>
              </div>
              <div class="hero__progress-track">
                <div id="hero-progress-fill" class="hero__progress-fill"></div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Barra de soundtrack Old School: Limp Bizkit — Boiler -->
      <div id="audio-dock" class="audio-dock">
        <div class="container audio-dock__inner">
          <div class="audio-dock__info">
            <div class="audio-dock__vinyl" aria-hidden="true"></div>
            <div class="audio-dock__text">
              <span class="audio-dock__tag">Old School Soundtrack</span>
              <strong class="audio-dock__title">${musica.artista} — ${musica.titulo}</strong>
              <span id="audio-status" class="audio-dock__status">
                Inicializando pista de fondo...
              </span>
            </div>
          </div>

          <div class="audio-dock__controls">
            <div class="eq-bars" aria-hidden="true">
              <span></span><span></span><span></span><span></span><span></span>
            </div>

            <button
              type="button"
              class="btn btn--primary btn--sm"
              data-audio-toggle
              data-audio-style="full"
              aria-pressed="false"
            >
              <span data-icon-play>${ICONS.play}</span>
              <span data-icon-pause style="display:none">${ICONS.pause}</span>
              <span data-audio-label>Activar Audio</span>
            </button>

            <label class="audio-dock__vol" title="Volumen de la canción">
              ${ICONS.volume}
              <input
                id="audio-volume"
                type="range"
                min="0"
                max="100"
                value="${Math.round((musica.volumenInicial ?? 0.55) * 100)}"
                class="audio-dock__slider"
                aria-label="Volumen de música"
              />
            </label>
          </div>
        </div>
      </div>

      <div id="yt-audio-host" class="yt-audio-host" aria-hidden="true"></div>
    </section>
  `;
}

export function initHeroVideo() {
  const mainVideo = document.getElementById('hero-main-video');
  const frame = document.getElementById('hero-video-frame');
  const progressFill = document.getElementById('hero-progress-fill');
  const timeEl = document.getElementById('hero-video-time');
  const labelEl = document.getElementById('hero-video-label');
  const previewBtn = document.getElementById('btn-preview-outro');

  if (!mainVideo || !frame) return;

  let outroTimer = null;
  let isOutroActive = false;

  const formatSec = (sec) => {
    if (!Number.isFinite(sec)) return '00:00';
    const s = Math.floor(sec);
    const m = Math.floor(s / 60);
    const r = s % 60;
    return `${String(m).padStart(2, '0')}:${String(r).padStart(2, '0')}`;
  };

  const safePlay = (vid) => {
    if (!vid) return;
    const p = vid.play();
    if (p && typeof p.catch === 'function') {
      p.catch(() => {});
    }
  };

  const restartCycle = () => {
    isOutroActive = false;
    frame.classList.remove('is-outro-active', 'is-outro-approaching');
    if (labelEl) labelEl.textContent = 'Reel principal → Final INKOI';
    mainVideo.currentTime = 0;
    if (progressFill) progressFill.style.width = '0%';
    safePlay(mainVideo);
  };

  const triggerOutro = () => {
    if (isOutroActive) return;
    isOutroActive = true;
    frame.classList.remove('is-outro-approaching');
    frame.classList.add('is-outro-active');
    if (labelEl) labelEl.textContent = '✦ INKOI — Blackwork';
    if (progressFill) progressFill.style.width = '100%';
    mainVideo.pause();

    clearTimeout(outroTimer);
    outroTimer = setTimeout(restartCycle, 2800);
  };

  mainVideo.addEventListener('timeupdate', () => {
    if (isOutroActive || !mainVideo.duration) return;
    const pct = Math.min(100, (mainVideo.currentTime / mainVideo.duration) * 100);
    if (progressFill) progressFill.style.width = `${pct.toFixed(1)}%`;
    if (timeEl) timeEl.textContent = formatSec(mainVideo.currentTime);

    const remaining = mainVideo.duration - mainVideo.currentTime;
    if (remaining <= 1.5 && remaining > 0) {
      frame.classList.add('is-outro-approaching');
      if (labelEl) labelEl.textContent = 'Revelando logo INKOI...';
    } else {
      frame.classList.remove('is-outro-approaching');
    }
  });

  mainVideo.addEventListener('ended', triggerOutro);

  if (previewBtn) {
    previewBtn.addEventListener('click', (e) => {
      e.stopPropagation();
      triggerOutro();
    });
  }

  safePlay(mainVideo);
}
