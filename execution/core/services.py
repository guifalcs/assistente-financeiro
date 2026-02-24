"""
services.py — Lógica de negócio do Finance Bot.

Todas as funções usam execution.core.database.db (cliente REST Supabase via HTTPS).
Aggregações são feitas em Python — adequado para volume de um app pessoal.
"""

from __future__ import annotations

import calendar
from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal
from typing import Optional

import pytz

from execution.core.config import TIMEZONE
from execution.core.database import db

_tz = pytz.timezone(TIMEZONE)


def _today() -> date:
    return datetime.now(_tz).date()


def _current_month_year() -> tuple[int, int]:
    today = _today()
    return today.month, today.year


def _month_range(month: int, year: int) -> tuple[date, date]:
    last_day = calendar.monthrange(year, month)[1]
    return date(year, month, 1), date(year, month, last_day)


def _normalize_category(cat: str) -> str:
    return cat.strip().lower()


def _resolve_period(month: Optional[int], year: Optional[int]) -> tuple[int, int]:
    m, y = _current_month_year()
    return (month or m, year or y)


def _dec(value) -> Decimal:
    """Converte string/float/int do JSON em Decimal."""
    return Decimal(str(value)) if value is not None else Decimal("0")


# ── Dataclasses de resultado ───────────────────────────────────────────────────

@dataclass
class TransactionResult:
    id: int
    type: str
    amount: Decimal
    category: str
    description: Optional[str]
    transaction_date: date
    budget_limit: Optional[Decimal]
    spent_this_month: Decimal
    budget_pct: Optional[float]


@dataclass
class CategorySummary:
    category: str
    total: Decimal
    budget_limit: Optional[Decimal]
    pct_used: Optional[float]


@dataclass
class MonthlySummary:
    month: int
    year: int
    total_income: Decimal
    total_expense: Decimal
    balance: Decimal
    categories: list[CategorySummary]


@dataclass
class GoalProgress:
    id: int
    name: str
    target_amount: Decimal
    current_amount: Decimal
    target_date: Optional[date]
    pct_complete: float
    months_remaining: Optional[int]
    monthly_needed: Optional[Decimal]


# ── Transações ────────────────────────────────────────────────────────────────

def add_transaction(
    *,
    type: str,
    amount: Decimal,
    category: str,
    description: str = "",
    transaction_date: Optional[date] = None,
) -> TransactionResult:
    """Registra um gasto ou receita e retorna resultado com contexto de orçamento."""
    assert type in ("expense", "income")
    tx_date = transaction_date or _today()
    category = _normalize_category(category)

    row = db.insert("transactions", {
        "type": type,
        "amount": str(amount),
        "category": category,
        "description": description or None,
        "transaction_date": tx_date.isoformat(),
    })

    # Calcular contexto de orçamento (somente para despesas)
    budget_limit = None
    spent = Decimal("0")
    budget_pct = None

    if type == "expense":
        spent = _get_category_spent(category, tx_date.month, tx_date.year)
        budgets = db.select("budgets", filters={"category": f"eq.{category}"})
        if budgets:
            budget_limit = _dec(budgets[0]["monthly_limit"])
            budget_pct = float(spent / budget_limit * 100)

    return TransactionResult(
        id=row["id"],
        type=row["type"],
        amount=_dec(row["amount"]),
        category=row["category"],
        description=row.get("description"),
        transaction_date=date.fromisoformat(row["transaction_date"]),
        budget_limit=budget_limit,
        spent_this_month=spent,
        budget_pct=budget_pct,
    )


def _get_category_spent(category: str, month: int, year: int) -> Decimal:
    start, end = _month_range(month, year)
    rows = db.select("transactions", filters={
        "type": "eq.expense",
        "category": f"eq.{category}",
        "transaction_date": f"gte.{start.isoformat()}",
        "transaction_date": f"lte.{end.isoformat()}",
    })
    # Nota: dois filtros na mesma coluna via dict sobrescreve — usar lista de tuplas
    rows = db.select("transactions", filters={
        "type": "eq.expense",
        "category": f"eq.{category}",
    })
    # Filtrar datas em Python
    rows = [
        r for r in rows
        if start <= date.fromisoformat(r["transaction_date"]) <= end
    ]
    return sum((_dec(r["amount"]) for r in rows), Decimal("0"))


# ── Consultas ─────────────────────────────────────────────────────────────────

