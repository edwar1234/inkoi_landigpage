# Guía para Editar tus Datos Personales — INKOI

Toda tu información personal (números de WhatsApp, redes, dirección en Turmero, horarios, precios del cotizador, portafolio y música) se encuentra centralizada en **un solo archivo**:

```text
src/datos-personales.js
```

No necesitas tocar el HTML ni el diseño para actualizar tus datos.

---

## 1. Cómo cambiar tus números de WhatsApp

Abre `src/datos-personales.js` y busca la sección `whatsapp: [...]`:

```js
whatsapp: [
  {
    id: 'principal',
    etiqueta: 'Cotizaciones y Citas (Principal)',
    responsable: 'Jeremy Martinez — INKOI',
    numeroDisplay: '+58 412-000-0000',   // 👈 Cómo se muestra en pantalla
    numeroLimpio: '584120000000',        // 👈 Cómo lo abre WhatsApp (sin + ni espacios)
    descripcion: 'Envía tus referencias, zona y tamaño estimado.',
  },
],
```

**Regla importante para `numeroLimpio`:**
- Empieza con el código de país (`58` para Venezuela).
- Agrega tu número **SIN** el `0` inicial.
- **NO** pongas signo `+`, ni espacios, ni guiones.
- Ejemplo: si tu teléfono es `0412-555-1234` → usa `'584125551234'`.

Puedes tener 1, 2 o más números en esa lista: el cotizador, la sección de contacto y el botón flotante los mostrarán automáticamente.

---

## 2. Cómo cambiar tu nombre, biografía, dirección y horarios

En la sección `artista` de `src/datos-personales.js`:
- `nombre`: tu nombre artístico o real (`Jeremy Martinez`).
- `marca`: nombre de tu estudio/marca (`INKOI`).
- `ubicacion`: ciudad y estado (`Turmero, Estado Aragua, Venezuela`).
- `direccionEstudio`: dirección pública o nota de privacidad.
- `horarios`: tus días y horas de atención.
- `bioCorta` y `bioLarga`: los textos que aparecen en el inicio y en la sección "Sobre el Artista".

---

## 3. Cómo actualizar Instagram, TikTok, Correo y Mapa

En la sección `redes`:
- Cambia `@inkoi.tattoo` y las URLs por tus perfiles reales.
- Cambia `email` por tu correo personal o del estudio.
- Cambia `mapsUrl` por el enlace de Google Maps de tu estudio en Turmero (si quieres compartir ubicación exacta).

---

## 4. Cómo ajustar los precios del Cotizador

En la sección `cotizador`:
- Cambia `min` y `max` dentro de `tamanos` según tus precios base en dólares (`$`).
- También puedes editar los nombres o factores de `estilos`, `zonas` y `detalles`.
- Modifica `notaDeposito` con tus condiciones reales de abono y reserva.

---

## 5. Cómo agregar nuevas fotos o videos al Portafolio

1. Copia tu nueva foto o video dentro de la carpeta raíz `images/`.
2. Regístrala en `src/datos-personales.js`:
   - Para fotos, agrégala en `portafolio` indicando:
     - `src`: `'/images/nombre-archivo.jpg'`
     - `titulo`: nombre de la pieza
     - `categoria`: `'blackwork'`, `'cybersigilism'`, `'anime'` o `'estudio'`
     - `etiqueta`: texto corto que se ve sobre la foto
     - `estiloCotizador`: ID del estilo que se preselecciona al pulsar "Cotizar similar"
   - Para videos cortos, agrégalo en `reels` con `src`, `poster`, `titulo` y `subtitulo`.
   - Para cambiar el video principal del banner superior, cambia `multimedia.heroVideo`.

---

## 6. Cómo funciona la música de fondo (Limp Bizkit — Boiler)

La web tiene un sistema de **doble fuente**:

1. **Online automático (ya configurado):** usa el reproductor oficial embebido de YouTube (`qex0OjXolzc` — *Limp Bizkit — Boiler*). Solo requiere que el visitante pulse **"Activar Audio"** (por política de los navegadores no se reproduce sonido automáticamente sin un clic).
2. **Modo local / offline opcional (recomendado para cero cortes):** si tienes el archivo de audio MP3 de la canción, renómbralo a:
   ```text
   public/audio/boiler.mp3
   ```
   La página detectará automáticamente el archivo y lo reproducirá en bucle directo desde el servidor local sin depender de YouTube.

---

## 7. Cómo ejecutar y compilar la web con Vite

Abre una terminal dentro de la carpeta del proyecto y ejecuta:

```bash
# 1. Instalar dependencias (solo la primera vez)
npm install

# 2. Abrir en modo desarrollo local
npm run dev

# 3. Generar la versión lista para subir a internet (carpeta dist/)
npm run build

# 4. Probar la versión compilada en local
npm run preview
```

Al ejecutar `npm run build`, la configuración de `vite.config.js` copia automáticamente tu carpeta `images/` hacia `dist/images/`.
