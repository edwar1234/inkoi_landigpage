/**
 * Cursor personalizado con forma de máquina de tatuaje.
 * - Solo se activa en dispositivos con puntero fino (mouse/trackpad).
 * - La punta de la aguja está calibrada en (0, 0) para precisión total al hacer clic.
 * - Al hacer clic: vibra brevemente y suelta un estallido de gotas de tinta.
 * - Se oculta automáticamente sobre campos de texto para escribir cómodo.
 * - Incluye toggle ON/OFF persistido en localStorage.
 */

const STORAGE_KEY = 'inkoi_tattoo_cursor_enabled';

export function initTattooCursor() {
  const isFinePointer = window.matchMedia('(hover: hover) and (pointer: fine)').matches;
  const toggleBtns = () => Array.from(document.querySelectorAll('[data-cursor-toggle]'));

  if (!isFinePointer) {
    for (const btn of toggleBtns()) {
      btn.style.display = 'none';
    }
    return;
  }

  let enabled = localStorage.getItem(STORAGE_KEY) !== 'false';

  const cursorEl = document.createElement('div');
  cursorEl.id = 'tattoo-cursor';
  cursorEl.className = 'tattoo-cursor';
  cursorEl.setAttribute('aria-hidden', 'true');
  cursorEl.innerHTML = `
    <span class="tattoo-cursor__spark"></span>
    <svg class="tattoo-cursor__machine" viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg">
      <!-- Aguja fina cuyo extremo toca exactamente (0, 0) -->
      <line x1="0" y1="0" x2="17" y2="17" stroke="#f3efe6" stroke-width="1.6" stroke-linecap="round"/>
      <circle cx="0.6" cy="0.6" r="1.4" fill="#e11d2e"/>
      <!-- Punta / Tip metálico -->
      <path d="M13 13 L21 15 L15 21 Z" fill="#c8c8d0" stroke="#050506" stroke-width="1"/>
      <!-- Grip cilíndrico -->
      <path d="M15 21 L21 15 L32 26 L26 32 Z" fill="#1b1b22" stroke="#c8c8d0" stroke-width="1.2"/>
      <line x1="18.5" y1="24.5" x2="24.5" y2="18.5" stroke="#8b8b96" stroke-width="1"/>
      <line x1="21.5" y1="27.5" x2="27.5" y2="21.5" stroke="#8b8b96" stroke-width="1"/>
      <!-- Cuerpo de máquina de tatuaje -->
      <path d="M26 32 L32 26 L44 21 L52 29 L47 41 L35 50 L25 40 Z" fill="#0e0e13" stroke="#f3efe6" stroke-width="1.4"/>
      <!-- Bobinas gemelas metálicas -->
      <rect x="33" y="29" width="11" height="7" rx="2" transform="rotate(45 38.5 32.5)" fill="#2b2b34" stroke="#c8c8d0" stroke-width="1"/>
      <rect x="28" y="34" width="11" height="7" rx="2" transform="rotate(45 33.5 37.5)" fill="#b91c28" stroke="#f3efe6" stroke-width="0.9"/>
      <!-- Resorte / Armature bar -->
      <path d="M23 14 L42 12 L48 18" stroke="#c8c8d0" stroke-width="1.6" stroke-linecap="round"/>
      <circle cx="48" cy="18" r="2.2" fill="#e11d2e"/>
      <!-- Conector posterior -->
      <path d="M47 41 L57 51" stroke="#8b8b96" stroke-width="2" stroke-linecap="round"/>
      <circle cx="57" cy="51" r="2.3" fill="#c8c8d0"/>
    </svg>
  `;
  document.body.appendChild(cursorEl);

  const syncState = () => {
    document.body.classList.toggle('custom-cursor-active', enabled);
    cursorEl.style.display = enabled ? 'block' : 'none';
    for (const btn of toggleBtns()) {
      btn.classList.toggle('is-active', enabled);
      const label = btn.querySelector('[data-cursor-label]');
      if (label) {
        label.textContent = enabled ? 'Cursor: ON' : 'Cursor: OFF';
      }
      btn.setAttribute('aria-pressed', String(enabled));
    }
  };

  syncState();

  let isTextField = false;
  let isVisible = false;

  const interactiveSelector =
    'a, button, [role="button"], label, .gallery-item, .reel-card, .filter-btn, .option-pill, .size-card, .detail-card, .cursor-target';
  const textSelector = 'input, textarea, select';

  // Seguimiento 1:1 directo sin loop rAF ni lerp (0ms de delay, 0% CPU en reposo)
  window.addEventListener(
    'pointermove',
    (e) => {
      if (!enabled) return;
      cursorEl.style.transform = `translate3d(${e.clientX}px, ${e.clientY}px, 0)`;
      if (!isVisible && !isTextField) {
        isVisible = true;
        cursorEl.classList.add('is-visible');
      }
    },
    { passive: true },
  );

  // Delegación ligera de estado hover/input solo cuando cambia el elemento bajo el cursor
  document.addEventListener(
    'pointerover',
    (e) => {
      if (!enabled) return;
      const target = e.target;
      if (!(target instanceof Element)) return;
      isTextField = Boolean(target.closest(textSelector));
      cursorEl.classList.toggle('is-visible', !isTextField);
      isVisible = !isTextField;
      cursorEl.classList.toggle('is-hovering', Boolean(target.closest(interactiveSelector)));
    },
    { passive: true },
  );

  document.addEventListener('pointerleave', () => {
    isVisible = false;
    cursorEl.classList.remove('is-visible');
  });

  const spawnInkBurst = (x, y) => {
    const burst = document.createElement('div');
    burst.className = 'ink-burst';
    burst.style.left = `${x}px`;
    burst.style.top = `${y}px`;

    const ring = document.createElement('span');
    ring.className = 'ink-burst__ring';
    burst.appendChild(ring);

    const dropCount = 7;
    for (let i = 0; i < dropCount; i += 1) {
      const drop = document.createElement('span');
      drop.className = 'ink-burst__drop';
      const angle = (Math.PI * 2 * i) / dropCount + (Math.random() - 0.5) * 0.4;
      const dist = 16 + Math.random() * 20;
      drop.style.setProperty('--dx', `${Math.cos(angle) * dist}px`);
      drop.style.setProperty('--dy', `${Math.sin(angle) * dist}px`);
      drop.style.setProperty('--drop-color', i % 2 === 0 ? '#e11d2e' : '#f3efe6');
      burst.appendChild(drop);
    }

    document.body.appendChild(burst);
    setTimeout(() => burst.remove(), 550);
  };

  window.addEventListener('pointerdown', (e) => {
    if (!enabled || isTextField) return;
    cursorEl.classList.remove('is-buzzing');
    void cursorEl.offsetWidth;
    cursorEl.classList.add('is-buzzing');
    spawnInkBurst(e.clientX, e.clientY);
  });

  // Toggle buttons (navbar & footer)
  document.addEventListener('click', (e) => {
    const btn = e.target instanceof Element ? e.target.closest('[data-cursor-toggle]') : null;
    if (!btn) return;
    enabled = !enabled;
    localStorage.setItem(STORAGE_KEY, String(enabled));
    syncState();
  });
}
