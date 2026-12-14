# Proveedores

Archivo de consulta: lo vamos completando a medida que revisamos cada catálogo. Para sumar un proveedor, agregá una fila a la tabla.

| Proveedor | Catálogo | País | Plataforma | Notas |
|---|---|---|---|---|
| Invictvs | https://invictvs.com.ar/tienda/ | Argentina | PrestaShop | Se lee el Excel de Descargas (`Listado de Productos Catálogo Resumen Invictvs *.xlsx`, se baja de b2b.invictvs.com.ar) |
| Bureau de Juegos | https://www.bureaudejuegos.com/ | Argentina | Tienda Nube | Mismo scraper que nuestra tienda (sitemap + JSON-LD) |
| Maldon | https://maldon.com.ar/language/es/ | Argentina | WordPress | Se lee el Excel de Descargas (`*MALD*.xlsx`, lista de precios mayorista) |
| Gato Arcano | https://gatoarcano.cl/ | Chile (fuera de Santiago) | WooCommerce | Precios en CLP; sitemap de productos disponible. Encargar hasta 10 días antes del viaje |
| Arken Games | https://tienda.arkengames.com.ar/productos/ | Argentina | Tienda Nube | Mismo scraper que nuestra tienda |
| Cartones Pesados | https://cartonespesados.cl | Chile (Santiago) | | |
| Entrejuegos | https://www.entrejuegos.cl | Chile (Santiago) | | |
| Demente | https://dementegames.cl | Chile (Santiago) | | |
| Enroque | https://juegosenroque.cl | Chile (Santiago) | | |
| Piedra Bruja | https://piedrabruja.cl | Chile (Santiago) | | |
| Dr Juegos | https://www.drjuegos.cl | Chile (Santiago) | | |
| Updown | https://www.updown.cl | Chile (Santiago) | | |
| Vudugaming | https://www.vudugaming.cl | Chile (Santiago) | | |
| Wargaming | https://www.wargaming.cl | Chile (Santiago) | | |
| Zetlo Games | https://www.flexogames.cl | Chile (fuera de Santiago) | | Encargar hasta 10 días antes del viaje |
| La Fortaleza | https://www.lafortalezapuq.cl | Chile (fuera de Santiago) | | Encargar hasta 10 días antes del viaje |

Todos son públicos (no piden login).

## Productos nuevos para traer

Se genera solo en `proveedores/NUEVOS.md` (local, con costos; no se sube al repo): `python -m guarida.suppliers`. Cada vez que bajes una lista nueva a Descargas, volvé a correrlo. Bureau, Arken y Gato Arcano (web) todavía no están conectados.

Para anotar a mano lo que decidas traer:

| Fecha | Juego | Proveedor | Precio | Idea de post | Estado |
|---|---|---|---|---|---|
| | | | | | |

## Notas

-