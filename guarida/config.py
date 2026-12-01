"""Configuración central: rutas, tienda, horarios y hashtags."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

STORE = "https://www.guaridadeltroll.com.ar"
HEADERS = {"User-Agent": "Mozilla/5.0 (GuaridaMarketingBot)"}
GRAPH_API = "https://graph.facebook.com/v21.0"

TAGS = "#juegosdemesa #boardgames #guaridadeltroll #mendoza #maipu #juegosdecartas #noche_de_juegos"

PUBLISH_HOUR = 13  # hora local a la que corre la tarea programada
MAX_ATTEMPTS = 3
TOKEN_WARN_DAYS = 45  # el token dura ~60 días
TOKEN_RENEW_DAYS = 30
HTTP_TIMEOUT = 60
USD_DROP_ALERT = 0.35  # alerta si el precio en USD de un producto cae 35% o más vs. el snapshot
BLUE_URL = "https://dolarhoy.com/cotizaciondolaroficial"
PRICES_DIR = ROOT / "precios"
