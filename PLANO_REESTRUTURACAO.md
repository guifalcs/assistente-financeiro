# Plano de Reestruturação — Finance Bot

## Motivação

O modelo atual (tabela `transactions` com type expense/income) é genérico demais.
O novo modelo reflete como as finanças **realmente funcionam**: receitas por fonte,
despesas com contexto rico (quem gastou, como pagou, qual a prioridade) e
um snapshot mensal de investimentos.

---

## 1. Novo Modelo de Dados

### 1.1 `income_sources` — Fontes de receita do mês
Cada linha é uma fonte de renda de um mês específico.

| Coluna       | Tipo           | Obrigatório | Exemplo                  |
|-------------|----------------|-------------|--------------------------|
| id           | bigserial PK  | —           | 1                        |
| month        | int (1–12)    | sim         | 2                        |
| year         | int           | sim         | 2026                     |
| name         | text          | sim         | "Salário Nubank"         |
| amount       | numeric(12,2) | sim         | 5000.00                  |
| created_at   | timestamptz   | auto        | —                        |

**Unicidade:** `(month, year, name)` — evita duplicar a mesma fonte no mesmo mês.

---

### 1.2 `expenses` — Despesas do mês
Cada linha é um gasto com contexto completo.

| Coluna          | Tipo           | Obrigatório | Valores possíveis / Exemplo        |
|----------------|----------------|-------------|-------------------------------------|
| id              | bigserial PK  | —           | 1                                   |
| month           | int (1–12)    | sim         | 2                                   |
| year            | int           | sim         | 2026                                |
| expense_date    | date          | sim         | 2026-02-15                          |
| amount          | numeric(12,2) | sim         | 89.90                               |
| description     | text          | não         | "Almoço restaurante japonês"        |
| payment_method  | text          | sim         | crédito / débito / pix / dinheiro / boleto / vale |
| priority        | text          | sim         | fixa / essencial / superfluo / imprevisto |
| person          | text          | sim         | guilherme / karoline / kg / imprevisto |
| created_at      | timestamptz   | auto        | —                                   |

**Sobre os campos:**
- **priority `fixa`**: contas que não mudam (aluguel, assinatura, parcela)
- **priority `essencial`**: necessário mas variável (mercado, saúde, transporte)
- **priority `superfluo`**: opcional, lazer, impulso
- **priority `imprevisto`**: gasto não planejado que surgiu
- **person `kg`**: gasto compartilhado Guilherme + Karoline
- **person `imprevisto`**: quando não se sabe ou não se aplica a uma pessoa

---

### 1.3 `investments` — Snapshot de investimentos (dia 1 do mês)
Fotografia de cada posição de investimento no início do mês.

| Coluna       | Tipo           | Obrigatório | Exemplo              |
|-------------|----------------|-------------|----------------------|
| id           | bigserial PK  | —           | 1                    |
| month        | int (1–12)    | sim         | 2                    |
| year         | int           | sim         | 2026                 |
| name         | text          | sim         | "Tesouro Selic"      |
| amount       | numeric(12,2) | sim         | 12000.00             |
| created_at   | timestamptz   | auto        | —                    |

**Unicidade:** `(month, year, name)` — uma posição por investimento por mês.

---

### Tabelas removidas
| Tabela         | Motivo                                              |
|---------------|-----------------------------------------------------|
| `transactions` | Substituída por `income_sources` + `expenses`       |
| `budgets`      | Removida por ora — pode voltar como feature futura  |
| `goals`        | Removida por ora — pode voltar como feature futura  |

---

## 2. Relatório Mensal (o que o bot entrega)

Dado um mês/ano, o bot deve responder:

```
📅 Fevereiro 2026

💵 RECEITAS                    R$ 8.500,00
   Salário Nubank     R$ 5.000,00
   Freela cliente X   R$ 2.500,00
   Rendimentos        R$ 1.000,00

💸 DESPESAS                    R$ 4.320,00
   Por prioridade:
   🔴 Fixa            R$ 2.100,00  (48%)
   🟡 Essencial       R$ 1.600,00  (37%)
   🟢 Supérfluo         R$ 420,00  (10%)
   ⚡ Imprevisto        R$ 200,00   (5%)

   Por pessoa:
   👤 Guilherme       R$ 1.800,00
   👤 Karoline        R$ 1.200,00
   👫 KG              R$ 1.100,00
   ⚡ Imprevisto        R$ 220,00

📈 INVESTIMENTOS (01/02)       R$ 45.000,00
   Tesouro Selic      R$ 30.000,00
   CDB Banco X        R$ 15.000,00

💰 BALANÇO
   Receita total      R$ 8.500,00
   Gasto total       -R$ 4.320,00
   Saldo do mês      R$ 4.180,00
```

---

## 3. Arquivos a Modificar

### 3.1 Banco de dados — `execution/core/migrations/`
- **Criar:** `002_restructure_tables.sql`
  - Drop das tabelas antigas (`transactions`, `budgets`, `goals`)
  - Create das novas (`income_sources`, `expenses`, `investments`)

