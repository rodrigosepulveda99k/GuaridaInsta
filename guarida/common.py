"""Utilidades compartidas: .env, sesión HTTP con reintentos, logging y escritura atómica."""
from __future__ import annotations

import json
import logging
import os
import tempfile
from logging.handlers import RotatingFileHandler
from pathlib import Path
from typing import Any

import requests
import truststore
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from guarida.config import DATA, HEADERS, ROOT

truststore.inject_into_ssl()  # usa los certificados de Windows (proxies con CA propia)

_session: requests.Session | None = None


def session() -> requests.Session:
    """Sesión reutilizable con reintentos y backoff exponencial ante errores transitorios."""
    global _session
    if _session is None:
        retry = Retry(total=4, backoff_factor=1.5, status_forcelist=(429, 500, 502, 503, 504),
                      allowed_methods=frozenset({"GET", "HEAD", "OPTIONS"}))
        s = requests.Session()
        s.headers.update(HEADERS)
        s.mount("https://", HTTPAdapter(max_retries=retry))
        s.mount("http://", HTTPAdapter(max_retries=retry))
        _session = s
    return _session


ENV_KEYS = ("IG_USER_ID", "IG_ACCESS_TOKEN", "IG_APP_ID", "IG_APP_SECRET", "TELEGRAM_BOT_TOKEN", "TELEGRAM_CHAT_ID")


def load_env(path: Path | None = None) -> dict[str, str]:
    """Lee KEY=VALUE ignorando comentarios, líneas vacías y comillas.

    Si falta el archivo (p. ej. en GitHub Actions) o una clave, la toma de las variables de entorno.
    """
    path = path or ROOT / ".env"
    env: dict[str, str] = {}
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            env[key.strip()] = value.strip().strip("'\"")
    for key in ENV_KEYS:
        if not env.get(key) and os.environ.get(key):
            env[key] = os.environ[key].strip()
    return env


def update_env(key: str, value: str, path: Path | None = None) -> None:
    """Reemplaza (o agrega) una clave en .env conservando el resto del archivo."""
    path = path or ROOT / ".env"
    lines = path.read_text(encoding="utf-8").splitlines()
    for i, line in enumerate(lines):
        if line.split("=", 1)[0].strip() == key:
            lines[i] = f"{key}={value}"
            break
    else:
        lines.append(f"{key}={value}")
    write_text_atomic(path, "\n".join(lines) + "\n")


def write_text_atomic(path: Path, text: str) -> None:
    """Escribe en un temporal y reemplaza, para no dejar archivos a medias si se corta."""
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=path.name + ".", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(text)
        os.replace(tmp, path)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise


def write_json_atomic(path: Path, data: Any, **kw: Any) -> None:
    kw.setdefault("ensure_ascii", False)
    kw.setdefault("indent", 1)
    write_text_atomic(path, json.dumps(data, **kw))


def get_logger(name: str, logfile: Path | None = None) -> logging.Logger:
    """Logger a consola y a archivo con rotación (1 MB x 3)."""
    logger = logging.getLogger(name)
    if logger.handlers:
        return logger
    logger.setLevel(logging.INFO)
    fmt = logging.Formatter("%(asctime)s %(message)s", "%Y-%m-%d %H:%M:%S")
    console = logging.StreamHandler()
    console.setFormatter(fmt)
    logger.addHandler(console)
    logfile = logfile or DATA / f"{name}.log"
    logfile.parent.mkdir(parents=True, exist_ok=True)
    fh = RotatingFileHandler(logfile, maxBytes=1_000_000, backupCount=3, encoding="utf-8")
    fh.setFormatter(fmt)
    logger.addHandler(fh)
    return logger
