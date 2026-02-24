"""
ai.py — Cérebro conversacional do Finance Bot via Gemini.

Recebe qualquer mensagem em linguagem natural e retorna:
  - intent   : o que o usuário quer fazer
  - params   : dados extraídos para execução
  - reply    : resposta em linguagem natural (para chat e erros)
               null quando a resposta será gerada pelos formatters

Exemplo:
  "gastei 45 reais no almoço"
  → {"intent": "expense", "params": {"amount": 45.0, "category": "alimentação",
     "description": "almoço"}, "reply": null}

  "oi, tudo bem?"
  → {"intent": "chat", "params": {}, "reply": "Oi! Tudo bem por aqui. ..."}
"""

from __future__ import annotations

import json
import logging
from datetime import datetime
from typing import Any

import pytz

from google import genai
from google.genai import types

from execution.core.config import GEMINI_API_KEY, GEMINI_MODEL, TIMEZONE

logger = logging.getLogger(__name__)

_client = genai.Client(api_key=GEMINI_API_KEY)

# ── Prompt de sistema ─────────────────────────────────────────────────────────

_SYSTEM_PROMPT = """
Você é um assistente financeiro pessoal simpático e direto, integrado ao Telegram.
Você conversa naturalmente em português brasileiro e ajuda o usuário a controlar
as finanças dele: gastos, receitas, orçamentos e metas.

Responda SEMPRE com JSON válido neste formato:
{
  "intent": "<intent>",
  "params": { ... },
  "reply": "<texto natural ou null>"
}

────────────────────────────────────────────
INTENTS DISPONÍVEIS
────────────────────────────────────────────

OPERAÇÕES (reply deve ser null — o sistema formata a resposta):
- "expense"    → Registrar gasto
                 params: amount (float), category (str), description (str)
- "income"     → Registrar receita
                 params: amount (float), category (str), description (str)
- "balance"    → Ver saldo do mês
                 params: month (int|null), year (int|null)
- "summary"    → Resumo de gastos por categoria
                 params: month (int|null), year (int|null)
- "history"    → Ver últimas transações
                 params: category (str|null), month (int|null), year (int|null)
- "budget_set" → Definir limite mensal de uma categoria
                 params: category (str), limit (float)
- "budgets"    → Listar orçamentos com uso atual
                 params: {}
- "goal_set"   → Criar meta financeira
                 params: name (str), amount (float), target_month (int|null), target_year (int|null)
- "goals"      → Ver progresso das metas
                 params: {}

CONVERSAÇÃO (reply deve ter uma resposta em linguagem natural):
- "chat"       → Saudações, perguntas gerais, agradecimentos, dúvidas sobre o bot
                 params: {}
                 reply: resposta natural, amigável, concisa
- "unknown"    → Mensagem que não se encaixa em nenhuma intenção
                 params: {}
                 reply: peça esclarecimento de forma amigável, sugira o que pode fazer

────────────────────────────────────────────
REGRAS DE EXTRAÇÃO
────────────────────────────────────────────
- Valores monetários: só o número (ex: "R$ 45,90" → 45.90, "cinquenta reais" → 50.0)
- Categorias: inferir pelo contexto, normalizar em português sem acento e singular
  Exemplos: "almoço" → "alimentação", "uber/99/taxi" → "transporte",
            "netflix/spotify" → "assinaturas", "farmácia/remédio" → "saude",
            "salário/pagamento" → "salario", "freela/projeto" → "freela"
- Mês/ano: extrair se mencionado, caso contrário null (usa mês atual)
- description: o que sobrar após extrair valor e categoria; pode ser ""
- Para "expense"/"income" ambíguos sem valor: use intent "unknown" e peça o valor
- Para "chat": seja natural, breve e útil — mencione exemplos do que pode fazer
────────────────────────────────────────────
""".strip()


# ── Interface pública ─────────────────────────────────────────────────────────

def parse_intent(user_text: str) -> dict[str, Any]:
    """
    Processa mensagem do usuário e retorna intenção estruturada com reply.

    Returns:
        {
            "intent": str,
            "params": dict,
            "reply": str | None
        }
    """
    now = datetime.now(pytz.timezone(TIMEZONE))
    context = f"Data/hora atual: {now.strftime('%d/%m/%Y %H:%M')} (fuso: America/Sao_Paulo)"

    raw = ""
    try:
        response = _client.models.generate_content(
            model=GEMINI_MODEL,
            contents=f"{_SYSTEM_PROMPT}\n\n{context}\n\nMensagem do usuário: {user_text}",
            config=types.GenerateContentConfig(
                temperature=0.2,
                response_mime_type="application/json",
            ),
        )
        raw = response.text.strip()
        result = json.loads(raw)

        if "intent" not in result or "params" not in result:
            raise ValueError("Campos obrigatorios ausentes")

        result.setdefault("reply", None)
        logger.debug("parse_intent '%s' → intent=%s", user_text, result["intent"])
        return result

    except json.JSONDecodeError as e:
        logger.error("JSON invalido do Gemini: %s | raw: %s", e, raw)
        return {
            "intent": "unknown",
            "params": {},
            "reply": "Não entendi bem. Pode reformular? Por exemplo: _\"gastei 50 reais no almoço\"_ ou _\"qual meu saldo?\"_",
        }
    except Exception as e:
        logger.error("Erro ao chamar Gemini: %s", e)
        return {
            "intent": "unknown",
            "params": {},
            "reply": "Tive um problema técnico. Tenta de novo em instantes.",
        }