### 3.2 `execution/core/models.py`
- Remover: `Transaction`, `TransactionType`, `Budget`, `Goal`
- Criar: `IncomeSource`, `Expense`, `Investment` (como referência de schema — não usados diretamente em runtime REST)

### 3.3 `execution/core/services.py`
- Remover todas as funções atuais
- Criar funções novas:

| Função                              | Descrição                                     |
|------------------------------------|-----------------------------------------------|
| `add_income(month, year, name, amount)` | Adiciona fonte de receita                |
| `add_expense(month, year, date, amount, description, payment_method, priority, person)` | Adiciona despesa |
| `set_investment(month, year, name, amount)` | Registra/atualiza posição de investimento |
| `get_monthly_report(month, year)`  | Retorna relatório completo do mês             |
| `get_income_list(month, year)`     | Lista todas as receitas do mês                |
| `get_expense_list(month, year, filters)` | Lista despesas com filtros opcionais    |
| `get_investment_list(month, year)` | Lista investimentos do mês                    |
| `delete_record(table, id)`         | Remove um registro por id                     |

### 3.4 `execution/core/ai.py`
- Atualizar o system prompt com os novos intents:

| Intent             | Descrição                                          |
|-------------------|-----------------------------------------------------|
| `add_income`       | Adicionar fonte de receita                         |
| `add_expense`      | Adicionar despesa (com payment_method, priority, person) |
| `set_investment`   | Registrar saldo de investimento                    |
| `monthly_report`   | Ver relatório completo do mês                      |
| `income_list`      | Ver receitas do mês                                |
| `expense_list`     | Ver despesas (com filtros opcionais por person/priority) |
| `investment_list`  | Ver investimentos do mês                           |
| `delete`           | Deletar um registro                                |
| `chat`             | Conversa geral                                     |
| `unknown`          | Não reconhecido                                    |

- Gemini deve inferir `payment_method` e `priority` quando não explícitos:
  - "paguei no cartão" → crédito
  - "passei no débito" → débito
  - "mandei pix" → pix
  - "aluguel" → fixa
  - "mercado" → essencial
  - "cinema" → superfluo
  - "quebrou o carro" → imprevisto

### 3.5 `execution/bot/handlers.py`
- Reescrever o switch de intents para os novos
- Manter o padrão: um handler único `handle_message`

### 3.6 `execution/utils/formatters.py`
- Remover: `fmt_expense_added`, `fmt_income_added`, `fmt_balance`, `fmt_summary`, `fmt_budgets`, `fmt_goals`
- Criar:
  - `fmt_income_added(row)` — confirmação de receita adicionada
  - `fmt_expense_added(row)` — confirmação de despesa adicionada
  - `fmt_investment_set(row)` — confirmação de investimento registrado
  - `fmt_monthly_report(data)` — relatório mensal completo
  - `fmt_income_list(rows)` — lista de receitas
  - `fmt_expense_list(rows)` — lista de despesas
  - `fmt_investment_list(rows)` — lista de investimentos

### 3.7 `execution/utils/validators.py`
- Adicionar validações para os novos campos:
  - `parse_payment_method(raw)` → normaliza para os valores aceitos
  - `parse_priority(raw)` → normaliza para os valores aceitos
  - `parse_person(raw)` → normaliza para guilherme/karoline/kg/imprevisto

---

## 4. Sequência de Execução

```
1. Criar migration SQL (002_restructure_tables.sql)
2. Executar no Supabase SQL Editor
3. Reescrever models.py
4. Reescrever services.py
5. Atualizar ai.py (novo prompt + novos intents)
6. Reescrever handlers.py (novo switch de intents)
7. Reescrever formatters.py
8. Atualizar validators.py
9. Testar o bot conversacionalmente
10. Atualizar as diretivas em directives/
```

---

## 5. Exemplos de Conversa Esperados

```
Você: "recebi 5000 de salário hoje"
Bot:  "✅ Receita registrada! Salário — R$ 5.000,00 em fevereiro/2026"

Você: "gastei 89 reais no mercado hoje no débito, foi a Karoline"
Bot:  "✅ Despesa registrada!
       R$ 89,00 · Mercado · Débito
       👤 Karoline · Prioridade: essencial
       📅 23/02/2026"

Você: "tenho 30 mil no tesouro selic"
Bot:  "✅ Investimento registrado!
       Tesouro Selic — R$ 30.000,00 (ref. fev/2026)"

Você: "me mostra o resumo de fevereiro"
Bot:  [relatório completo do mês]

Você: "quanto a Karoline gastou esse mês?"
Bot:  [lista de despesas filtradas por person=karoline]
```

---

## 6. O que não muda

- Arquitetura 3 camadas (AGENTS.md)
- Bot 100% conversacional (sem comandos)
- Supabase via REST (httpx)
- Gemini para NLP
- Estrutura de diretórios (`execution/`, `directives/`)
- `middleware.py` (autenticação)
- `database.py` (cliente REST)
- `config.py`
