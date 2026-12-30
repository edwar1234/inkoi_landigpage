/**
 * Motor de audio old-school: Limp Bizkit — Boiler.
 *
 * Doble fuente automática:
 * 1. Si existe un archivo MP3 REAL en `/audio/boiler.mp3` (verificando
 *    `res.ok` Y que el `content-type` comience con `audio/`), se reproduce
 *    mediante `<audio loop>` nativo.
 * 2. Si no hay MP3 local, carga YouTube IFrame API y reproduce el video
 *    oficial (`qex0OjXolzc`) en segundo plano.
 */

export function initAudioPlayer(musicaConfig) {
  const dock = document.getElementById('audio-dock');
  const toggleButtons = Array.from(document.querySelectorAll('[data-audio-toggle]'));
  const volumeSlider = document.getElementById('audio-volume');
  const statusEl = document.getElementById('audio-status');
  const ytHost = document.getElementById('yt-audio-host');

  if (!dock || toggleButtons.length === 0) return;

  let mode = 'probing'; // 'local' | 'youtube' | 'fallback'
  let isPlaying = false;
  let volume = Math.max(0, Math.min(1, musicaConfig.volumenInicial ?? 0.55));
  let localAudio = null;
  let ytPlayer = null;
  let ytReady = false;
  let ytPendingPlay = false;

  if (volumeSlider) {
    volumeSlider.value = String(Math.round(volume * 100));
  }

  const updateStatus = (htmlText) => {
    if (statusEl) {
      statusEl.innerHTML = htmlText;
    }
  };

  const syncUI = () => {
    dock.classList.toggle('is-playing', isPlaying);
    for (const btn of toggleButtons) {
      btn.classList.toggle('is-active', isPlaying);
      btn.setAttribute('aria-pressed', String(isPlaying));
      const label = btn.querySelector('[data-audio-label]');
      if (label) {
        if (btn.dataset.audioStyle === 'compact') {
          label.textContent = isPlaying ? 'Boiler: ON' : 'Boiler';
        } else {
          label.textContent = isPlaying ? 'Pausar Audio' : 'Activar Audio';
        }
      }
      const playIcon = btn.querySelector('[data-icon-play]');
      const pauseIcon = btn.querySelector('[data-icon-pause]');
      if (playIcon && pauseIcon) {
        playIcon.style.display = isPlaying ? 'none' : 'block';
        pauseIcon.style.display = isPlaying ? 'block' : 'none';
      }
    }
  };

  const setVolume = (val) => {
    volume = Math.max(0, Math.min(1, val));
    if (localAudio) {
      localAudio.volume = volume;
    }
    if (ytPlayer && ytReady && typeof ytPlayer.setVolume === 'function') {
      ytPlayer.setVolume(Math.round(volume * 100));
    }
  };

  const showYouTubeFallback = (msg = 'Reproducción embebida bloqueada o sin conexión.') => {
    mode = 'fallback';
    isPlaying = false;
    syncUI();
    updateStatus(
      `${msg} <a href="${musicaConfig.youtubeUrl}" target="_blank" rel="noopener noreferrer">Escuchar en YouTube ↗</a>`,
    );
  };

  const loadYouTubeAPI = () =>
    new Promise((resolve, reject) => {
      if (window.YT && typeof window.YT.Player === 'function') {
        resolve(window.YT);
        return;
      }

      const prevReady = window.onYouTubeIframeAPIReady;
      const timer = setTimeout(() => reject(new Error('YouTube API timeout')), 12000);

      window.onYouTubeIframeAPIReady = () => {
        clearTimeout(timer);
        if (typeof prevReady === 'function') prevReady();
        resolve(window.YT);
      };

      if (!document.querySelector('script[src*="youtube.com/iframe_api"]')) {
        const script = document.createElement('script');
        script.src = 'https://www.youtube.com/iframe_api';
        script.async = true;
        script.onerror = () => {
          clearTimeout(timer);
          reject(new Error('YouTube script failed'));
        };
        document.head.appendChild(script);
      }
    });

  const ensureYouTubePlayer = async () => {
    if (ytPlayer) return;
    if (!ytHost) return;

    updateStatus('Conectando soundtrack oficial (YouTube)...');
    try {
      const YT = await loadYouTubeAPI();
      ytPlayer = new YT.Player(ytHost, {
        height: '1',
        width: '1',
        videoId: musicaConfig.youtubeId,
        playerVars: {
          autoplay: 0,
          controls: 0,
          disablekb: 1,
          fs: 0,
          loop: 1,
          modestbranding: 1,
          playsinline: 1,
          playlist: musicaConfig.youtubeId,
          rel: 0,
        },
        events: {
          onReady: (ev) => {
            ytReady = true;
            ev.target.setVolume(Math.round(volume * 100));
            if (ytPendingPlay) {
              ytPendingPlay = false;
              ev.target.playVideo();
            } else {
              updateStatus('Listo • Pulsa "Activar Audio" para sentir el flow old school');
            }
          },
          onStateChange: (ev) => {
            if (ev.data === YT.PlayerState.PLAYING) {
              isPlaying = true;
              updateStatus(`Sonando ahora • ${musicaConfig.artista} — ${musicaConfig.titulo}`);
              syncUI();
            } else if (
              ev.data === YT.PlayerState.PAUSED ||
              ev.data === YT.PlayerState.ENDED
            ) {
              isPlaying = false;
              updateStatus('En pausa • Pulsa para reanudar Boiler');
              syncUI();
            }
          },
          onError: (ev) => {
            const code = ev?.data;
            if (code === 101 || code === 150) {
              showYouTubeFallback('YouTube restringe embeber esta pista en este entorno.');
            } else {
              showYouTubeFallback('No se pudo cargar el stream de audio.');
            }
          },
        },
      });
    } catch {
      showYouTubeFallback('Sin conexión con YouTube.');
    }
  };

  // Detectar si existe un archivo MP3 local válido en public/audio/boiler.mp3
  const probeLocalAudio = async () => {
    try {
      const res = await fetch(musicaConfig.archivoLocal, { method: 'HEAD' });
      const contentType = (res.headers.get('content-type') || '').toLowerCase();
      // Importante: Vite devuelve text/html (index.html) con 200 para rutas inexistentes
      if (res.ok && contentType.startsWith('audio/')) {
        mode = 'local';
        localAudio = new Audio(musicaConfig.archivoLocal);
        localAudio.loop = true;
        localAudio.preload = 'metadata';
        localAudio.volume = volume;
        localAudio.addEventListener('play', () => {
          isPlaying = true;
          updateStatus(`Audio local • ${musicaConfig.artista} — ${musicaConfig.titulo}`);
          syncUI();
        });
        localAudio.addEventListener('pause', () => {
          isPlaying = false;
          updateStatus('En pausa • Pulsa para reanudar Boiler');
          syncUI();
        });
        updateStatus('Audio local detectado • Pulsa "Activar Audio"');
        return;
      }
    } catch {
      // Continuar con YouTube fallback
    }

    mode = 'youtube';
    updateStatus('Pulsa "Activar Audio" para reproducir Boiler (Limp Bizkit)');
    // Diferir la carga de YouTube IFrame API hasta que el navegador esté inactivo
    // para no frenar el arranque visual ni el video principal.
    if (navigator.onLine) {
      const preload = () => {
        if (!ytPlayer) ensureYouTubePlayer();
      };
      if (typeof window.requestIdleCallback === 'function') {
        window.requestIdleCallback(preload, { timeout: 2500 });
      } else {
        setTimeout(preload, 1500);
      }
    }
  };

  const handleToggle = async () => {
    if (mode === 'local' && localAudio) {
      if (localAudio.paused) {
        try {
          await localAudio.play();
        } catch {
          updateStatus('Pulsa nuevamente para permitir la reproducción.');
        }
      } else {
        localAudio.pause();
      }
      return;
    }

    if (mode === 'fallback') {
      window.open(musicaConfig.youtubeUrl, '_blank', 'noopener,noreferrer');
      return;
    }

    // Modo YouTube
    if (!ytPlayer) {
      ytPendingPlay = true;
      await ensureYouTubePlayer();
      return;
    }

    if (!ytReady) {
      ytPendingPlay = true;
      updateStatus('Preparando audio...');
      return;
    }

    if (isPlaying) {
      ytPlayer.pauseVideo();
    } else {
      ytPlayer.setVolume(Math.round(volume * 100));
      ytPlayer.playVideo();
      isPlaying = true;
      updateStatus(`Sonando ahora • ${musicaConfig.artista} — ${musicaConfig.titulo}`);
      syncUI();
    }
  };

  for (const btn of toggleButtons) {
    btn.addEventListener('click', handleToggle);
  }

  if (volumeSlider) {
    volumeSlider.addEventListener('input', (e) => {
      const val = Number(e.target.value) / 100;
      setVolume(val);
    });
  }

  syncUI();
  probeLocalAudio();
}
