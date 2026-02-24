"""
handlers.py — Handler conversacional único do Finance Bot.

Toda mensagem passa pelo Gemini (ai.parse_intent), que identifica a intenção
e extrai os parâmetros. Sem dependência de comandos.

Fluxo:
  mensagem → parse_intent() → executa service → resposta formatada ou reply do Gemini

Diretiva: directives/bot_overview.md
"""

from __future__ import annotations

import calendar
import logging
from datetime import date
from decimal import Decimal

from telegram import Update
from telegram.ext import ContextTypes

from execution.bot.middleware import restricted
from execution.core import services
from execution.core.ai import parse_intent
from execution.utils import formatters, validators

logger = logging.getLogger(__name__)


@restricted
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    Handler único para toda e qualquer mensagem de texto.
    Roteia via Gemini — sem comandos, conversa natural.
    """
    text = (update.message.text or "").strip()
    if not text:
        return

    await update.message.chat.send_action("typing")

    parsed = parse_intent(text)
    intent = parsed.get("intent", "unknown")
    params = parsed.get("params", {})
    reply = parsed.get("reply")

    # ── Operações financeiras ──────────────────────────────────────────────────

    if intent == "expense":
        try:
            amount = validators.parse_amount(str(params["amount"]))
            category = str(params.get("category", "outros"))
            description = str(params.get("description", ""))
            result = services.add_transaction(
                type="expense", amount=amount, category=category, description=description
            )
            await update.message.reply_markdown(formatters.fmt_expense_added(result))
        except (ValueError, KeyError) as e:
            await update.message.reply_text(
                "Não consegui identificar o valor do gasto. "
                "Pode me dizer assim: _\"gastei 45 reais no almoço\"_?",
                parse_mode="Markdown",
            )

    elif intent == "income":
        try:
            amount = validators.parse_amount(str(params["amount"]))
            category = str(params.get("category", "outros"))
            description = str(params.get("description", ""))
            result = services.add_transaction(
                type="income", amount=amount, category=category, description=description
            )
            await update.message.reply_markdown(formatters.fmt_income_added(result))
        except (ValueError, KeyError) as e:
            await update.message.reply_text(
                "Não consegui identificar o valor da receita. "
                "Pode me dizer assim: _\"recebi 5000 reais de salário\"_?",
                parse_mode="Markdown",
            )

    elif intent == "balance":
        data = services.get_balance(params.get("month"), params.get("year"))
        await update.message.reply_markdown(formatters.fmt_balance(data))

    elif intent == "summary":
        summary = services.get_summary(params.get("month"), params.get("year"))
        await update.message.reply_markdown(formatters.fmt_summary(summary))

    elif intent == "history":
        rows = services.get_transactions(
            category=params.get("category"),
            month=params.get("month"),
            year=params.get("year"),
            limit=10,
        )
        if not rows:
            await update.message.reply_text("Nenhuma transação encontrada para esse período.")
        else:
            lines = ["📋 *Últimas transações*\n"]
            for r in rows:
                emoji = "💸" if r["type"] == "expense" else "💵"
                desc = f" — {r['description']}" if r.get("description") else ""
                lines.append(
                    f"{emoji} {formatters.brl(Decimal(str(r['amount'])))} "
                    f"*{r['category'].title()}*{desc}\n"
                    f"   📅 {r['transaction_date']}"
                )
            await update.message.reply_markdown("\n".join(lines))

    elif intent == "budget_set":
        try:
            category = str(params["category"])
            limit = validators.parse_amount(str(params["limit"]))
            row = services.set_budget(category, limit)
            await update.message.reply_text(
                f"Limite definido! {category.title()}: "
                f"{formatters.brl(Decimal(str(row['monthly_limit'])))}/mês"
            )
        except (ValueError, KeyError) as e:
            await update.message.reply_text(
                "Preciso saber a categoria e o valor. "
                "Exemplo: _\"limite de 600 reais para alimentação\"_",
                parse_mode="Markdown",
            )

    elif intent == "budgets":
        budgets = services.get_budgets()
        await update.message.reply_markdown(formatters.fmt_budgets(budgets))

    elif intent == "goal_set":
        try:
            name = str(params["name"])
            amount = validators.parse_amount(str(params["amount"]))
            target_date = None
            tm, ty = params.get("target_month"), params.get("target_year")
            if tm and ty:
                target_date = date(int(ty), int(tm), calendar.monthrange(int(ty), int(tm))[1])
            row = services.set_goal(name, amount, target_date)
            deadline = f" até {target_date.strftime('%m/%Y')}" if target_date else ""
            await update.message.reply_text(
                f"Meta criada! *{row['name']}*: "
                f"{formatters.brl(Decimal(str(row['target_amount'])))}{deadline}",
                parse_mode="Markdown",
            )
        except (ValueError, KeyError) as e:
            await update.message.reply_text(
                "Preciso do nome e valor da meta. "
                "Exemplo: _\"quero guardar 10000 para viagem até dezembro de 2026\"_",
                parse_mode="Markdown",
            )

    elif intent == "goals":
        goals = services.get_goals()
        await update.message.reply_markdown(formatters.fmt_goals(goals))

    # ── Conversa natural (reply vem do Gemini) ────────────────────────────────

    elif intent in ("chat", "unknown"):
        if reply:
            await update.message.reply_text(reply, parse_mode="Markdown")
        else:
            await update.message.reply_text(
                "Pode me contar mais? Posso registrar gastos, receitas, "
                "mostrar seu saldo, resumo mensal, orçamentos e metas."
            )

    else:
        await update.message.reply_text(
            "Não reconheci essa intenção. Tente: "
            "_\"gastei 50 no almoço\"_, _\"qual meu saldo?\"_, _\"resumo do mês\"_.",
            parse_mode="Markdown",
        )
