"""
validators.py — Validação e parsing de inputs do usuário.

Funções retornam valores tipados ou levantam ValueError com mensagem amigável.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal, InvalidOperation
from typing import Optional


def parse_amount(raw: str) -> Decimal:
    """
    Converte string de valor monetário em Decimal.
    Aceita: '45.90', '45,90', '1.234,56', '1234.56'
    """
    # Normalizar separadores brasileiros
    cleaned = raw.strip().replace("R$", "").replace(" ", "")

    # Detectar formato brasileiro (vírgula como decimal)
    if "," in cleaned and "." in cleaned:
        # Formato: 1.234,56 → remover ponto de milhar, trocar vírgula
        cleaned = cleaned.replace(".", "").replace(",", ".")
    elif "," in cleaned:
        # Formato: 45,90 → trocar vírgula por ponto
        cleaned = cleaned.replace(",", ".")

    try:
        value = Decimal(cleaned)
    except InvalidOperation:
        raise ValueError(f"Valor inválido: '{raw}'. Use ex.: 45.90 ou 1.234,56")

    if value <= 0:
        raise ValueError("O valor deve ser maior que zero.")

    return value


def parse_month_year(raw: str) -> tuple[int, int]:
    """
    Parse de período no formato MM/YYYY.
    Exemplos: '02/2026', '2/2026'
    """
    parts = raw.strip().split("/")
    if len(parts) != 2:
        raise ValueError("Formato inválido. Use MM/AAAA (ex.: 02/2026)")
    try:
        month = int(parts[0])
        year = int(parts[1])
    except ValueError:
        raise ValueError("Formato inválido. Use MM/AAAA (ex.: 02/2026)")

    if not (1 <= month <= 12):
        raise ValueError("Mês deve ser entre 01 e 12.")
    if year < 2000 or year > 2100:
        raise ValueError("Ano inválido.")

    return month, year


def parse_date(raw: str) -> date:
    """Parse de data no formato DD/MM/YYYY."""
    try:
        day, month, year = raw.strip().split("/")
        return date(int(year), int(month), int(day))
    except Exception:
        raise ValueError("Data inválida. Use DD/MM/AAAA (ex.: 23/02/2026)")


def parse_command_args(text: str, min_parts: int = 1) -> list[str]:
    """
    Divide o texto em partes, ignorando o comando inicial (/gasto etc).
    Retorna lista de strings. Lança ValueError se houver menos que min_parts.
    """
    parts = text.strip().split(maxsplit=1)
    # Remove o comando (/gasto, /receita etc)
    args = parts[1].split(maxsplit=min_parts - 1) if len(parts) > 1 else []

    if len(args) < min_parts:
        raise ValueError(
            f"Argumentos insuficientes. Esperado mínimo {min_parts}, recebido {len(args)}."
        )
    return args
