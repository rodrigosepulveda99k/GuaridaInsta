# Reglas del proyecto (leer ANTES de cualquier cambio)

Tienda: La Guarida del Troll. Local 12, Paseo Alta Italia, Maipú, Mendoza. Venta física y online (Tienda Nube, Mercado Libre, Cazagangas). Instagram: @guaridadeltroll. El usuario escribe en español argentino (Mendoza).

## Textos de los posts
- Tono simple, cercano y claro; poca repetición. Español de Mendoza, sin lunfardo fuerte ni malas palabras.
- Estructura: hook corto, intro con viñetas 🔹, pregunta de cierre.
- NUNCA precios en posts, reels, historias ni guías de regalo (pedido del usuario, 22/12). Las guías se arman por público (para quién es), no por presupuesto. Línea de producto: `🛒 Nombre: url`.
- Siempre la línea del local con dirección y horarios (`content.local_line()`): lunes a jueves 18 a 21 h, viernes hasta las 23 h, sábados 10 a 23 h, domingo cerrado. Del 24 al 31/12/2026: local de 10 a 13 h y pedidos online hasta las 18 h (ya está en `local_line`).
- Usar datos verificados y reseñas reales; incluir comparaciones y diferencias entre juegos.
- Investigar los componentes de cada juego (qué trae la caja) antes de escribir o diseñar. No inventar.
- Juegos con historia (ej. Mansiones de la Locura): armar posts narrativos.
- Desde el 13/12 promocionar la tarde de juegos en el local: en el horario del local, sin reserva, por orden de llegada. Gratis en diciembre; desde enero $5.000 por persona (lunes 2x1, miércoles libre gratis). Agenda semanal desde enero: lun 19 h aprendemos Flip 7, mar 19 h Póquer de Bichos, mié libre, jue 19 h Carcassonne, vie 20 h Euro Catan (`python -m guarida.agenda`, borrador en `data\eventos\agenda-enero-2027`). En el local hay consumición (gaseosas y snacks). Va en una publicación APARTE, no en los posts de muestra de juegos (no agregar "vení a jugar" a esos captions). Las láminas de cierre con la tarde de juegos quedan para más adelante.
- Oveja Oveja es el mismo juego que Mouton Mouton, en inglés.

## Imágenes
- La portada (slide 1, foto del producto) NO se modifica: la gente busca esa imagen.
- Slides interiores: usar fotos reales de los componentes (`assets\products`, `assets\gallery`, con fuentes en `sources.json`). Nada de ilustraciones inventadas (cartas, frases o tableros que no existen).
- Mantener siempre la misma tipografía y armonía de colores.
- Formatos de Instagram (respetarlos siempre; `images.CAROUSEL` / `images.STORY`, validado en `quality.py`):
  - Posteo y carrusel: 1080x1350 (4:5), JPG, máx. 8 MB. Todas las láminas del carrusel con el mismo tamaño que la primera. NO usar 1080x1440 (era el tamaño de Canva; hay que reexportar o recortar a 1080x1350).
  - Grilla del perfil: recorta al centro (3:4 / 1:1). Dejar texto y producto importantes en el centro, con margen de 60 px a cada lado.
  - Story: 1080x1920 (9:16). Dejar libres los primeros ~250 px y los últimos ~340 px (los tapan la barra y el campo de respuesta). Texto dentro de 1080x1420 centrales.
  - Los diseños de Canva se hacen en 1080x1350; una story, en 1080x1920.
- Paleta oficial de la marca (los códigos son aproximados, tomados del logo y recursos): verde oliva claro #A6A66B, verde oliva oscuro #53672C, marrón tierra #986C45, marrón muy oscuro / carbón #241A12, gris piedra #5D5C59, crema / blanco cálido #F5F2E8. Identidad: base natural y terrosa, contrastes oscuros y texto claro. Los más representativos: verde oliva, marrón madera y carbón. Usar estos en las láminas "de marca" (en `images.py` los valores actuales CAVE/TROLL son una aproximación anterior).
- Fondos: siempre la paleta de la marca (pedido del usuario, 2/12). De Harmonies quedan solo el dorado #e6b450 (acentos) y el naranja #d96a3f (círculo del VS); ya no se usan fondos violeta ni rojos.
- El logo (`assets\logo.png`) es blanco.
- Láminas: cada carrusel lleva UN solo color de la marca (`slides.BRAND`). Nada de azul, violeta ni bordó, ni siquiera en Navidad.
- Navidad: solo algunos días llevan nieve y marco dorado (`plan.XMAS_DAYS`), siempre con los colores de la marca.
- Canva: las fotos subidas por la API (create-upload-url) no aparecen en "Subidos" y no se pueden mover a carpetas; se usan por ID (`data/canva_fotos.json`). Para tenerlas ordenadas en Canva, arrastrar a mano las carpetas de `assets\canva\fotos-por-juego` (nombre exacto de la tienda; los ":" quedan como " -" porque Windows no los acepta).

## Publicación
- No publicar ni hacer push sin aprobación del usuario.
- Publicación automática ACTIVA (desde 3/12): el workflow "Publicar en Instagram" y la tarea `GuaridaInstagramDiario` de la PC corren `python -m guarida.scheduler` desde las 13 h. Publican el carrusel del día (`data/calendar.json`), el reel del día y las historias en secuencia (`guarida.reels`, `data/calendar/reels.json`; las historias solo desde la PC). Para cambiar un día: `plan.py`, regenerar ese día y hacer push antes de las 13 h.
- Reels: 15 s con fotos reales y datos de la descripción de la tienda (`python -m guarida.reels --build`). Ganchos con un problema del público y respuesta clara. Imágenes con IA solo en estilo ilustración (el troll); nunca personas o chicos realistas.
- Comentarios y mensajes: `python -m guarida.respuestas` (la tarea de la PC lo corre cada 30 min) deja borradores; nada se envía sin `--send`. Lo anterior al 22/12 no se responde.
- El calendario (días, orden, textos) está bien armado. El diseño de las imágenes generadas con Python NO se publica: solo se publica lo diseñado en Canva y revisado por el usuario. Sin su aprobación en Canva, no se activa ni se publica ningún día.
- Canva se hace de a un día por vez, según la cuota. Las láminas de Python sirven de borrador/base; los diseños viejos van a la carpeta "Borradores ilustrados (descartados)".
- Cuidado con duplicados: el post del 2/12 ya está publicado; si cambia el hook de un día ya publicado, podría republicarse.
- Canva (MCP) no tiene planner ni programación; solo diseños y exportación (límites de cuota y de pedidos).
- Coffee Rush y Coffee Rush Invierno: usar siempre las fotos originales de la tienda (`assets\products`); las de galería son de la edición coreana y se ven raras.

- Canva: create-design con referencias rehace los textos y deforma el logo. Armar cada diseño con update_fill (lamina como fondo) + crop_media (0,0,1080,1350) y borrar con delete_element los elementos que Canva inventa; guardar con edit-design finalize=commit.
