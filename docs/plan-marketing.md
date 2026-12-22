# Plan de marketing en redes – La Guarida del Troll

Armado el 19/12/2026 a partir del cuadernillo de asesoría (redes sociales para emprendedores).
Los datos de la auditoría son reales (API de Instagram, 19/12) y la competencia está relevada de su web.
Lo marcado *(a confirmar)* hay que validarlo. Versión para presentar: Canva, "Plan de marketing en redes – La Guarida del Troll".

## 1. Brief: análisis de situación
- **Negocio:** tienda de juegos de mesa. Local 12, Paseo Alta Italia, Maipú, Mendoza. Abrió el 7/12/2026.
- **Canales de venta:** local, Tienda Nube (guaridadeltroll.com.ar), Mercado Libre, Cazagangas. Envíos a todo el país.
- **Horario:** lunes a jueves 18 a 21 h · viernes hasta las 23 h · sábados 10 a 23 h · domingo cerrado.
- **Diferencial:** tarde de juegos en el local (sin reserva; gratis en diciembre, desde enero $5.000 por persona) con consumición (gaseosas y snacks), recomendación en persona, variedad para todos los públicos.
- **Condiciones:** 10% off por transferencia o efectivo, 3 cuotas sin interés.
- **Foco:** B2C.
- **Misión** *(propuesta)*: que más gente en Mendoza se junte a jugar, y ayudar a cada uno a encontrar su juego.

## 2. Arquetipos de cliente *(a confirmar con lo que se ve en el local)*
| | **Martín, "el jugador"** | **Caro, "la que busca un regalo/plan"** |
|---|---|---|
| Perfil | 25-40 años, Maipú/Godoy Cruz, ya tiene Catan y quiere más | 28-45, con pareja o hijos, no sabe de juegos |
| Redes | Instagram, YouTube (reseñas), grupos de WhatsApp | Instagram, WhatsApp |
| Busca | Novedades, comparaciones, alguien que sepa | Que le recomienden algo fácil y seguro |
| Miedo | Comprar uno que no le guste o que nadie quiera jugar | Regalar algo complicado que quede en el estante |
| Contenido | Versus, "para expertos", eventos | Listas por público, "fácil de explicar", reels cortos |

## 3. Auditoría de Instagram (19/12/2026)
- 651 seguidores · 126 seguidos · 42 posts.

| Formato | Posts | Likes prom. | Comentarios prom. |
|---|---|---|---|
| Video/Reel | 9 | 13,8 | 1,7 |
| Foto | 9 | 9,8 | 1,1 |
| Carrusel | 24 | 5,2 | 0,3 |

- **Mejores:** apertura del local (47 likes, 9 comentarios), reel "¿Y vos qué team sos?" (31), anuncio de apertura (24).
- **Peores:** carruseles de producto de diciembre (2 likes, 0 comentarios).
- **Conclusión:** la gente responde a lo humano y al video, no a la ficha de producto.
- **Falta medir:** alcance, guardados y demografía. El token no tiene `instagram_manage_insights`; agregarlo al regenerarlo.
- Para actualizar: `python -m guarida.insights --limit 50` (guarda `data/metrics.json`).

## 4. Competencia

### Directa: Aquí Hay Dragones (relevado 19/12/2026)
Fuentes: aquihaydragones.com.ar (inicio, contacto, eventos, Socio Oro) y enmendoza.com/negocio/aqui-hay-dragones.

| Factor | Aquí Hay Dragones | La Guarida del Troll |
|---|---|---|
| Ubicación | Gutiérrez 323, Ciudad de Mendoza (centro) + Avellaneda 34, Córdoba | Local 12, Paseo Alta Italia, Maipú |
| Horario | Mar a sáb 10-13 y 17-21 h, domingo cerrado | Lun a jue 18-21 h, vie hasta 23 h, sáb 10-23 h, domingo cerrado |
| Productos | Juegos modernos por categoría (estrategia, familiar, party, cooperativo, solitario, 2 jugadores), TCG (Magic, Yu-Gi-Oh!, One Piece, Star Wars Unlimited, Pokémon), rol, artesanales, gift card | Juegos de mesa para todos los públicos, Pokémon TCG |
| Servicio | Espacio lúdico con cafetería, biblioteca para jugar en el lugar, noches de D&D, eventos con entrada paga | Tarde de juegos en el local, sin reserva, por orden de llegada (gratis en diciembre; desde enero $5.000 por persona) · consumición: gaseosas y snacks |
| Fidelización | Suscripción mensual "Socio Oro" (alta por WhatsApp) | Sin programa todavía |
| Venta | Tienda Nube con envío a todo el país, WhatsApp | Local, Tienda Nube, Mercado Libre, Cazagangas, envíos a todo el país |
| Redes | Instagram @aquihaydragonesarg, Facebook /haydragones | Instagram @guaridadeltroll |

- **Qué hacen bien:** se venden como lugar para ir (café, eventos, rol), no solo como tienda; tienen membresía y comunidad de TCG.
- **Hueco que deja:** Maipú y alrededores; los lunes (cierran) y los viernes y sábados a la noche (cierran a las 21 h); jugar sin reserva.
- **Su Instagram** (revisado a mano el 19/12): muestra lo mismo que la web; no suma diferencias nuevas.

### Indirecta
- Mercado Libre (precio), reseñas de YouTube (información), otros planes de salida (bares, cine).

## 5. FODA
| **Fortalezas** | **Oportunidades** |
|---|---|
| Única tienda de juegos en Maipú (a dic. 2026) · abierto vie y sáb hasta las 23 h · tarde de juegos sin reserva (gratis en diciembre: sirve para que conozcan el local) · venta online en 3 plataformas · recomendación en persona | Reyes y vacaciones · juegos como plan sin pantallas · público de Maipú, Luján y Godoy Cruz que no quiere ir al centro · programa de fidelización propio |
| **Debilidades** | **Amenazas** |
| Cuenta chica y nueva · contenido muy de catálogo · pocos videos · sin cafetería (solo gaseosas y snacks) ni membresía · horario acotado entre semana | Aquí Hay Dragones (más instalado, café, eventos y TCG) · posible nueva tienda en Maipú (sin datos aún) · precios de Mercado Libre · dólar e importados · baja de consumo en enero |

## 6. Objetivos SMART
1. **Seguidores:** de 651 a 850 al 28/2/2027.
2. **Comentarios:** de 0,8 a 1,5 por post en promedio en enero y a 3 al 28/2/2027.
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

## 10. Atención y medición
- Responder DMs y comentarios en el día; no borrar los negativos, responderlos con respeto.
- Una vez por mes: `python -m guarida.insights` y comparar contra los objetivos SMART.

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
   22/12 El Monstruo de Colores (publicado) · 26/12 The Gang · 28/12 Hive Pocket · 30/12 Polilla Tramposa · 2/1 Sunrise Sunset.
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

Resuelto el 19/12: agregado de enero aprobado · hoy no hay otra tienda en Maipú · el Instagram de
@aquihaydragonesarg muestra lo mismo que su web · bio nueva pegada en el perfil.
