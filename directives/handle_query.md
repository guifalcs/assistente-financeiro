# Diretiva: Consultas e Relatórios

## Objetivo
Responder consultas do usuário sobre seu estado financeiro atual ou histórico.

## Comandos Suportados

### `/saldo`
- Calcula: total de receitas − total de gastos do mês corrente
- Exibe saldo, total de gastos e total de receitas

### `/resumo [mês]`
- `mês` opcional: formato `MM/YYYY` ou "anterior" ou "janeiro"
- Default: mês corrente
- Lista gastos por categoria, ordenados por valor (maior→menor)
- Mostra % do orçamento utilizado por categoria

### `/historico [categoria] [período]`
- Lista últimas N transações, filtradas opcionalmente por categoria e período

### `/relatorio`
- Gera imagem com gráfico de pizza (gastos por categoria) via matplotlib
- Salva em `.tmp/relatorio_MMYYYY.png` e envia como foto no Telegram

## Script de Execução
`execution/core/services.py` → métodos:
- `get_balance(month, year)`
- `get_summary(month, year)`
- `get_transactions(category, start_date, end_date, limit)`
- `generate_chart(month, year)` → retorna path da imagem

## Saída esperada `/resumo`
```
📊 Resumo — Fevereiro 2026

💸 Total gasto: R$ 3.450,00
💵 Total recebido: R$ 6.000,00
💰 Saldo: R$ 2.550,00

Por categoria:
🍔 Alimentação    R$ 890,00  ████████░░ 89%
🏠 Moradia        R$ 1.500,00 ██████████ 100% ⚠️
🚗 Transporte     R$ 420,00  ████░░░░░░ 42%
📱 Assinaturas    R$ 250,00  █████░░░░░ 50%
```

## Edge Cases
- Mês sem dados → "Nenhuma transação encontrada para este período."
- Período inválido → solicitar formato correto
