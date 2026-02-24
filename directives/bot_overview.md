# Diretiva: Visão Geral do Finance Bot

## Objetivo
Operar como assistente pessoal de finanças via Telegram. Registrar gastos, receitas, orçamentos e metas. Gerar resumos e alertas proativos.

## Entradas
- Mensagens do Telegram (comandos e texto livre)
- Usuário autenticado via `TELEGRAM_ALLOWED_USERS`

## Saídas
- Mensagens de confirmação formatadas no Telegram
- Alertas quando orçamento é ultrapassado
- Resumos mensais e relatórios visuais

## Stack Tecnológico
- **Bot**: python-telegram-bot 21.5 (async)
- **Banco**: Supabase (PostgreSQL) via SQLAlchemy 2.0
- **IA / NLP**: Google Gemini (`gemini-2.0-flash`) — parse de texto livre
- **Formatação**: Babel (BRL), pytz (timezone SP)

## Modo de operação
Bot 100% conversacional — sem comandos. O usuário escreve em linguagem natural
e o Gemini interpreta a intenção. Não há CommandHandlers registrados.

## Fluxo Principal

```
Usuário envia qualquer mensagem de texto
  └─→ middleware.py valida autenticação
        └─→ handlers.handle_message()
              └─→ ai.parse_intent() via Gemini
                    └─→ {intent, params, reply}
                          ├─→ intent financeiro → services.py → formatters.py → Telegram
                          └─→ intent "chat"/"unknown" → reply do Gemini → Telegram
```

## Scripts de Execução
- `execution/bot/main.py` — inicializa Application e registra handlers
- `execution/bot/handlers.py` — um handler por intenção
- `execution/core/services.py` — métodos de negócio chamados pelos handlers

## Alertas Automáticos (futuro)
- Ultrapassou 80% do orçamento de uma categoria → alerta imediato
- Fim de mês → resumo automático
- Conta a pagar se aproximando → lembrete

## Edge Cases
- Valor negativo → rejeitar com mensagem clara
- Categoria inexistente → sugerir categorias disponíveis ou criar nova
- Usuário não autenticado → ignorar silenciosamente (não revelar existência do bot)
