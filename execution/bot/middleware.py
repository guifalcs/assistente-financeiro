"""
middleware.py — Autenticação e logging de requests do Telegram.

Rejeita silenciosamente usuários não autorizados.
Loga todas as interações para auditoria.
"""

from __future__ import annotations

import logging
from functools import wraps
from typing import Callable

from telegram import Update
from telegram.ext import ContextTypes

from execution.core.config import ALLOWED_USER_IDS

logger = logging.getLogger(__name__)


def restricted(func: Callable) -> Callable:
    """
    Decorator que bloqueia handlers para usuários não autorizados.
    Se ALLOWED_USER_IDS estiver vazio, permite todos (modo dev).
    """

    @wraps(func)
    async def wrapper(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        user = update.effective_user
        if not user:
            return

        if ALLOWED_USER_IDS and user.id not in ALLOWED_USER_IDS:
            logger.warning(
                "Acesso negado: user_id=%s username=%s",
                user.id,
                user.username,
            )
            return  # Silencioso — não revela a existência do bot

        logger.info(
            "Comando recebido: user_id=%s | text=%s",
            user.id,
            update.message.text if update.message else "(sem texto)",
        )
        await func(update, context)

    return wrapper


async def log_error(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handler global de erros — loga o erro de forma amigável."""
    logger.error("Erro nao tratado", exc_info=context.error)
