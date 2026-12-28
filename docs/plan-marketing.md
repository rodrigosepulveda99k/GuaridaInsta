# Plan de marketing en redes – La Guarida del Troll

Armado el 19/12/2026 a partir del cuadernillo de asesoría (redes sociales para emprendedores). Actualizado el 28/12/2026 (auditoría, arquetipos, análisis de producto, canales, calendario editorial y preguntas para el feedback).
Los datos de la auditoría son reales (API de Instagram, 19 y 28/12) y la competencia está relevada de su web.
Lo marcado *(a confirmar)* hay que validarlo. Versión para presentar: Canva, "Plan de marketing en redes – La Guarida del Troll".

## 1. Brief: análisis de situación
- **Negocio:** tienda de juegos de mesa. Local 12, Paseo Alta Italia, Maipú, Mendoza. Abrió el 7/12/2026.
- **Canales de venta:** local, Tienda Nube (guaridadeltroll.com.ar), Mercado Libre, Cazagangas. Envíos a todo el país.
- **Horario:** lunes a jueves 18 a 21 h · viernes hasta las 23 h · sábados 10 a 23 h · domingo cerrado.
- **Diferencial:** tarde de juegos en el local (sin reserva; gratis en diciembre; desde enero $5.000 por persona, lunes 2x1 y miércoles libre gratis; agenda semanal: lun 19 h aprendemos Flip 7, mar 19 h Póquer de Bichos, jue 19 h Carcassonne, vie 20 h Euro Catan) con consumición (gaseosas y snacks), recomendación en persona, variedad para todos los públicos.
- **Condiciones:** 10% off por transferencia o efectivo, 3 cuotas sin interés.
- **Foco:** B2C.
- **Misión** *(propuesta)*: que más gente en Mendoza se junte a jugar, y ayudar a cada uno a encontrar su juego.

## 2. Arquetipos de cliente *(hipótesis: se validan con "¿cómo nos conociste?" y lo que se ve en el local)*
| | **Martín, "el jugador"** | **Caro, "la que busca un regalo/plan"** | **Nacho, "el coleccionista"** |
|---|---|---|---|
| Perfil | 25-40 años, Maipú/Godoy Cruz, ya tiene Catan y quiere más | 28-45, con pareja o hijos, no sabe de juegos | 18-35, juega Pokémon TCG o rol, colecciona |
| Redes | Instagram, YouTube (reseñas), grupos de WhatsApp | Instagram, WhatsApp | Instagram, Discord y grupos de WhatsApp |
| Hábitos | Mira reseñas y comparaciones antes de comprar | Pregunta por mensaje antes de decidir | Sigue lanzamientos y compra por novedad |
| Busca | Novedades, comparaciones, alguien que sepa | Que le recomienden algo fácil y seguro | Productos que no consigue en otro lado y saber cuándo llegan |
| Miedo | Comprar uno que no le guste o que nadie quiera jugar | Regalar algo complicado que quede en el estante | Que se agote o que sea una edición equivocada |
| Contenido | Versus, "para expertos", eventos | Listas por público, "fácil de explicar", reels cortos | Llegadas ("¡Llegó!"), sobres, latas, rol |

**Cómo se confirman:** (1) preguntar "¿cómo nos conociste?" y "¿qué buscás?" en el local y en WhatsApp; (2) anotar las preguntas más repetidas por mensaje; (3) revisar cada mes qué posts guardan y comentan.

## 3. Auditoría de Instagram
**Canales y tono:** Instagram (@guaridadeltroll) es el canal principal. Tono simple, cercano, español de Mendoza. Estilo visual: paleta de la marca y fotos reales del producto. Los mensajes y comentarios se responden con borradores automáticos que se revisan antes de enviar.

| Indicador | 19/12/2026 | 28/12/2026 |
|---|---|---|
| Seguidores | 651 | 729 (+78 en 9 días) |
| Seguidos | 126 | 187 |
| Publicaciones | 42 | 56 |

Promedios de las últimas 50 publicaciones (28/12): me gusta y comentarios por post. Los guardados y compartidos todavía no se pueden medir (ver abajo).

| Formato | Posts | Likes prom. | Comentarios prom. |
|---|---|---|---|
| Foto | 7 | 13,7 | 1,4 |
| Video/Reel | 11 | 12,4 | 1,1 |
| Carrusel | 32 | 4,7 | 0,3 |