def get_balance(month: Optional[int] = None, year: Optional[int] = None) -> dict:
    m, y = _resolve_period(month, year)
    start, end = _month_range(m, y)

    rows = db.select("transactions")
    rows_month = [
        r for r in rows
        if start <= date.fromisoformat(r["transaction_date"]) <= end
    ]

    income = sum((_dec(r["amount"]) for r in rows_month if r["type"] == "income"), Decimal("0"))
    expense = sum((_dec(r["amount"]) for r in rows_month if r["type"] == "expense"), Decimal("0"))

    return {
        "month": m,
        "year": y,
        "total_income": income,
        "total_expense": expense,
        "balance": income - expense,
    }


def get_summary(month: Optional[int] = None, year: Optional[int] = None) -> MonthlySummary:
    m, y = _resolve_period(month, year)
    start, end = _month_range(m, y)

    rows = db.select("transactions")
    rows_month = [
        r for r in rows
        if start <= date.fromisoformat(r["transaction_date"]) <= end
    ]

    income = sum((_dec(r["amount"]) for r in rows_month if r["type"] == "income"), Decimal("0"))

    # Agregar despesas por categoria
    by_cat: dict[str, Decimal] = {}
    for r in rows_month:
        if r["type"] == "expense":
            by_cat[r["category"]] = by_cat.get(r["category"], Decimal("0")) + _dec(r["amount"])

    # Buscar orçamentos
    budget_map = {b["category"]: _dec(b["monthly_limit"]) for b in db.select("budgets")}

    categories = []
    total_expense = Decimal("0")
    for cat, total in sorted(by_cat.items(), key=lambda x: x[1], reverse=True):
        total_expense += total
        limit = budget_map.get(cat)
        pct = float(total / limit * 100) if limit else None
        categories.append(CategorySummary(category=cat, total=total, budget_limit=limit, pct_used=pct))

    return MonthlySummary(
        month=m, year=y,
        total_income=income,
        total_expense=total_expense,
        balance=income - total_expense,
        categories=categories,
    )


def get_transactions(
    *,
    category: Optional[str] = None,
    month: Optional[int] = None,
    year: Optional[int] = None,
    limit: int = 10,
) -> list[dict]:
    m, y = _resolve_period(month, year)
    start, end = _month_range(m, y)

    rows = db.select("transactions", order="transaction_date.desc")
    rows = [
        r for r in rows
        if start <= date.fromisoformat(r["transaction_date"]) <= end
    ]
    if category:
        cat = _normalize_category(category)
        rows = [r for r in rows if r["category"] == cat]

    return rows[:limit]


# ── Orçamentos ────────────────────────────────────────────────────────────────

def set_budget(category: str, monthly_limit: Decimal):
    category = _normalize_category(category)
    result = db.upsert(
        "budgets",
        {"category": category, "monthly_limit": str(monthly_limit)},
        on_conflict="category",
    )
    return result


def get_budgets(month: Optional[int] = None, year: Optional[int] = None) -> list[dict]:
    m, y = _resolve_period(month, year)
    budgets = db.select("budgets", order="category.asc")
    result = []
    for b in budgets:
        cat = b["category"]
        spent = _get_category_spent(cat, m, y)
        limit = _dec(b["monthly_limit"])
        result.append({
            "category": cat,
            "limit": limit,
            "spent": spent,
            "pct": float(spent / limit * 100),
        })
    return result


# ── Metas ─────────────────────────────────────────────────────────────────────

def set_goal(name: str, target_amount: Decimal, target_date: Optional[date] = None):
    payload = {
        "name": name,
        "target_amount": str(target_amount),
        "current_amount": "0",
    }
    if target_date:
        payload["target_date"] = target_date.isoformat()
    return db.insert("goals", payload)


def get_goals() -> list[GoalProgress]:
    today = _today()
    rows = db.select("goals", order="created_at.asc")
    result = []
    for g in rows:
        target = _dec(g["target_amount"])
        current = _dec(g["current_amount"])
        pct = float(current / target * 100) if target else 0

        months_remaining = None
        monthly_needed = None
        td = date.fromisoformat(g["target_date"]) if g.get("target_date") else None
        if td:
            diff = (td.year - today.year) * 12 + (td.month - today.month)
            months_remaining = max(diff, 0)
            remaining = target - current
            if months_remaining > 0:
                monthly_needed = remaining / months_remaining

        result.append(GoalProgress(
            id=g["id"],
            name=g["name"],
            target_amount=target,
            current_amount=current,
            target_date=td,
            pct_complete=pct,
            months_remaining=months_remaining,
            monthly_needed=monthly_needed,
        ))
    return result
