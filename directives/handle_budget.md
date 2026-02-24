# Diretiva: Orçamentos e Metas

## Objetivo
Gerenciar limites mensais por categoria (orçamentos) e objetivos financeiros de longo prazo (metas).

## Comandos

### `/orcamento [categoria] [limite]`
- Define ou atualiza o limite mensal de gastos para uma categoria
- Exemplo: `/orcamento alimentação 600`
- Se já existe orçamento para a categoria, atualiza e informa o valor anterior

### `/orcamentos`
- Lista todos os orçamentos definidos com uso atual do mês

### `/meta [nome] [valor_alvo] [data_alvo]`
- Cria uma meta de poupança
- Exemplo: `/meta "Viagem Europa" 15000 12/2026`

### `/metas`
- Lista metas com progresso atual e projeção de atingimento

## Script de Execução
`execution/core/services.py` → métodos:
- `set_budget(category, monthly_limit)`
- `get_budgets(month, year)`
- `set_goal(name, target_amount, target_date)`
- `get_goals()`

## Saída esperada `/orcamentos`
```
📋 Orçamentos — Fevereiro 2026

🍔 Alimentação   R$ 890,00 / R$ 1.000,00  ████████░░ 89%
🏠 Moradia       R$ 1.500,00 / R$ 1.500,00 ██████████ 100% ⚠️
🚗 Transporte    R$ 420,00 / R$ 500,00    ████████░░ 84%
```

## Saída esperada `/metas`
```
🎯 Suas Metas

✈️ Viagem Europa
   R$ 3.200,00 / R$ 15.000,00 (21%)
   📅 Prazo: Dezembro 2026 (10 meses)
   📈 Necessário: R$ 1.180,00/mês
```

## Alertas Automáticos
- 80% do orçamento atingido → alerta amarelo
- 100% do orçamento atingido → alerta vermelho
- Verificar a cada novo gasto registrado

## Edge Cases
- Limite zero ou negativo → rejeitar
- Categoria sem orçamento → não gerar alerta de % (apenas registrar gasto)
- Data de meta no passado → rejeitar com mensagem clara
