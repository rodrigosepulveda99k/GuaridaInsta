# Errores y aprendizajes

Registro de lo que salió mal para no repetirlo. Cuando algo se arregla, se agrega una fila y, si se puede, un chequeo automático en `guarida/quality.py`.

| Fecha | Qué pasó | Causa | Qué hacemos ahora | Chequeo |
|---|---|---|---|---|
| 2026-12-01 | Post de Catan con subtítulos color durazno/rosado que desentonan con el verde y el marrón | Color `#ffb98f` en los textos secundarios | Reemplazado por dorado suave `#f2d58a` en todas las plantillas | `quality.OFF_PALETTE` frena láminas con ese color |
| 2026-12-01 | Narración genérica ("Dos juegos para…", "Tres opciones…") frente al tono dinámico del post de Catan | Intros escritas como descripción, sin escena ni tensión | Cada intro abre con una escena o tensión, nombra qué hace cada juego, lleva emoji y cierra con pregunta | `quality.check_copy`: error si la narración tiene menos de 90 caracteres; avisos por frases de relleno o sin emoji |
| 2026-11 | Producto de la tienda (Unmatched Robin Hood vs Bigfoot) ausente del catálogo | El listado paginado de Tienda Nube no lo mostraba | El catálogo suma el `sitemap.xml` | `quality --live` revisa precio y stock en vivo antes de publicar |
| 2026-11 | Token de Instagram: `190` coincidía en cualquier texto de error | Búsqueda del código como texto suelto | Se busca `"code": 190` o `OAuthException` | Tests en `tests/test_scheduler.py` |
| 2026-12-02 | Carruseles con tres colores distintos (portada naranja, interior rojo, cierre azul fuera de paleta), paneles con medio recuadro vacío, la foto de la caja repetida en "cómo se juega" y títulos cortados ("PARTE / 2") | Cada lámina tomaba su propio tema; el panel iba siempre hasta abajo; no se controlaban fotos repetidas | `slides.palette` define un solo juego de colores por carrusel; el panel mide lo que el texto; si no queda foto nueva, "cómo se juega" va con pasos numerados; títulos con corte parejo (`slides.balanced`) | Revisión visual con hojas de contacto antes de pasar a Canva |
| 2026-12-02 | Narrativa con errores: el 15/12 anunciaba solo Magical Athlete pero mostraba 3 juegos; el 8/12 decía 110 cartas y la lámina 100; Kittin "de 2 a 8"; Coffee Rush Invierno repetido igual el 9 y el 24 | Textos escritos sin cruzar con `data/slide_facts` | Textos reescritos con viñetas 🔹 y datos de las fichas; el 24/12 pasa a saludo de Nochebuena | Al cambiar un dato, revisar intro y ficha juntas |
| 2026-12-02 | Carruseles fuera de la paleta: el 13/12 en azul, los días "fuego" en bordó y el 16/12 y 28/12 con una lámina roja en medio de un carrusel marrón | La gama navideña (bordó y verde pino) y el color propio de cada juego (tema "noche") pisaban la paleta de la marca | `slides.BRAND`: cada tema es un color de la marca (marrón tierra, gris piedra, oliva claro, oliva oscuro) con una variante más oscura; la nieve y el marco dorado solo en `plan.XMAS_DAYS` (7, 9, 17, 24 y 25) | `quality.OFF_PALETTE` frena bordó, azul, violeta, verde agua y verde pino |
| 2026-12-02 | Coffee Rush Invierno se veía "raro" en el 2/12 (láminas 2 y 3): la caja chiquita flotando en blanco, y en la comparación más chica que la del original | La foto de la tienda traía mucho margen blanco; la del original era chica (381x492) y `thumbnail()` de PIL nunca agranda | `slides._trim_white` recorta el margen blanco; en comparaciones las fotos se agrandan y van en tarjetas de la misma medida (`_photo(..., canvas)`) | Revisión visual: ninguna caja flotando en blanco ni más chica que su par |
| 2026-12-02 | Flyer "Ya abrimos nuevo local" repetido en el cierre del 18 al 30 y aviso de apertura desde el 3 | `plan.FLYER_DAYS` lo ponía cada 3 días todo el mes | El flyer sale solo del lunes 7 al 15 (`FLYER_DAYS = {7, 9, 11, 12, 15}`) | Revisar `FLYER_DAYS` al planificar un mes nuevo |
| 2026-12-01 | Costos mayoristas de proveedores a punto de subirse a un repo público | `proveedores/` no estaba ignorado | `proveedores/` está en `.gitignore` | Revisar `git status` antes de subir datos nuevos |

## Reglas

1. Todo post nuevo pasa por `python -m guarida.quality --date AAAA-MM-DD --live` antes de salir (el scheduler ya lo hace).
2. Paleta de marca: verde, marrón, dorado suave y crema. Nada de rosados ni saturados que no estén en `THEMES`.
3. La narración cuenta algo concreto del juego (qué hacés, qué tensión hay) y cierra con una pregunta. Si el feedback del post de Catan es la vara, el resto tiene que llegar a ese nivel.
4. Un feedback sobre un post ya publicado no se republica: se corrige hacia adelante y se anota acá.
5. No subir costos, listas de precios mayoristas ni credenciales al repo público.
6. La apertura del local (12/12) se anuncia solo en Instagram: no mencionarla en Mercado Libre, Cazagangas, mails a proveedores ni otros canales.
