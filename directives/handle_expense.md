# Diretiva: Registrar Gasto

## Objetivo
Registrar uma transação de saída (gasto) no banco de dados e confirmar ao usuário.

## Entradas
- Comando: `/gasto [valor] [categoria] [descrição]`
- Exemplos:
  - `/gasto 45.90 alimentação almoço no restaurante`
  - `/gasto 150 transporte uber para reunião`
  - `/gasto 29.99 assinaturas netflix`

## Script de Execução
`execution/core/services.py` → método `add_transaction(type='expense', ...)`

## Fluxo
1. Parser extrai `valor`, `categoria`, `descrição` do texto
2. Validar: valor > 0, categoria não vazia
3. Normalizar categoria (lowercase, sem acento) para consistência
4. Inserir `Transaction` no banco via `database.py`
5. Verificar se ultrapassou orçamento da categoria → emitir alerta se sim
6. Retornar mensagem de confirmação formatada

## Saída esperada (mensagem Telegram)
```
✅ Gasto registrado!
💸 R$ 45,90 em Alimentação
📝 Almoço no restaurante
📅 23/02/2026 14:32

💰 Saldo do mês: R$ 2.340,00
📊 Alimentação: R$ 345,90 / R$ 600,00 (57%)
```

## Validações
- `valor` deve ser numérico e positivo
- `categoria` obrigatória; se ausente, perguntar ao usuário
- `descrição` opcional; default: sem descrição

## Edge Cases
- `/gasto abc` → "Valor inválido. Use: /gasto 45.90 alimentação descrição"
- Categoria nova → criar automaticamente e informar o usuário
- Orçamento não definido para categoria → registrar normalmente, sem alerta
