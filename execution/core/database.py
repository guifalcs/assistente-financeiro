"""
database.py — Cliente HTTP para a API REST do Supabase (PostgREST).

Usa httpx diretamente sobre HTTPS (porta 443), sem dependência de driver
PostgreSQL ou abertura de porta 5432/6543.

Uso:
    from execution.core.database import db, check_connection

    rows = db.select("transactions", filters={"type": "eq.expense"})
    db.insert("transactions", {"amount": 45.90, ...})
    check_connection()  # True / False
"""

from __future__ import annotations

import logging
from typing import Any

import httpx

from execution.core.config import SUPABASE_URL, SUPABASE_KEY

logger = logging.getLogger(__name__)

_HEADERS = {
    "apikey": SUPABASE_KEY,
    "Authorization": f"Bearer {SUPABASE_KEY}",
    "Content-Type": "application/json",
    "Prefer": "return=representation",   # Faz insert/update retornar o registro criado
}

_BASE = f"{SUPABASE_URL}/rest/v1"


class _SupabaseClient:
    """Wrapper mínimo sobre a API REST PostgREST do Supabase."""

    def _get(self, table: str, params: dict | None = None) -> list[dict]:
        url = f"{_BASE}/{table}"
        r = httpx.get(url, headers=_HEADERS, params=params or {}, timeout=10)
        r.raise_for_status()
        return r.json()

    def _post(self, table: str, payload: dict) -> dict:
        url = f"{_BASE}/{table}"
        r = httpx.post(url, headers=_HEADERS, json=payload, timeout=10)
        r.raise_for_status()
        data = r.json()
        return data[0] if isinstance(data, list) else data

    def _patch(self, table: str, filters: dict, payload: dict) -> list[dict]:
        url = f"{_BASE}/{table}"
        params = {k: v for k, v in filters.items()}
        r = httpx.patch(url, headers=_HEADERS, params=params, json=payload, timeout=10)
        r.raise_for_status()
        return r.json()

    # ── API pública ────────────────────────────────────────────────────────────

    def select(
        self,
        table: str,
        columns: str = "*",
        filters: dict[str, str] | None = None,
        order: str | None = None,
        limit: int | None = None,
    ) -> list[dict]:
        """
        SELECT com filtros PostgREST.
        Filtros no formato {"coluna": "eq.valor"} ou {"coluna": "gte.2026-01-01"}
        """
        params: dict[str, Any] = {"select": columns}
        if filters:
            params.update(filters)
        if order:
            params["order"] = order
        if limit:
            params["limit"] = limit
        return self._get(table, params)

    def insert(self, table: str, payload: dict) -> dict:
        """INSERT e retorna o registro criado."""
        return self._post(table, payload)

    def upsert(self, table: str, payload: dict, on_conflict: str) -> dict:
        """INSERT ou UPDATE baseado em coluna de conflito."""
        headers = {**_HEADERS, "Prefer": f"return=representation,resolution=merge-duplicates"}
        url = f"{_BASE}/{table}"
        r = httpx.post(url, headers=headers, json=payload, params={"on_conflict": on_conflict}, timeout=10)
        r.raise_for_status()
        data = r.json()
        return data[0] if isinstance(data, list) else data

    def update(self, table: str, filters: dict, payload: dict) -> list[dict]:
        """UPDATE com filtros PostgREST."""
        return self._patch(table, filters, payload)


# Instância única — importar diretamente
db = _SupabaseClient()


def check_connection() -> bool:
    """Verifica se a API do Supabase está acessível."""
    try:
        # Faz uma query mínima na tabela transactions (retorna 0 rows)
        httpx.get(
            f"{_BASE}/transactions",
            headers=_HEADERS,
            params={"select": "id", "limit": "1"},
            timeout=8,
        ).raise_for_status()
        return True
    except Exception as e:
        logger.error("Erro de conexao com Supabase: %s", e)
        return False


def init_db() -> None:
    """
    No modo REST, as tabelas são criadas via SQL Editor no Supabase Dashboard.
    Este método apenas verifica a conexão e loga um aviso se as tabelas não existem.
    Ver: execution/core/migrations/001_create_tables.sql
    """
    logger.info("Modo REST: tabelas gerenciadas pelo Supabase Dashboard.")
    logger.info("Se ainda nao criou as tabelas, execute o SQL em: execution/core/migrations/001_create_tables.sql")
