/**
 * Fondo elegante negro obsidiana con ilustraciones grabadas de:
 * - Máquina de tatuaje de bobina clásica (Coil Machine)
 * - Máquina rotativa tipo Pen moderna (Rotary Pen)
 * - Botellas de tinta negra blackwork y salpicaduras
 * - Espinas cybersigilism
 * Incluye parallax sutil al hacer scroll y canvas de humo/partículas de tinta.
 */

export function renderBackgroundHTML() {
  return `
    <div class="ink-bg" aria-hidden="true">
      <!-- Máquina de tatuaje clásica de bobina -->
      <svg class="ink-bg__motif ink-bg__motif--coil" data-parallax="0.06" viewBox="0 0 420 420" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
        <!-- Frame principal -->
        <path d="M105 90 L280 90 L310 140 L300 220 L255 250 L155 250 L110 220 L95 140 Z" stroke-width="3"/>
        <path d="M125 108 L262 108 L282 146 L274 205 L242 228 L168 228 L134 205 L120 146 Z" stroke-width="1.2" opacity="0.65"/>
        <!-- Bobinas gemelas -->
        <rect x="140" y="128" width="52" height="84" rx="6" stroke-width="2.2"/>
        <rect x="208" y="128" width="52" height="84" rx="6" stroke-width="2.2"/>
        <path d="M140 142 H192 M140 156 H192 M140 170 H192 M140 184 H192 M140 198 H192" opacity="0.6"/>
        <path d="M208 142 H260 M208 156 H260 M208 170 H260 M208 184 H260 M208 198 H260" opacity="0.6"/>
        <!-- Armature bar y resorte -->
        <path d="M115 80 L250 58 L265 72 L120 96 Z" stroke-width="2.2"/>
        <circle cx="132" cy="70" r="10"/>
        <path d="M268 70 L325 46" stroke-width="2.2"/>
        <circle cx="332" cy="43" r="8"/>
        <!-- Capacitor -->
        <rect x="268" y="160" width="20" height="46" rx="9" stroke-width="1.8"/>
        <!-- Grip y tubo -->
        <path d="M174 250 L216 250 L212 315 L178 315 Z" stroke-width="2.5"/>
        <path d="M176 266 H214 M176 280 H214 M177 294 H213 M178 308 H212" opacity="0.65"/>
        <!-- Tip y aguja -->
        <path d="M185 315 L205 315 L199 362 L191 362 Z" stroke-width="2"/>
        <line x1="195" y1="362" x2="195" y2="404" stroke-width="1.8"/>
        <circle cx="195" cy="406" r="2.2" fill="currentColor"/>
        <!-- Cable clip cord -->
        <path d="M110 175 C52 175 40 245 78 295 C106 332 68 380 28 398" stroke-dasharray="6 5" opacity="0.5"/>
      </svg>

      <!-- Máquina rotativa tipo Pen -->
      <svg class="ink-bg__motif ink-bg__motif--rotary" data-parallax="-0.08" viewBox="0 0 360 440" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
        <!-- Cuerpo superior / motor -->
        <rect x="135" y="28" width="90" height="42" rx="16" stroke-width="2.6"/>
        <path d="M150 42 H210 M150 54 H210" opacity="0.55"/>
        <rect x="128" y="70" width="104" height="128" rx="18" stroke-width="2.8"/>
        <path d="M142 96 H218 M142 114 H218 M142 162 H218 M142 178 H218" opacity="0.5"/>
        <!-- Anillo de voltaje -->
        <circle cx="180" cy="138" r="20" stroke-width="2"/>
        <circle cx="180" cy="138" r="8" stroke-width="1.4"/>
        <!-- Grip ergonómico -->
        <path d="M134 198 L226 198 L218 296 L142 296 Z" stroke-width="2.8"/>
        <path d="M142 216 L218 216 M144 234 L216 234 M145 252 L215 252 M147 270 L213 270" opacity="0.6"/>
        <path d="M164 198 V296 M196 198 V296" opacity="0.35"/>
        <!-- Cartucho -->
        <path d="M154 296 L206 296 L194 358 L166 358 Z" stroke-width="2.2"/>
        <path d="M170 358 L190 358 L184 396 L176 396 Z" stroke-width="1.8"/>
        <line x1="180" y1="396" x2="180" y2="426" stroke-width="1.8"/>
        <!-- Halo técnico -->
        <circle cx="180" cy="215" r="145" stroke-dasharray="4 10" stroke-width="1" opacity="0.4"/>
      </svg>

      <!-- Botellas de tinta negra y caps -->
      <svg class="ink-bg__motif ink-bg__motif--inkbottle" data-parallax="-0.05" viewBox="0 0 340 340" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
        <!-- Botella principal -->
        <path d="M112 70 L168 70 L168 96 L188 128 L188 282 A16 16 0 0 1 172 298 H108 A16 16 0 0 1 92 282 V128 L112 96 Z" stroke-width="2.6"/>
        <path d="M126 42 L154 42 L160 70 H120 Z" stroke-width="2.2"/>
        <!-- Etiqueta -->
        <rect x="104" y="156" width="72" height="92" rx="4" stroke-width="1.6"/>
        <path d="M114 176 H166 M114 192 H152 M114 214 H166 M114 228 H144" opacity="0.65"/>
        <!-- Gota escurriendo -->
        <path d="M188 164 C198 182 198 205 188 205" stroke-width="1.8"/>
        <circle cx="195" cy="222" r="4" fill="currentColor" opacity="0.6"/>
        <!-- Botella pequeña secundaria -->
        <path d="M226 150 L262 150 L262 168 L278 190 L278 286 A10 10 0 0 1 268 296 H220 A10 10 0 0 1 210 286 V190 L226 168 Z" stroke-width="2.2" opacity="0.8"/>
        <rect x="234" y="128" width="20" height="22" rx="3" stroke-width="1.8" opacity="0.8"/>
        <rect x="220" y="210" width="48" height="58" rx="3" stroke-width="1.4" opacity="0.65"/>
        <!-- Ink caps -->
        <path d="M36 276 L72 276 L68 298 L40 298 Z" stroke-width="1.8"/>
        <ellipse cx="54" cy="276" rx="18" ry="5" fill="currentColor" opacity="0.35"/>
        <path d="M286 280 L316 280 L312 298 L290 298 Z" stroke-width="1.8"/>
        <ellipse cx="301" cy="280" rx="15" ry="4" fill="currentColor" opacity="0.35"/>
        <line x1="16" y1="300" x2="326" y2="300" stroke-width="1" opacity="0.45"/>
      </svg>

      <!-- Salpicadura de tinta crimson -->
      <svg class="ink-bg__motif ink-bg__motif--splatter" data-parallax="0.04" viewBox="0 0 400 320" fill="currentColor">
        <path d="M180 120c28-24 72-10 82 24 8 28-14 62-44 74-26 10-64 8-82-16-22-28-6-72 22-86 8-4 16 10 22 4Z" opacity="0.55"/>
        <circle cx="96" cy="96" r="14" opacity="0.5"/>
        <circle cx="72" cy="130" r="6" opacity="0.45"/>
        <circle cx="294" cy="86" r="11" opacity="0.5"/>
        <circle cx="322" cy="118" r="5" opacity="0.4"/>
        <circle cx="268" cy="240" r="16" opacity="0.45"/>
        <circle cx="310" cy="252" r="7" opacity="0.4"/>
        <circle cx="132" cy="250" r="9" opacity="0.45"/>
        <path d="M168 205c2 26-8 56-6 78 1 12 10 10 11-2 2-20 4-50 8-76Z" opacity="0.5"/>
        <path d="M226 196c4 22-2 46 2 64 2 10 9 7 9-4 0-18-2-40 2-60Z" opacity="0.45"/>
      </svg>

      <!-- Ornamento cybersigilism -->
      <svg class="ink-bg__motif ink-bg__motif--thorns" data-parallax="-0.04" viewBox="0 0 320 260" fill="none" stroke="currentColor" stroke-width="2">
        <path d="M160 12 C172 68 206 104 290 124 C206 142 174 176 160 248 C146 176 114 142 30 124 C114 104 148 68 160 12 Z"/>
        <path d="M160 54 C166 90 184 112 232 124 C184 136 166 158 160 198 C154 158 136 136 88 124 C136 112 154 90 160 54 Z" opacity="0.6"/>
        <path d="M74 44 L126 96 M246 44 L194 96 M74 204 L126 152 M246 204 L194 152" opacity="0.45"/>
      </svg>

      <div class="ink-bg__vignette"></div>
    </div>
  `;
}

export function initBackgroundEffects() {
  // Fondo SVG estático optimizado en GPU: 0 loops rAF y 0 recálculos en scroll.
}
