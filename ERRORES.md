# Errores y aprendizajes

Registro de lo que salió mal para no repetirlo. Cuando algo se arregla, se agrega una fila y, si se puede, un chequeo automático en `guarida/quality.py`.

| Fecha | Qué pasó | Causa | Qué hacemos ahora | Chequeo |
|---|---|---|---|---|
| 2026-12-01 | Post de Catan con subtítulos color durazno/rosado que desentonan con el verde y el marrón | Color `#ffb98f` en los textos secundarios | Reemplazado por dorado suave `#f2d58a` en todas las plantillas | `quality.OFF_PALETTE` frena láminas con ese color |
| 2026-12-01 | Narración genérica ("Dos juegos para…", "Tres opciones…") frente al tono dinámico del post de Catan | Intros escritas como descripción, sin escena ni tensión | Cada intro abre con una escena o tensión, nombra qué hace cada juego, lleva emoji y cierra con pregunta | `quality.check_copy`: error si la narración tiene menos de 90 caracteres; avisos por frases de relleno o sin emoji |
| 2026-11 | Producto de la tienda (Unmatched Robin Hood vs Bigfoot) ausente del catálogo | El listado paginado de Tienda Nube no lo mostraba | El catálogo suma el `sitemap.xml` | `quality --live` revisa precio y stock en vivo antes de publicar |
| 2026-11 | Token de Instagram: `190` coincidía en cualquier texto de error | Búsqueda del código como texto suelto | Se busca `"code": 190` o `OAuthException` | Tests en `tests/test_scheduler.py` |
| 2026-12-01 | Costos mayoristas de proveedores a punto de subirse a un repo público | `proveedores/` no estaba ignorado | `proveedores/` está en `.gitignore` | Revisar `git status` antes de subir datos nuevos |

## Reglas

1. Todo post nuevo pasa por `python -m guarida.quality --date AAAA-MM-DD --live` antes de salir (el scheduler ya lo hace).
2. Paleta de marca: verde, marrón, dorado suave y crema. Nada de rosados ni saturados que no estén en `THEMES`.
3. La narración cuenta algo concreto del juego (qué hacés, qué tensión hay) y cierra con una pregunta. Si el feedback del post de Catan es la vara, el resto tiene que llegar a ese nivel.
4. Un feedback sobre un post ya publicado no se republica: se corrige hacia adelante y se anota acá.
5. No subir costos, listas de precios mayoristas ni credenciales al repo público.
6. La apertura del local (12/12) se anuncia solo en Instagram: no mencionarla en Mercado Libre, Cazagangas, mails a proveedores ni otros canales.
