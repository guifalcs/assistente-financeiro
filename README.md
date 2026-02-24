# Finance Bot — Assistente Pessoal de Finanças

Bot do Telegram para gestão de finanças pessoais, construído em Python com arquitetura de 3 camadas (Diretiva → Orquestração → Execução).

## Funcionalidades

| Comando | Descrição |
|---------|-----------|
| `/start` | Inicializar o bot |
| `/gasto [valor] [categoria] [descrição]` | Registrar um gasto |
| `/receita [valor] [categoria] [descrição]` | Registrar uma receita |
| `/saldo` | Ver saldo atual do mês |
| `/resumo [mês]` | Resumo mensal de gastos por categoria |
| `/orcamento [categoria] [limite]` | Definir orçamento por categoria |
| `/metas` | Ver e gerenciar metas financeiras |
| `/relatorio` | Gerar relatório em PDF/imagem |
| `/ajuda` | Lista de comandos disponíveis |

## Arquitetura

```
.
├── AGENTS.md              # Instruções do agente (3 camadas)
├── .env                   # Variáveis de ambiente (não commitado)
├── .env.example           # Template de variáveis
├── requirements.txt       # Dependências Python
├── .tmp/                  # Arquivos temporários (regeneráveis)
├── directives/            # Camada 1: SOPs em Markdown
│   ├── bot_overview.md    # Visão geral do bot e fluxo principal
│   ├── handle_expense.md  # SOP para registro de gastos
│   ├── handle_income.md   # SOP para registro de receitas
│   ├── handle_query.md    # SOP para consultas e relatórios
│   └── handle_budget.md   # SOP para orçamentos e metas
└── execution/             # Camada 3: Scripts determinísticos
    ├── bot/
    │   ├── main.py        # Entrypoint — inicializa o bot
    │   ├── handlers.py    # Handlers de comandos e mensagens
    │   └── middleware.py  # Autenticação e logging
    ├── core/
    │   ├── config.py      # Configurações centralizadas
    │   ├── database.py    # Setup e sessão do banco de dados
    │   ├── models.py      # Modelos SQLAlchemy (Transaction, Budget, Goal)
    │   └── services.py    # Lógica de negócio (adicionar, consultar, resumir)
    ├── utils/
    │   ├── formatters.py  # Formatação de moeda, datas, mensagens
    │   └── validators.py  # Validação de inputs do usuário
    └── data/              # Banco SQLite (não commitado)
```

## Setup

### Opção rápida (Windows — PowerShell)

Na raiz do projeto:

```powershell
.\setup.ps1
```

Depois ative o ambiente e configure o `.env`:

```powershell
.\.venv\Scripts\Activate.ps1
# Copie .env.example para .env e defina TELEGRAM_BOT_TOKEN
python execution/bot/main.py
```

### Setup manual

```bash
# 1. Clonar / entrar no diretório
cd "high coded automation"

# 2. Criar ambiente virtual
python -m venv .venv
# Linux/macOS:
source .venv/bin/activate
# Windows (PowerShell):
.\.venv\Scripts\Activate.ps1
# Windows (CMD):
.\.venv\Scripts\activate.bat

# 3. Instalar dependências
# Se pip install -r requirements.txt falhar (ex.: Python 3.14 sem compilador), use:
pip install -r requirements-core.txt
# Caso contrário:
pip install -r requirements.txt

# 4. Configurar variáveis de ambiente
cp .env.example .env   # Linux/macOS. No Windows: copy .env.example .env
# Editar .env com seu token do Telegram (TELEGRAM_BOT_TOKEN)

# 5. Inicializar banco de dados (opcional — o bot cria ao iniciar)
python -c "from execution.core.database import init_db; init_db()"

# 6. Rodar o bot
python execution/bot/main.py
```

**Nota:** No Windows, se `pip` não for reconhecido, use `python -m pip` em vez de `pip`. O `matplotlib` (gráficos) é opcional; se a instalação falhar por falta de compilador C, use `requirements-core.txt`. **Python 3.14:** use `pip install -r requirements-py314.txt` (exclui pydantic/anthropic, que ainda não têm wheel para 3.14).

## Segurança

- Apenas usuários na lista `TELEGRAM_ALLOWED_USERS` podem interagir com o bot
- Credenciais nunca são commitadas (`.gitignore` cobre `.env`, `*.db`, etc.)
- Dados ficam localmente em SQLite (sem exposição externa)

## Princípios de Design

- **Determinístico**: toda lógica de negócio está em scripts Python testáveis
- **Auto-aperfeiçoável**: erros atualizam as diretivas (`directives/`)
- **Simples primeiro**: SQLite → migrar para PostgreSQL só se necessário
