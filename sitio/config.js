// ====== CONFIGURACIÓN DEL CATÁLOGO — editá estos valores ======
window.CONFIG = {
  // Tu número de WhatsApp con código de país, sin +, espacios ni guiones.
  // Ejemplo Argentina (La Plata): 5492215551234  (54 + 9 + característica sin 0 + número sin 15)
  whatsapp: '5491123833152',   // provisorio

  // Usuario de Instagram del negocio (sin @). Dejá '' para no mostrarlo.
  instagram: 'distrito_ceramicos',

  // Número que recibe el aviso diario de cambios de precios/productos, y link que va en el aviso.
  whatsappAvisos: '5491123833152',   // a este número llegan los avisos diarios de cambios (provisorio)
  urlCatalogo: 'https://www.distritoceramicos.com.ar/',

  // Porcentaje que se suma a los precios del proveedor (0 = mismo precio). Ej: 15 suma un 15 %.
  // Se aplica a tus precios de la página de pedidos en la actualización diaria (si lo cambiás, los precios
  // nuevos aparecen en la próxima actualización o tocando "Run workflow" en GitHub → Actions).
  margen: 8,

  // Mostrar en cada producto la descripción que pone el proveedor (true = sí, false = no)
  mostrarDescripcion: true,

  // Fotos de ambientes de la página oficial del fabricante (por ahora Vite y Portobello), botón "Ver ambientes".
  // false = no se muestran (vuelve a como estaba antes)
  fotosFabricante: false,

  // Fotos extra de cada producto (las que tiene la ficha del proveedor): flechas sobre la foto y verlas grandes. false = solo la foto principal
  fotosExtra: true,
  // enlace "Ver más fotos en la página de …" a la web OFICIAL del fabricante (lista en enlaces_fabricante.json)
  enlaceFabricante: true,

  // Panel de filtros a la izquierda (uso, estilo, color, textura, tránsito, medida...). false = no se muestra
  mostrarFiltros: true,

  // Cambiar cada día el orden de los productos (siempre primero porcelanatos, después cerámicos...). false = orden fijo.
  mezclarCadaDia: true,

  // Desperdicio sugerido al calcular cajas por m² (10 = 10 %)
  desperdicio: 10,

  // Categorías ocultas (no se borran: sacá un nombre de la lista para volver a mostrarla)
  // (17/12/2026: se muestran TODAS las categorías. Para volver a ocultar alguna, sacale las // a su renglón)
  ocultarCategorias: [
    // 'Hidromasajes',
    // 'Mamparas',
    // 'Campanas',
    // 'Muebles de baño',
    // 'Complementos de instalación',
    // 'Piletas y bachas',
    // 'Sanitarios',
    // 'Accesorios de baño',
    // 'Otros',
  ],

  // Productos que se muestran aunque su categoría esté oculta, agrupados con el nombre que quieras.
  // Para agregar uno, sumá su código a la lista; para sacarlo, borralo.
  habilitar: {
    'Niveladores': [
      '19224', // Atrim Espaciadores Autonivelantes Chico x150
      '19223', // Atrim Autonivelantes Cuña chica x150
      '19789', // Atrim Autonivelantes Arco 1 mm chico x150
      '19668', // Atrim Autonivelante Arco 2 mm x150
      '19570', // Atrim Autonivelantes Arco Grande x150
      '19225', // Atrim Pinza para niveladores
      '20131', // Atrim Pinza p/niveladores Ergo Fix
    ],
  },

  // Líneas completas que se muestran aunque su categoría esté oculta: todo producto cuyo nombre
  // empiece con alguno de estos textos (los productos nuevos de la línea también aparecen solos).
  habilitarPorNombre: {
    'Sanitarios': ['Capea Italiana', 'Capea kit', 'Ariel'],   // Roca Capea y tapas Ariel
    'Piletas y bachas': ['Fango', 'Mi Pileta'],
  },

  // Habilitar todos los productos de una marca dentro de una categoría oculta (incluye los nuevos que agregue el proveedor)
  habilitarMarca: {
    'Sanitarios': ['Roca'],
  },

  // Foto de fondo del encabezado (marca de agua). Catálogo general Portobello Exportación, pág. 178.
  // Dejá '' para no mostrar foto. La posición elige qué parte de la foto se ve.
  fotoEncabezado: 'encabezado.jpg',
  fotoEncabezadoPosicion: 'center 75%',

  nombreNegocio: 'Distrito Cerámicos',
};
