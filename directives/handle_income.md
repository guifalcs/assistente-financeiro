# Diretiva: Registrar Receita

## Objetivo
Registrar uma transação de entrada (receita) no banco de dados e confirmar ao usuário.

## Entradas
- Comando: `/receita [valor] [categoria] [descrição]`
- Exemplos:
  - `/receita 5000 salário pagamento mensal`
  - `/receita 800 freela projeto site cliente X`
  - `/receita 150 outros venda de item usado`

## Script de Execução
`execution/core/services.py` → método `add_transaction(type='income', ...)`

## Fluxo
1. Parser extrai `valor`, `categoria`, `descrição`
2. Validar: valor > 0
3. Inserir `Transaction` no banco
4. Recalcular saldo do mês
5. Retornar confirmação

## Saída esperada (mensagem Telegram)
```
✅ Receita registrada!
💵 R$ 5.000,00 em Salário
📝 Pagamento mensal
📅 23/02/2026

💰 Saldo do mês: R$ 7.340,00
```

## Edge Cases
- Valor zero → rejeitar
- Categoria ausente → default: "outros"
