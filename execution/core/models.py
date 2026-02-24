"""
models.py — Modelos SQLAlchemy do Finance Bot.

Tabelas:
  - Transaction  : cada gasto ou receita registrado
  - Budget       : limite mensal por categoria
  - Goal         : meta financeira de longo prazo
"""

from __future__ import annotations

from datetime import datetime, date
from decimal import Decimal
from enum import Enum as PyEnum
from typing import Optional

from sqlalchemy import (
    Enum,
    String,
    Numeric,
    Integer,
    Date,
    DateTime,
    ForeignKey,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


# ── Enum de tipo de transação ─────────────────────────────────────────────────

class TransactionType(str, PyEnum):
    EXPENSE = "expense"
    INCOME = "income"


# ── Transaction ───────────────────────────────────────────────────────────────

class Transaction(Base):
    """Uma transação financeira (gasto ou receita)."""

    __tablename__ = "transactions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    type: Mapped[TransactionType] = mapped_column(
        Enum(TransactionType), nullable=False, index=True
    )
    amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    category: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    description: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    transaction_date: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False
    )

    def __repr__(self) -> str:
        return (
            f"<Transaction id={self.id} type={self.type.value} "
            f"amount={self.amount} category={self.category}>"
        )


# ── Budget ────────────────────────────────────────────────────────────────────

class Budget(Base):
    """Limite mensal de gastos por categoria."""

    __tablename__ = "budgets"
    __table_args__ = (
        UniqueConstraint("category", name="uq_budget_category"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    category: Mapped[str] = mapped_column(String(64), nullable=False)
    monthly_limit: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now(), nullable=False
    )

    def __repr__(self) -> str:
        return f"<Budget category={self.category} limit={self.monthly_limit}>"


# ── Goal ──────────────────────────────────────────────────────────────────────

class Goal(Base):
    """Meta financeira de longo prazo."""

    __tablename__ = "goals"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(128), nullable=False)
    target_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    current_amount: Mapped[Decimal] = mapped_column(
        Numeric(12, 2), nullable=False, default=Decimal("0")
    )
    target_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False
    )

    def __repr__(self) -> str:
        return f"<Goal name={self.name} target={self.target_amount}>"
