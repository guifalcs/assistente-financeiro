"""
main.py — Entrypoint do Finance Bot.

Bot 100% conversacional: sem comandos, tudo via linguagem natural + Gemini.
Único handler registrado: handle_message (para toda mensagem de texto).

Uso:
    python execution/bot/main.py
"""

import io
import logging
import sys
from pathlib import Path

# Forçar UTF-8 no stdout/stderr (necessário no Windows com console cp1252)
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

# Adiciona a raiz do projeto ao PYTHONPATH para imports absolutos
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from telegram.ext import Application, MessageHandler, filters

from execution.bot.handlers import handle_message
from execution.bot.middleware import log_error
from execution.core.config import LOG_LEVEL, TELEGRAM_BOT_TOKEN
from execution.core.database import check_connection, init_db


def _setup_logging() -> None:
    stream_handler = logging.StreamHandler(sys.stdout)
    stream_handler.setFormatter(
        logging.Formatter("%(asctime)s [%(levelname)s] %(name)s: %(message)s")
    )
    logging.basicConfig(
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        level=getattr(logging, LOG_LEVEL, logging.INFO),
        handlers=[
            stream_handler,
            logging.FileHandler("finance_bot.log", encoding="utf-8"),
        ],
    )


def main() -> None:
    _setup_logging()
    logger = logging.getLogger(__name__)

    logger.info("Verificando conexão com Supabase...")
    if not check_connection():
        logger.critical("Falha na conexão com o banco. Verifique SUPABASE_URL e SUPABASE_KEY no .env")
        sys.exit(1)

    logger.info("Banco OK.")
    init_db()

    logger.info("Iniciando Finance Bot (modo conversacional)...")
    app = Application.builder().token(TELEGRAM_BOT_TOKEN).build()

    # Handler único — toda mensagem de texto passa pelo Gemini
    app.add_handler(MessageHandler(filters.TEXT, handle_message))

    # Handler de erro global
    app.add_error_handler(log_error)

    # Python 3.14: setar event loop explicitamente
    import asyncio
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)

    logger.info("Bot pronto. Pressione Ctrl+C para parar.")
    app.run_polling(allowed_updates=["message"])


if __name__ == "__main__":
    main()
