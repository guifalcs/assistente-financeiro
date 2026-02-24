"""
formatters.py — Formatação de mensagens para o Telegram.

Converte resultados dos services em texto Markdown pronto para envio.
"""

from __future__ import annotations

import calendar
from decimal import Decimal
from typing import TYPE_CHECKING

from babel.numbers import format_currency

if TYPE_CHECKING:
    from execution.core.services import (
        GoalProgress,
        MonthlySummary,
        TransactionResult,
    )

_CURRENCY = "BRL"
_LOCALE = "pt_BR"

# Emojis por categoria (extensível)
_CATEGORY_EMOJI: dict[str, str] = {
    "alimentação": "🍔",
    "alimentacao": "🍔",
    "moradia": "🏠",
    "transporte": "🚗",
    "saúde": "💊",
    "saude": "💊",
    "educação": "📚",
    "educacao": "📚",
    "lazer": "🎮",
    "assinaturas": "📱",
    "vestuário": "👗",
    "vestuario": "👗",
    "salário": "💼",
    "salario": "💼",
    "freela": "💻",
    "investimentos": "📈",
    "outros": "📦",
}


def brl(value: Decimal) -> str:
    """Formata Decimal como R$ 1.234,56"""
    return format_currency(value, _CURRENCY, locale=_LOCALE)


def _emoji(category: str) -> str:
    return _CATEGORY_EMOJI.get(category.lower(), "📌")


def _progress_bar(pct: float, width: int = 10) -> str:
    filled = round(pct / 100 * width)
    filled = min(filled, width)
    return "█" * filled + "░" * (width - filled)


def _month_name(month: int, year: int) -> str:
    months_pt = [
        "", "Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho",
        "Julho", "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro",
    ]
    return f"{months_pt[month]} {year}"


# ── Formatadores públicos ──────────────────────────────────────────────────────

def fmt_expense_added(result: "TransactionResult") -> str:
    lines = [
        "✅ *Gasto registrado!*",
        f"💸 {brl(result.amount)} em *{result.category.title()}*",
    ]
    if result.description:
        lines.append(f"📝 {result.description}")
    lines.append(f"📅 {result.transaction_date.strftime('%d/%m/%Y')}")

    if result.budget_limit is not None and result.budget_pct is not None:
        pct = result.budget_pct
        bar = _progress_bar(pct)
        alert = " ⚠️" if pct >= 100 else (" 🔶" if pct >= 80 else "")
        lines.append("")
        lines.append(
            f"📊 {result.category.title()}: {brl(result.spent_this_month)} / "
            f"{brl(result.budget_limit)} ({pct:.0f}%){alert}"
        )
        lines.append(f"`{bar}`")

    return "\n".join(lines)


def fmt_income_added(result: "TransactionResult") -> str:
    lines = [
        "✅ *Receita registrada!*",
        f"💵 {brl(result.amount)} em *{result.category.title()}*",
    ]
    if result.description:
        lines.append(f"📝 {result.description}")
    lines.append(f"📅 {result.transaction_date.strftime('%d/%m/%Y')}")
    return "\n".join(lines)


def fmt_balance(data: dict) -> str:
    month_label = _month_name(data["month"], data["year"])
    return (
        f"💰 *Saldo — {month_label}*\n\n"
        f"💵 Receitas:  {brl(data['total_income'])}\n"
        f"💸 Gastos:    {brl(data['total_expense'])}\n"
        f"━━━━━━━━━━━━━━━━━━\n"
        f"💰 Saldo:     {brl(data['balance'])}"
    )


def fmt_summary(summary: "MonthlySummary") -> str:
    month_label = _month_name(summary.month, summary.year)
    lines = [
        f"📊 *Resumo — {month_label}*\n",
        f"💸 Total gasto:    {brl(summary.total_expense)}",
        f"💵 Total recebido: {brl(summary.total_income)}",
        f"💰 Saldo:          {brl(summary.balance)}",
        "",
        "*Por categoria:*",
    ]

    for cat in summary.categories:
        emoji = _emoji(cat.category)
        name = cat.category.title().ljust(16)
        total = brl(cat.total).rjust(12)

        if cat.budget_limit and cat.pct_used is not None:
            pct = cat.pct_used
            bar = _progress_bar(pct)
            alert = " ⚠️" if pct >= 100 else (" 🔶" if pct >= 80 else "")
            lines.append(f"{emoji} {name} {total}  `{bar}` {pct:.0f}%{alert}")
        else:
            lines.append(f"{emoji} {name} {total}")

    if not summary.categories:
        lines.append("_Nenhum gasto registrado neste período._")

    return "\n".join(lines)


def fmt_budgets(budgets: list[dict]) -> str:
    if not budgets:
        return "📋 Nenhum orçamento definido ainda.\nUse /orcamento [categoria] [limite]"

    lines = ["📋 *Orçamentos do mês*\n"]
    for b in budgets:
        emoji = _emoji(b["category"])
        pct = b["pct"]
        bar = _progress_bar(pct)
        alert = " ⚠️" if pct >= 100 else (" 🔶" if pct >= 80 else "")
        name = b["category"].title().ljust(14)
        lines.append(
            f"{emoji} {name}  {brl(b['spent'])} / {brl(b['limit'])}\n"
            f"   `{bar}` {pct:.0f}%{alert}"
        )
    return "\n".join(lines)


def fmt_goals(goals: list["GoalProgress"]) -> str:
    if not goals:
        return "🎯 Nenhuma meta definida ainda.\nUse /meta [nome] [valor] [data]"

    lines = ["🎯 *Suas Metas*\n"]
    for gp in goals:
        bar = _progress_bar(gp.pct_complete)
        lines.append(f"*{gp.name}*")
        lines.append(f"   {brl(gp.current_amount)} / {brl(gp.target_amount)} ({gp.pct_complete:.0f}%)")
        lines.append(f"   `{bar}`")
        if gp.target_date:
            lines.append(f"   📅 Prazo: {_month_name(gp.target_date.month, gp.target_date.year)}")
        if gp.months_remaining is not None:
            lines.append(f"   ⏳ {gp.months_remaining} meses restantes")
        if gp.monthly_needed is not None:
            lines.append(f"   📈 Necessário: {brl(gp.monthly_needed)}/mês")
        lines.append("")
    return "\n".join(lines)
