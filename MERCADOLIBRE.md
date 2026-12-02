# Mercado Libre

Cuenta: **la personal del dueño** (los cobros entran a su Mercado Pago). La contraseña no se guarda en el proyecto: se publica desde el navegador con la sesión iniciada, o por la API oficial (ver abajo). La API de Mercado Libre exige solicitar acceso antes de crear la app (hasta 10 días de aprobación).

Datos a completar mirando la caja: editorial, jugadores, duración, edad, idioma, peso y medidas con embalaje. Stock real: 1 unidad (pausar el otro canal al venderla).

## Borrador: Salem

| Campo | Valor |
|---|---|
| Categoría | Juegos y Juguetes > Juegos de Mesa > Juegos de Cartas / Estrategia (ML la sugiere al escribir el título) |
| Título (máx. 60) | Salem 1692 Juego De Mesa Deducción Roles Ocultos Brujas |
| Condición | Nuevo |
| Precio en nuestra tienda | $90.000 |
| Precio sugerido en ML | $90.000 más la comisión de ML (ver nota). Revisar contra la competencia en ML. |
| Stock | Según stock real |
| Imagen | https://dcdn-us.mitiendanube.com/stores/008/417/798/products/salem-1692-frente-eac3271414b9bd21d117936416766747-480-0.webp (ML pide mínimo 500 px y fondo claro; usar la foto original de la tienda) |
| Tipo de publicación | Clásica o Premium (define comisión y cuotas) |
| Envío | Mercado Envíos (Flex si hay logística propia) |
| Link a nuestra tienda | No se permite poner links ni datos de contacto en la publicación |

Descripción (texto plano; ML no acepta HTML):

```
Salem 1692: descubrí a las brujas antes de que sea tarde.

Juego de deducción social y roles ocultos para grupos. Acusaciones, mentiras y mucha desconfianza.

Producto nuevo y original. Envíos a todo el país.
Consultanos por cualquier duda antes de comprar.
```

Datos para verificar con la caja antes de publicar: cantidad de jugadores, duración, edad mínima, idioma, marca/editorial.

## Nota de precio

ML cobra comisión por venta (según tipo de publicación y categoría) y un cargo fijo en productos de bajo precio. Antes de publicar, calcular el neto en el simulador de costos de ML y decidir si se sube el precio. Si ML queda más caro que la tienda, las dos comparaciones (Cazagangas y ML) se ven distintas para el cliente.

## Cómo publicar

1. Manual: Mercado Libre > Vender > Publicar > Individual, con los datos de arriba.
2. Automático (opcional): crear una app en https://developers.mercadolibre.com.ar, cargar `ML_CLIENT_ID` y `ML_CLIENT_SECRET` en `.env` y autorizar la cuenta (OAuth). Con eso se publica por API (`POST /items`) y se podrían sincronizar precio y stock con la tienda.

## Publicados

| Fecha | Juego | Precio ML | Link | Estado |
|---|---|---|---|---|
| | Salem | | | Borrador |
