-- ============================================================
-- Finance Bot — Criação das tabelas no Supabase
-- Executar no: Supabase Dashboard → SQL Editor → New query
-- ============================================================

-- Habilitar extensão de UUID (já vem por padrão no Supabase)
-- create extension if not exists "uuid-ossp";

-- ── Transactions ──────────────────────────────────────────────────────────────
create table if not exists transactions (
    id              bigserial primary key,
    type            text not null check (type in ('expense', 'income')),
    amount          numeric(12, 2) not null check (amount > 0),
    category        text not null,
    description     text,
    transaction_date date not null,
    created_at      timestamptz not null default now()
);

create index if not exists idx_transactions_type     on transactions (type);
create index if not exists idx_transactions_category on transactions (category);
create index if not exists idx_transactions_date     on transactions (transaction_date);

-- ── Budgets ───────────────────────────────────────────────────────────────────
create table if not exists budgets (
    id            bigserial primary key,
    category      text not null unique,
    monthly_limit numeric(12, 2) not null check (monthly_limit > 0),
    created_at    timestamptz not null default now(),
    updated_at    timestamptz not null default now()
);

-- Trigger para atualizar updated_at automaticamente
create or replace function update_updated_at()
returns trigger as $$
begin
    new.updated_at = now();
    return new;
end;
$$ language plpgsql;

drop trigger if exists trg_budgets_updated_at on budgets;
create trigger trg_budgets_updated_at
before update on budgets
for each row execute function update_updated_at();

-- ── Goals ─────────────────────────────────────────────────────────────────────
create table if not exists goals (
    id             bigserial primary key,
    name           text not null,
    target_amount  numeric(12, 2) not null check (target_amount > 0),
    current_amount numeric(12, 2) not null default 0 check (current_amount >= 0),
    target_date    date,
    created_at     timestamptz not null default now()
);

-- ── RLS: desabilitar para uso com service_role key ────────────────────────────
-- (service_role bypassa RLS automaticamente, mas deixar explícito é boa prática)
alter table transactions disable row level security;
alter table budgets      disable row level security;
alter table goals        disable row level security;
