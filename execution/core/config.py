"""
config.py — Configurações centralizadas do Finance Bot.
Lê variáveis do .env e expõe como constantes tipadas.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Raiz do projeto (dois níveis acima deste arquivo)
BASE_DIR = Path(__file__).resolve().parent.parent.parent

load_dotenv(BASE_DIR / ".env")


# ── Telegram ──────────────────────────────────────────────────────────────────

TELEGRAM_BOT_TOKEN: str = os.environ["TELEGRAM_BOT_TOKEN"]

_raw_allowed = os.getenv("TELEGRAM_ALLOWED_USERS", "")
ALLOWED_USER_IDS: set[int] = (
    {int(uid.strip()) for uid in _raw_allowed.split(",") if uid.strip()}
    if _raw_allowed
    else set()
)


# ── Supabase (REST API via HTTPS) ────────────────────────────────────────────

SUPABASE_URL: str = os.environ["SUPABASE_URL"].rstrip("/")
SUPABASE_KEY: str = os.environ["SUPABASE_KEY"]


# ── Gemini AI ─────────────────────────────────────────────────────────────────

GEMINI_API_KEY: str = os.environ["GEMINI_API_KEY"]
GEMINI_MODEL: str = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")


# ── Gerais ────────────────────────────────────────────────────────────────────

LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO").upper()
TIMEZONE: str = os.getenv("TIMEZONE", "America/Sao_Paulo")
DEFAULT_CURRENCY: str = os.getenv("DEFAULT_CURRENCY", "BRL")

# Diretório para arquivos temporários (gráficos, relatórios)
TMP_DIR: Path = BASE_DIR / ".tmp"
TMP_DIR.mkdir(exist_ok=True)