- **Mejores:** apertura del local (50 likes, 9 comentarios), reel "¿Y vos qué team sos?" (31), anuncio de apertura (24).
- **Peores:** carruseles de producto de diciembre (2 likes, 0 comentarios).
- **Desde el 20/12** (13 publicaciones con el formato nuevo de caption): 4,4 likes y 0,3 comentarios en promedio. Todavía no mejoró lo que se mide en comentarios; los reels recién empiezan a salir.
- **Conclusión:** la gente responde a lo humano y al video, no a la ficha de producto.
- **Falta medir:** alcance, guardados y demografía. El token no tiene `instagram_manage_insights` (la API devuelve el error #10 "Application does not have permission"); hay que agregarlo al regenerar el token.
- **Interacciones del mes:** hoy solo se miden me gusta y comentarios. Compartidos y guardados quedan pendientes del permiso anterior.
- Para actualizar: `python -m guarida.insights --limit 50` (guarda `data/metrics.json`).

**Otros canales hoy:** Facebook (se gestiona junto con Instagram desde Meta Business Suite), WhatsApp Business (atención y ventas) y la tienda online. No hay TikTok (ver sección 11).

## 4. Competencia

### Directa: Aquí Hay Dragones (relevado 19/12/2026)
Fuentes: aquihaydragones.com.ar (inicio, contacto, eventos, Socio Oro) y enmendoza.com/negocio/aqui-hay-dragones.

| Factor | Aquí Hay Dragones | La Guarida del Troll |
|---|---|---|
| Ubicación | Gutiérrez 323, Ciudad de Mendoza (centro) + Avellaneda 34, Córdoba | Local 12, Paseo Alta Italia, Maipú |
| Horario | Mar a sáb 10-13 y 17-21 h, domingo cerrado | Lun a jue 18-21 h, vie hasta 23 h, sáb 10-23 h, domingo cerrado |
| Productos | Juegos modernos por categoría (estrategia, familiar, party, cooperativo, solitario, 2 jugadores), TCG (Magic, Yu-Gi-Oh!, One Piece, Star Wars Unlimited, Pokémon), rol, artesanales, gift card | Juegos de mesa para todos los públicos, Pokémon TCG |
| Servicio | Espacio lúdico con cafetería, biblioteca para jugar en el lugar, noches de D&D, eventos con entrada paga | Tarde de juegos en el local, sin reserva, por orden de llegada (gratis en diciembre; desde enero $5.000 por persona, lunes 2x1, miércoles libre gratis) · consumición: gaseosas y snacks |
| Fidelización | Suscripción mensual "Socio Oro" (alta por WhatsApp) | Sin programa todavía |
| Venta | Tienda Nube con envío a todo el país, WhatsApp | Local, Tienda Nube, Mercado Libre, Cazagangas, envíos a todo el país |
| Redes | Instagram @aquihaydragonesarg, Facebook /haydragones | Instagram @guaridadeltroll |

- **Qué hacen bien:** se venden como lugar para ir (café, eventos, rol), no solo como tienda; tienen membresía y comunidad de TCG.
- **Hueco que deja:** Maipú y alrededores; los lunes (cierran) y los viernes y sábados a la noche (cierran a las 21 h); jugar sin reserva.
- **Su Instagram** (revisado a mano el 19/12): muestra lo mismo que la web; no suma diferencias nuevas.

### Indirecta
- Mercado Libre (precio), reseñas de YouTube (información), otros planes de salida (bares, cine).

## 4 bis. Análisis de producto
| Aspecto | Qué hay hoy |
|---|---|
| **Mercado** | Juegos de mesa modernos para todos los públicos en Maipú y alrededores, con venta física y online (Tienda Nube, Mercado Libre, Cazagangas) y envíos a todo el país. |
| **Líneas** | Juegos de estrategia, familiares, party, para dos y cooperativos; Pokémon TCG (latas, sobres, protectores); juegos de rol (Alice ha desaparecido); accesorios (folios y fundas). Catálogo de más de 230 productos en la tienda online, con novedades que entran cada semana. |
| **Necesidades que resuelve** | Un plan sin pantallas para parejas, familias y amigos; un regalo seguro; aprender un juego nuevo con alguien que lo explique; encontrar novedades y accesorios sin viajar al centro. |
| **Oportunidades** | Reyes y vacaciones; juegos para dos y San Valentín en febrero; TCG y rol, donde el competidor directo tiene una comunidad más armada; productos exclusivos de preventa. |
| **Soluciones desde la comunicación** | Guías por público ("para quién es"); versus y comparaciones con datos verificados; reels de "fácil de explicar"; historias "¡Llegó!" con las novedades; la tarde de juegos en el local para probar antes de comprar. |
| **Cuidado** | Muchos productos tienen una sola unidad: revisar el stock antes de publicar cada día. Sin precios en los posts; el precio se ve en la tienda. |

## 5. FODA
| **Fortalezas** | **Oportunidades** |
|---|---|
| Única tienda de juegos en Maipú (a dic. 2026) · abierto vie y sáb hasta las 23 h · tarde de juegos sin reserva (gratis en diciembre: sirve para que conozcan el local) · venta online en 3 plataformas · recomendación en persona | Reyes y vacaciones · juegos como plan sin pantallas · público de Maipú, Luján y Godoy Cruz que no quiere ir al centro · programa de fidelización propio |
| **Debilidades** | **Amenazas** |
| Cuenta chica y nueva · contenido muy de catálogo · pocos videos · sin cafetería (solo gaseosas y snacks) ni membresía · horario acotado entre semana | Aquí Hay Dragones (más instalado, café, eventos y TCG) · posible nueva tienda en Maipú (sin datos aún) · precios de Mercado Libre · dólar e importados · baja de consumo en enero |

## 6. Objetivos SMART
Línea de base al 28/12/2026: 729 seguidores, 4,4 me gusta y 0,3 comentarios por post (desde el 20/12).

1. **Seguidores:** de 729 (28/12) a 900 al 28/2/2027 (+171, unos 20 por semana; entre el 19 y el 28/12 se sumaron 78, con la apertura reciente).
2. **Comentarios:** de 0,3 a 1,5 por post en promedio en enero y a 3 al 28/2/2027.
3. **Consultas:** 15 por mes desde Instagram (WhatsApp/DM) en enero; etiqueta "Instagram" en WhatsApp Business.
4. **Local:** 20 personas por mes en la tarde de juegos que llegan por Instagram (preguntar "¿cómo nos conociste?").

## 7. Estrategia y tácticas
| Objetivo | Estrategia | Tácticas |
|---|---|---|
| Seguidores | Más video y contenido para compartir | 1 reel de comunidad por semana · colaboraciones con cuentas de Mendoza |
| Comentarios | Invitar a participar | Pregunta antes del bloque comercial (aplicado en `content.caption`) · encuestas y caja de preguntas en stories |
| Consultas | Facilitar el contacto | WhatsApp y Maps en la bio · "escribinos y te recomendamos" en stories |
| Local | Mostrar el lugar y la gente | Posts institucionales con fotos reales · tarde de juegos en publicación aparte |

## 8. Estrategia de contenido
- **Mezcla objetivo (meta para febrero):** 35% Marketing (productos, versus) · 40% Comunidad (reels, encuestas, humor) · 25% Institucional (local, equipo, detrás de escena).
- **Enero (transición):** se mantienen los temas aprobados, pero 2 o 3 posts de producto por semana pasan de carrusel a reel corto o foto con pregunta (sobre todo jueves versus y viernes amigos), porque el carrusel de producto es el formato que peor anda.
- **Embudo:** arriba = reels de humor / "qué team sos"; medio = versus, listas por público, "fácil de explicar"; abajo = reseñas de clientes, "llegó", stock limitado.
- **Copy:** hook corto → viñetas 🔹 → pregunta + pedido de guardar o etiquetar → links → local y horarios → 5 a 12 hashtags.
- **Hashtags fijos:** #juegosdemesa #guaridadeltroll #juegosdemesamendoza #mendoza #maipu #boardgames #juegosdemesaargentina + 1-2 del juego. Sin hashtags de la tarde de juegos en los posts de producto (va en publicación aparte).
- **Estilo visual:** paleta de la marca (verde oliva, marrón madera, carbón), fotos reales, misma tipografía.

## 9. Calendario
- **Diciembre:** 20 al 31 armado (`data/calendar.json`), captions con el formato nuevo.
- **Enero:** 1 post diario, un público por día (lun expertos · mar parejas · mié familias · jue versus · vie amigos · sáb principiantes/eventos · dom fans).
  Más 2 por semana de Comunidad e Institucional: ver `data/plan-enero-2027.md` (aprobado el 19/12).

### Calendario editorial (resto de diciembre y enero)
Pilares: **M** Marketing (producto) · **C** Comunidad · **I** Institucional. Red: Instagram, con aviso en historias; Facebook se replica desde Meta Business Suite. Sin precios en ningún post.

| Fecha | Pilar | Tema | Formato | CTA |
|---|---|---|---|---|
| Lun 28/12 | C | Reel Hive Pocket (juego para dos) | Reel | "¿Con quién lo jugarías?" |
| Mié 30/12 | C | Reel Polilla Tramposa + Ark Nova | Reel | Etiquetá a tu rival de juegos |
| Vie 1/1 | M | Te regalaron un juego y no sabés jugarlo: traelo y te enseñamos | Foto con pregunta | "¿Qué juego te regalaron?" |
| Sáb 2/1 | M | 3 juegos para arrancar | Carrusel | Guardalo para tu próxima juntada |
| Dom 3/1 | M | Harry Potter y Disney (Hogwarts + DIXIT Disney) | Carrusel | Etiquetá al fan de Harry Potter |
| Lun 4/1 | M | Akrópolis (expertos) | Carrusel | "¿Lo conocés?" |
| Mar 5/1 | M | Duelo por Cardia (parejas) | Carrusel | Etiquetá a tu pareja de juegos |
| Mié 6/1 | M | Reyes: 5 juegos para chicos | Carrusel | Guardalo para la lista de Reyes |
| Jue 7/1 | M | King of Tokyo Monster Box vs Duel | Foto con pregunta | "¿Cuál elegís?" |
| Vie 8/1 | M | Juntada: Decisiones de Mierda, Tranvía Mortal, KiénParaKé, Ese Juego de los Sonidos | Reel corto | Etiquetá al grupo |
| Sáb 9/1 | M | Mesa abierta: Aventureros al Tren Europa *(a confirmar)* | Foto | Pasá por el local |
| Dom 10/1 | M | Pokémon TCG: sobres, latas, protectores | Carrusel | "¿Cuál abrirías primero?" |
| Mar 12/1 | M | Hive Pocket | Carrusel | Etiquetá a tu pareja de juegos |
| Mié 13/1 | M | La familia Taco (5 versiones) | Carrusel | "¿Cuál tenés?" |
| Jue 14/1 | M | Catan Navegantes vs Piratas y Exploradores | Foto con pregunta | "¿Cuál elegís?" |
| Vie 15/1 | M | Unstable Unicorns | Reel corto | Etiquetá a tu amigo más competitivo |
| Sáb 16/1 | I | Evento: tarde de juegos para chicos *(a confirmar)* | Foto | Compartilo con otra familia |
| Dom 17/1 | M | ESDLA: El Destino de la Comunidad | Carrusel | "¿Team elfos o enanos?" |
| Jue 21/1 | M | Gaudí vs The Hanging Gardens | Foto con pregunta | "¿Cuál elegís?" |
| Vie 22/1 | M | The Gang | Reel corto | Etiquetá a tu banda |
| Sáb 23/1 | I | Torneo relámpago de Flip 7 *(a confirmar)* | Foto | Anotate por mensaje |
| Jue 28/1 | M | Zombicide vs Don't Go In There | Foto con pregunta | "¿Cuál elegís?" |
| Vie 29/1 | M | Mal Trago + Unstable Unicorns NSFW (+18) | Reel corto | Etiquetá a tu grupo de previa |
| Dom 31/1 | M | Adelanto San Valentín: juegos para dos | Carrusel | Guardalo para el 14/2 |

El resto de los días de enero (11, 18 al 20, 24 al 27, 30) sigue la tabla de `data/plan-enero-2027.md`, un público por día. Las 10 piezas semanales de Comunidad e Institucional (un reel y una pieza de detrás de escena por semana) están en ese mismo archivo, con tema por semana; todas llevan una pregunta abierta y el pedido de guardar o etiquetar.

## 10. Atención y medición
- Responder DMs y comentarios en el día; no borrar los negativos, responderlos con respeto.
- Una vez por mes: `python -m guarida.insights` y comparar contra los objetivos SMART.

## 11. Canales (recomendación)
| Canal | Hoy | Recomendación |
|---|---|---|
| **Instagram** | Canal principal, 729 seguidores | Seguir con 1 post por día y sumar 1 reel de comunidad por semana. |
| **Facebook** | Se gestiona desde Meta Business Suite junto con Instagram | Replicar posts sin trabajo extra; sirve para el público de más edad y para eventos. Sin objetivo propio por ahora. |
| **WhatsApp Business** | Atención y ventas | Catálogo con los productos, mensaje de bienvenida, respuestas rápidas con horarios y dirección, etiqueta "Instagram" para contar consultas. |
| **TikTok** | No hay | Probar en febrero con los mismos reels (15 s, fotos reales); si no se suma tiempo extra, no es prioridad. |
| **Tienda online** | Tienda Nube, Mercado Libre, Cazagangas | Mantener fotos, tags y categorías ordenadas; el catálogo es el contenido de Marketing. |

## 12. Preguntas para el feedback de Bel
1. ¿La mezcla 35/40/25 es realista con 9 posts por semana y una sola persona armando todo?
2. Los carruseles de producto andan peor que el reel y la foto: ¿cortamos el formato o lo cambiamos?
3. ¿Qué más medirías además de me gusta y comentarios (alcance, guardados, visitas al perfil, clics a la tienda)?
4. ¿Vale la pena TikTok con los mismos reels, o conviene concentrarse en Instagram?
5. ¿Cómo hacer para que el local y las personas aparezcan más sin exponer a los chicos?
6. ¿Los objetivos SMART (900 seguidores, 1,5 comentarios por post, 15 consultas por mes) te parecen bien o los moverías?
7. ¿Alguna colaboración con cuentas de Mendoza que recomiendes para empezar?

## Revisión 19/12 (decidido)
1. **Mezcla vs. calendario:** enero quedaba ~78% de producto y en carrusel, el formato que peor anda. → 2 o 3 posts de producto por semana pasan a reel o foto con pregunta; 35/40/25 queda como meta para febrero.
2. **Comentarios:** 3 en un mes era casi 4 veces más (ni los reels llegan: 1,7). → 1,5 en enero y 3 al 28/2.
3. **Hashtag:** #nochedejuegos mezclaba la tarde de juegos con los posts de producto. → reemplazado por #juegosdemesaargentina (`content.BASE_TAGS`, captions del 20/12 en adelante).
4. **Volumen vs. cuota de Canva** (9 posts por semana, de a un día): si no se llega, priorizar los de comunidad antes que otro carrusel.
5. **Línea de base del local:** empezar ya a preguntar "¿cómo nos conociste?".
6. **Tarde de juegos:** gratis en diciembre; desde enero $5.000 por persona (el precio no va en los posts de juegos).

## Revisión 22/12 (decidido)
1. **Nunca precios** en posts, reels, historias ni guías. Las guías de regalo van por público ("para quién es").
2. **Ganchos con respuesta clara:** un problema del público + para quién es, cuánto dura, qué tan difícil es y dónde está.
3. **Fiestas:** del 24 al 31/12 el local abre de 10 a 13 h y se toman pedidos online hasta las 18 h (en los captions).
   El 23/12 pasa a guía de regalos por público (7 juegos con stock), con historias en secuencia el mismo día.
4. **Reels:** 15 s con fotos reales y texto en pantalla (`guarida.reels`), se publican solos. Calendario:
   22/12 El Monstruo de Colores (publicado) · 26/12 The Gang · 28/12 Hive Pocket · 30/12 Polilla Tramposa.
5. **Imágenes con IA:** solo ilustraciones con el troll; nunca personas ni chicos realistas. Para "chicos sin pantallas",
   fotos reales de la tarde de juegos con permiso de los padres (o solo manos y mesa).
6. **Comentarios y mensajes:** desde el 22/12, borradores automáticos de respuesta (`guarida.respuestas`); lo anterior no se responde.
7. **30/12:** Brass (ludoteca, no se vende) reemplazado por Ark Nova.

## Pendientes
- Grabar fotos o videos reales de partidas en el local: los reels hoy solo tienen fotos de la caja.
- Al subir cada reel, Instagram no deja elegir música por la API: si se quiere audio, agregarlo desde la app.
- Aclarar el post del 14/12 ("Tan solo por $5000 por persona"): el plan dice que en diciembre la tarde de juegos es gratis.
- Plan de enero: 6/1 La Escalera Encantada está sin stock; El Monstruo de Colores se repite el 6/1 y el 27/1.
- Canva: las copias del 23, 24 y 30/12 tienen las láminas viejas (lo que se publica sale del repo).
- Validar en Canva el cambio de formato (reel/foto) de los posts de enero, día por día.
- Seguir de cerca si abre otra tienda de juegos en Maipú (por ahora no hay datos).
- Regenerar el token con `instagram_manage_insights` para medir alcance y guardados.
- Antes de compartir el plan con Bel: decidir si queda el precio de la tarde de juegos y las notas de la competencia (datos internos).
- Reflejar los cambios del 28/12 en la presentación de Canva (auditoría, arquetipos, producto, canales, calendario).

Resuelto el 19/12: agregado de enero aprobado · hoy no hay otra tienda en Maipú · el Instagram de
@aquihaydragonesarg muestra lo mismo que su web · bio nueva pegada en el perfil.
