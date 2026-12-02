# Reglas del proyecto (leer ANTES de cualquier cambio)

Tienda: La Guarida del Troll. Local 12, Paseo Alta Italia, Maipú, Mendoza. Venta física y online (Tienda Nube, Mercado Libre, Cazagangas). Instagram: @guaridadeltroll. El usuario escribe en español argentino (Mendoza).

## Textos de los posts
- Tono simple, cercano y claro; poca repetición. Español de Mendoza, sin lunfardo fuerte ni malas palabras.
- Estructura: hook corto, intro con viñetas 🔹, pregunta de cierre.
- Sin precios en los posts. Línea de producto: `🛒 Nombre: url`.
- Siempre la línea del local con dirección y horarios (`content.local_line()`): lunes a jueves 18 a 21 h, viernes hasta las 23 h, sábados 10 a 23 h, domingo cerrado.
- Usar datos verificados y reseñas reales; incluir comparaciones y diferencias entre juegos.
- Investigar los componentes de cada juego (qué trae la caja) antes de escribir o diseñar. No inventar.
- Juegos con historia (ej. Mansiones de la Locura): armar posts narrativos.
- Desde el 13/12 promocionar la tarde de juegos en el local (día, hora y reserva: preguntar al usuario, aún sin definir).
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
- Alternar dos paletas: Harmonies (violeta #1f1633, crema #f7f4ec, naranja #d96a3f, dorado #e6b450) y la de marca. Violeta para misterio, rojo/naranja para fiestas, verde para familiares y cooperativos.
- El logo (`assets\logo.png`) es blanco.

## Publicación
- No publicar ni hacer push sin aprobación del usuario. La publicación automática está desactivada (tarea `GuaridaInstagramDiario` y workflow "Publicar en Instagram", id 437141330).
- El calendario (días, orden, textos) está bien armado. El diseño de las imágenes generadas con Python NO se publica: solo se publica lo diseñado en Canva y revisado por el usuario. Sin su aprobación en Canva, no se activa ni se publica ningún día.
- Canva se hace de a un día por vez, según la cuota. Las láminas de Python sirven de borrador/base; los diseños viejos van a la carpeta "Borradores ilustrados (descartados)".
- Cuidado con duplicados: el post del 2/12 ya está publicado; si cambia el hook de un día ya publicado, podría republicarse.
- Canva (MCP) no tiene planner ni programación; solo diseños y exportación (límites de cuota y de pedidos).
- Coffee Rush y Coffee Rush Invierno: usar siempre las fotos originales de la tienda (`assets\products`); las de galería son de la edición coreana y se ven raras.

- Canva: create-design con referencias rehace los textos y deforma el logo. Armar cada diseño con update_fill (lamina como fondo) + crop_media (0,0,1080,1350) y borrar con delete_element los elementos que Canva inventa; guardar con edit-design finalize=commit.
