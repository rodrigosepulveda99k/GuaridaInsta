# La Guarida – automatización de Instagram

Genera el contenido de la tienda (catálogo, galerías, láminas) y publica una entrada diaria del calendario.

## Instalación

```
pip install -r requirements.txt        # o requirements-dev.txt para correr los tests
copy .env.example .env                 # completar IG_USER_ID e IG_ACCESS_TOKEN
```

## Flujo

| Paso | Comando |
|------|---------|
| Catálogo de la tienda | `python -m guarida.catalog` |
| Fotos de productos / galerías | `python -m guarida.assets`, `python -m guarida.gallery`, `python -m guarida.puzzles` |
| Generar calendario y láminas | `python -m guarida.plan` (`--day 5` para un solo día) |
| Publicar lo de hoy | `python -m guarida.scheduler` (`--dry-run` para probar) |
| Métricas de los posts | `python -m guarida.insights` → `data/metrics.json` |
| Tests | `python -m pytest` |

## Publicación diaria

### Sin la PC prendida (GitHub Actions)

El workflow `.github/workflows/publish.yml` corre todos los días a las 13:00 (Argentina), más un reintento a las
14:30 que no duplica porque antes consulta Instagram. Publica las láminas ya generadas que están en
`data/calendar/`, que Instagram lee directo desde `raw.githubusercontent.com` (por eso el repo debe ser público).

1. Cargá los secretos en el repo (Settings → Secrets → Actions): `IG_USER_ID`, `IG_ACCESS_TOKEN` y, opcionales,
   `IG_APP_ID`, `IG_APP_SECRET`, `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`.
2. Las láminas usan fuentes de Windows, así que se generan en tu PC: `python -m guarida.catalog`,
   `python -m guarida.plan`, y después `git add data/calendar.json data/calendar` + commit + push.
3. Probalo a mano en Actions → "Publicar en Instagram" → Run workflow (con `dry_run`).

Si falla, el job queda en rojo y GitHub te manda un mail. El token no se renueva solo en este modo: con
`IG_APP_ID`/`IG_APP_SECRET` avisa por Telegram cuando faltan 15 días; renovalo y actualizá el secreto
`IG_ACCESS_TOKEN`. GitHub desactiva los workflows programados tras 60 días sin actividad en el repo.

### En tu PC (Task Scheduler)
```
powershell -ExecutionPolicy Bypass -File scripts\install_task.ps1            # tarea diaria a las 13:00
powershell -ExecutionPolicy Bypass -File scripts\install_task.ps1 -RequireApproval
```

Con `--require-approval` el scheduler no publica hasta que apruebes el día:
`python -m guarida.scheduler --approve 2026-12-05`.

## Token de Instagram

Dura ~60 días. Si agregás `IG_APP_ID` e `IG_APP_SECRET` al `.env`, el scheduler consulta el vencimiento real y lo
renueva solo cuando faltan 30 días o menos. Sin esas claves estima el vencimiento por la fecha del `.env` y avisa.

## Avisos

Los errores se escriben en `data/ALERTA.txt`, se muestran como globo de Windows y, si completás
`TELEGRAM_BOT_TOKEN` y `TELEGRAM_CHAT_ID`, llegan también por Telegram.

## Calidad, diseño y aprendizaje

- **Validador** (`python -m guarida.quality --date AAAA-MM-DD --live`): antes de publicar, el scheduler revisa caption, láminas (cantidad, tamaño 1080x1350, peso), textos desactualizados y, en vivo, que el precio y el stock de cada producto coincidan con la tienda. Un error frena la publicación y avisa (workflow en rojo). `--skip-live` en el scheduler omite la consulta a la tienda.
- **Temas de diseño** (`THEMES` en `images.py`): `plan.py` rota entre `clasico`, `noche`, `fuego` y `bosque`, sin repetir en días seguidos. Cada día del calendario guarda `kind`, `theme`, `end` y `products`.
- **Aprendizajes** (`python -m guarida.learn --fetch`): cruza las métricas de Instagram con esos datos y escribe `learnings/APRENDIZAJES.md` (alcance, guardados y engagement por tipo, tema, cierre y cantidad de productos). Corre solo los lunes con el workflow `Aprendizajes`.

- **Proveedores** (`python -m guarida.suppliers`): lee los Excel de Invictvs y Maldon desde Descargas (o `GUARIDA_DOWNLOADS`), detecta productos nuevos comparando versiones, los cruza con la tienda y sugiere posts en `proveedores/NUEVOS.md`. Esa carpeta no se sube (tiene costos mayoristas). Ver `PROVEEDORES.md`.

## Notas

- `data/` (salvo `calendar.json` y `calendar/`) y `.env` no se versionan. Los logs rotan (1 MB x 3).
- `assets/` pesa ~110 MB; si crece mucho conviene pasarlo a Git LFS.
- Las fotos de `assets/gallery` provienen de BoardGameGeek y Amazon: revisar su uso antes de publicarlas.
- Configuración central (rutas, tienda, hashtags, horario, intentos) en `guarida/config.py`.
