/**
 * =============================================================================
 *  INKOI — ARCHIVO DE INFORMACIÓN PERSONAL Y CONFIGURACIÓN
 * =============================================================================
 *  ✏️ EDITA SOLO ESTE ARCHIVO para actualizar tus datos en toda la página:
 *     - Nombre, biografía, ubicación y horarios
 *     - Números de WhatsApp (puedes tener 1, 2 o más líneas)
 *     - Redes sociales (Instagram, TikTok, correo, Google Maps)
 *     - Precios base del cotizador
 *     - Fotos del portafolio y videos (reels)
 *     - Canción de fondo (Limp Bizkit — Boiler)
 *
 *  📘 Lee también el archivo `INSTRUCCIONES_DATOS.md` en la raíz del proyecto
 *     para ver una guía paso a paso de cómo cambiar cada dato.
 * =============================================================================
 */

export const DATOS_PERSONALES = {
  // ---------------------------------------------------------------------------
  // ✏️ EDITA AQUÍ: Datos principales del tatuador y estudio
  // ---------------------------------------------------------------------------
  artista: {
    nombre: 'Jeremy Martinez',
    marca: 'INKOI',
    titulo: 'Tatuador Emergente — Especialista en Blackwork',
    lema: 'Tinta negra pura, contraste brutal y trazos hechos para la piel.',
    ubicacion: 'Turmero, Estado Aragua, Venezuela',
    // Cambia esto si quieres mostrar una referencia exacta o dejarlo privado hasta confirmar cita
    direccionEstudio:
      'Turmero, Edo. Aragua (Dirección exacta enviada al confirmar tu cita)',
    horarios: 'Lunes a Sábado • 10:00 AM – 7:00 PM (Previa cita)',
    bioCorta:
      'Blackwork, cybersigilism y dark anime desde Turmero. Piezas personalizadas en tinta negra sólida con precisión de aguja y estética old school.',
    bioLarga: [
      'Soy Jeremy Martinez, tatuador emergente radicado en Turmero, Estado Aragua, y mente detrás de INKOI. Mi trabajo se enfoca en el blackwork de alto contraste: desde piezas oscuras y visceralmente detalladas hasta flujos orgánicos de cybersigilism que se adaptan a la anatomía del cuerpo.',
      'Cada tatuaje nace como una pieza única. Trabajo líneas limpias, sombreados tipo pepper shading y saturación negra sólida para asegurar que tu tatuaje envejezca con fuerza y presencia en la piel.',
      'Atención bajo estrictas normas de bioseguridad, materiales 100% desechables y asesoría directa desde tu idea inicial hasta la curación final.',
    ],
    estadisticas: [
      { valor: '100%', etiqueta: 'Blackwork & Tinta Negra' },
      { valor: '1 : 1', etiqueta: 'Diseño Personalizado' },
      { valor: '100%', etiqueta: 'Material Desechable' },
      { valor: 'Turmero', etiqueta: 'Edo. Aragua' },
    ],
    pilares: [
      {
        titulo: 'Bioseguridad Total',
        texto: 'Cartuchos nuevos sellados, barreras estériles y desinfección en cada sesión.',
      },
      {
        titulo: 'Piezas Personalizadas',
        texto: 'Adaptamos tu idea, flash o referencia a la forma y movimiento de tu cuerpo.',
      },
      {
        titulo: 'Estética Old School & Dark',
        texto: 'Contraste profundo en negro puro, líneas sólidas y sombreado texturizado.',
      },
    ],
  },

  // ---------------------------------------------------------------------------
  // ✏️ EDITA AQUÍ: Números de WhatsApp
  //    IMPORTANTE para `numeroLimpio`:
  //    - Coloca el código de país (Venezuela = 58) + tu número SIN el 0 inicial
  //    - SIN signos +, SIN espacios y SIN guiones
  //    Ejemplo: si tu número es 0412-555-1234 -> numeroLimpio: '584125551234'
  // ---------------------------------------------------------------------------
  whatsapp: [
    {
      id: 'principal',
      etiqueta: 'Cotizaciones y Citas (Principal)',
      responsable: 'Jeremy Martinez — INKOI',
      numeroDisplay: '+58 412-000-0000',
      numeroLimpio: '584120000000',
      descripcion:
        'Envía tus referencias, zona del cuerpo y tamaño estimado para recibir tu cotización.',
    },
    {
      id: 'secundario',
      etiqueta: 'Agenda y Consultas (Secundario)',
      responsable: 'Atención Estudio INKOI',
      numeroDisplay: '+58 414-000-0000',
      numeroLimpio: '584140000000',
      descripcion:
        'Disponibilidad de fechas, dudas de cuidado, abonos y seguimiento de sesiones.',
    },
  ],

  // ---------------------------------------------------------------------------
  // ✏️ EDITA AQUÍ: Redes sociales, correo y mapa
  // ---------------------------------------------------------------------------
  redes: {
    instagram: {
      usuario: '@inkoi.tattoo',
      url: 'https://instagram.com/inkoi.tattoo',
    },
    tiktok: {
      usuario: '@inkoi.tattoo',
      url: 'https://tiktok.com/@inkoi.tattoo',
    },
    email: 'contacto@inkoi.studio',
    mapsUrl: 'https://maps.google.com/?q=Turmero+Aragua+Venezuela',
  },

  // ---------------------------------------------------------------------------
  // ✏️ EDITA AQUÍ: Música de fondo (Limp Bizkit — Boiler)
  //    - Si colocas un archivo MP3 real en `public/audio/boiler.mp3`, la web lo
  //      reproducirá directamente (100% offline/local y sin anuncios).
  //    - Si no existe ese archivo, la web usa el stream oficial de YouTube.
  // ---------------------------------------------------------------------------
  musica: {
    titulo: 'Boiler',
    artista: 'Limp Bizkit',
    album: 'Chocolate Starfish and the Hot Dog Flavored Water (2000)',
    archivoLocal: '/audio/boiler.mp3',
    youtubeId: 'qex0OjXolzc',
    youtubeUrl: 'https://www.youtube.com/watch?v=qex0OjXolzc',
    volumenInicial: 0.55,
  },

  // ---------------------------------------------------------------------------
  // ✏️ EDITA AQUÍ: Multimedia principal (videos y logos en la carpeta /images)
  // ---------------------------------------------------------------------------
  multimedia: {
    heroVideo: '/images/v5.mp4',
    heroPoster: '/images/1.jpeg',
    logoBlanco: '/images/logo.png',
    logoOscuro: '/images/logo2.png',
    avatarIlustrado: '/images/logo3.webp',
    retratoArtista: '/images/2.jpeg',
    fotoEstudio: '/images/1.jpeg',
  },

  // ---------------------------------------------------------------------------
  // ✏️ EDITA AQUÍ: Especialidades mostradas en la sección de servicios
  // ---------------------------------------------------------------------------
  especialidades: [
    {
      icono: 'skull',
      titulo: 'Dark Blackwork',
      descripcion:
        'Cráneos, demonios, fauna oscura y composiciones agresivas de alto impacto en negro sólido y alto contraste.',
      etiqueta: 'Firma INKOI',
    },
    {
      icono: 'sigil',
      titulo: 'Cybersigilism & Neo-Tribal',
      descripcion:
        'Trazos orgánicos, espinas afiladas y flujos geométricos freehand diseñados directamente para tu anatomía.',
      etiqueta: 'Freehand',
    },
    {
      icono: 'machine',
      titulo: 'Anime & Dark Pop',
      descripcion:
        'Personajes oscuros y paneles de manga reinterpretados en tinta negra con textura, peso y carácter.',
      etiqueta: 'Custom',
    },
    {
      icono: 'ink',
      titulo: 'Fine Line & Pepper Shading',
      descripcion:
        'Líneas limpias, puntillismo y degradados granulados con estética old school y profundidad real.',
      etiqueta: 'Detalle',
    },
  ],

  // ---------------------------------------------------------------------------
  // ✏️ EDITA AQUÍ: Precios y opciones del cotizador interactivo
  //    Ajusta `min` y `max` según tus tarifas reales en dólares ($).
  // ---------------------------------------------------------------------------
  cotizador: {
    moneda: '$',
    notaDeposito:
      'Para apartar fecha se requiere abono previo. El precio final es referencial y se confirma por WhatsApp al revisar referencia, complejidad y anatomía.',
    estilos: [
      { id: 'dark-blackwork', nombre: 'Dark Blackwork', factor: 1.0 },
      { id: 'cybersigilism', nombre: 'Cybersigilism / Neo-Tribal', factor: 1.05 },
      { id: 'anime-dark', nombre: 'Anime & Dark Pop', factor: 1.08 },
      { id: 'fine-dotwork', nombre: 'Fine Blackwork & Dotwork', factor: 1.0 },
      { id: 'freehand-cover', nombre: 'Freehand / Cover-up', factor: 1.2 },
    ],
    zonas: [
      { id: 'antebrazo', nombre: 'Antebrazo', factor: 1.0 },
      { id: 'brazo-hombro', nombre: 'Brazo / Hombro', factor: 1.05 },
      { id: 'pierna-rodilla', nombre: 'Pierna / Rodilla', factor: 1.15 },
      { id: 'pecho-costillas', nombre: 'Pecho / Costillas', factor: 1.2 },
      { id: 'espalda', nombre: 'Espalda', factor: 1.15 },
      { id: 'cuello-mano', nombre: 'Cuello / Mano', factor: 1.18 },
      { id: 'otra', nombre: 'Otra zona', factor: 1.05 },
    ],
    tamanos: [
      { id: 'mini', nombre: 'Mini', medida: '5 – 8 cm', min: 30, max: 45 },
      { id: 'pequeno', nombre: 'Pequeño', medida: '9 – 14 cm', min: 50, max: 75 },
      { id: 'mediano', nombre: 'Mediano', medida: '15 – 22 cm', min: 80, max: 120 },
      { id: 'grande', nombre: 'Grande', medida: '23 – 35 cm', min: 130, max: 200 },
      {
        id: 'manga',
        nombre: 'Pieza Completa / Manga',
        medida: '+35 cm',
        min: 220,
        max: 350,
      },
    ],
    detalles: [
      {
        id: 'linea',
        nombre: 'Línea & Puntillismo',
        desc: 'Trazos limpios y sombras suaves',
        factor: 1.0,
      },
      {
        id: 'pepper',
        nombre: 'Pepper Shading',
        desc: 'Textura granulada de alto contraste',
        factor: 1.15,
      },
      {
        id: 'solido',
        nombre: 'Blackwork Sólido',
        desc: 'Relleno negro de alta densidad',
        factor: 1.3,
      },
    ],
  },

  // ---------------------------------------------------------------------------
  // ✏️ EDITA AQUÍ: Portafolio de fotos y diseños (carpeta /images)
  //    Categorías válidas: 'blackwork' | 'cybersigilism' | 'anime' | 'estudio'
  // ---------------------------------------------------------------------------
  portafolio: [
    {
      src: '/images/8.png',
      titulo: 'Mandíbula Demoníaca en Rodilla',
      categoria: 'blackwork',
      etiqueta: 'Dark Blackwork',
      estiloCotizador: 'dark-blackwork',
      destacado: true,
    },
    {
      src: '/images/55.png',
      titulo: 'Cybersigilism Hombro Negro Sólido',
      categoria: 'cybersigilism',
      etiqueta: 'Cybersigilism',
      estiloCotizador: 'cybersigilism',
      destacado: true,
    },
    {
      src: '/images/44.png',
      titulo: 'Igris — Solo Leveling',
      categoria: 'anime',
      etiqueta: 'Anime & Dark Pop',
      estiloCotizador: 'anime-dark',
      destacado: true,
    },
    {
      src: '/images/33.png',
      titulo: 'Cráneo, Serpiente y Daga',
      categoria: 'blackwork',
      etiqueta: 'Dark Blackwork',
      estiloCotizador: 'dark-blackwork',
      destacado: false,
    },
    {
      src: '/images/4.jpeg',
      titulo: 'Golondrina y Espada — Luz Oscura',
      categoria: 'blackwork',
      etiqueta: 'Dark Blackwork',
      estiloCotizador: 'fine-dotwork',
      destacado: false,
    },
    {
      src: '/images/11.png',
      titulo: 'The Lich — Dark Blackwork',
      categoria: 'anime',
      etiqueta: 'Anime & Dark Pop',
      estiloCotizador: 'anime-dark',
      destacado: false,
    },
    {
      src: '/images/2.jpeg',
      titulo: 'Jeremy Martinez — En Cabina',
      categoria: 'estudio',
      etiqueta: 'En Sesión',
      estiloCotizador: 'dark-blackwork',
      destacado: false,
    },
    {
      src: '/images/66.png',
      titulo: 'Mano Esquelética y Rosa',
      categoria: 'blackwork',
      etiqueta: 'Fine Blackwork',
      estiloCotizador: 'fine-dotwork',
      destacado: false,
    },
    {
      src: '/images/7.png',
      titulo: 'Gengar — Pepper Shading',
      categoria: 'anime',
      etiqueta: 'Anime & Dark Pop',
      estiloCotizador: 'anime-dark',
      destacado: false,
    },
    {
      src: '/images/9.png',
      titulo: 'Detalle Rodilla Blackwork',
      categoria: 'blackwork',
      etiqueta: 'Dark Blackwork',
      estiloCotizador: 'dark-blackwork',
      destacado: false,
    },
    {
      src: '/images/1.jpeg',
      titulo: 'Sesión en Estudio INKOI',
      categoria: 'estudio',
      etiqueta: 'En Sesión',
      estiloCotizador: 'dark-blackwork',
      destacado: false,
    },
    {
      src: '/images/22.png',
      titulo: 'Bill Cipher — Stipple & Linework',
      categoria: 'anime',
      etiqueta: 'Anime & Dark Pop',
      estiloCotizador: 'fine-dotwork',
      destacado: false,
    },
    {
      src: '/images/6.jpeg',
      titulo: 'Golondrina y Espada — Detalle',
      categoria: 'blackwork',
      etiqueta: 'Fine Blackwork',
      estiloCotizador: 'fine-dotwork',
      destacado: false,
    },
    {
      src: '/images/3.jpeg',
      titulo: 'Proceso B&W en Cabina',
      categoria: 'estudio',
      etiqueta: 'En Sesión',
      estiloCotizador: 'dark-blackwork',
      destacado: false,
    },
    {
      src: '/images/5.jpeg',
      titulo: 'Precisión en Antebrazo',
      categoria: 'estudio',
      etiqueta: 'En Sesión',
      estiloCotizador: 'dark-blackwork',
      destacado: false,
    },
  ],

  // ---------------------------------------------------------------------------
  // ✏️ EDITA AQUÍ: Videos del proceso (Reels en carpeta /images)
  // ---------------------------------------------------------------------------
  reels: [
    {
      src: '/images/v4.mp4',
      poster: '/images/55.png',
      titulo: 'Cybersigilism + Kanji 光',
      subtitulo: 'Hombro y espalda • Máquina rotativa',
    },
    {
      src: '/images/v2.mp4',
      poster: '/images/1.jpeg',
      titulo: 'Sesión Nocturna INKOI',
      subtitulo: 'Blackwork en cabina • Turmero',
    },
    {
      src: '/images/v3.mp4',
      poster: '/images/3.jpeg',
      titulo: 'Del Marcador al Negro Sólido',
      subtitulo: 'Proceso freehand cybersigilism',
    },
    {
      src: '/images/v6.mp4',
      poster: '/images/5.jpeg',
      titulo: 'Trazos en Espalda',
      subtitulo: 'Flujo orgánico de alta precisión',
    },
  ],
};
