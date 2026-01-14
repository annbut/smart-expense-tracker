from sqlalchemy.orm import Session
from datetime import datetime
from sqlalchemy import func
from app.models.models import Transaction
from app.schemas import TransactionCreate, TransactionUpdate
from sqlalchemy import func, cast
from sqlalchemy.types import String


def create_transaction(db: Session, data: TransactionCreate) -> Transaction:
    tx = Transaction(
        description=data.description,
        amount=data.amount,
        category=data.category,
    )
    db.add(tx)
    db.commit()
    db.refresh(tx)
    return tx


def list_transactions(db: Session, limit: int = 100, offset: int = 0) -> list[Transaction]:
    return (
        db.query(Transaction)
        .order_by(Transaction.timestamp.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )


def get_transaction(db: Session, tx_id: int) -> Transaction | None:
    return db.query(Transaction).filter(Transaction.id == tx_id).first()


def delete_transaction(db: Session, tx_id: int) -> bool:
    tx = get_transaction(db, tx_id)
    if not tx:
        return False
    db.delete(tx)
    db.commit()
    return True


def update_transaction(db: Session, tx_id: int, data: TransactionUpdate) -> Transaction | None:
    tx = db.query(Transaction).filter(Transaction.id == tx_id).first()
    if not tx:
        return None

    # Обновляем только те поля, которые реально пришли
    if data.description is not None:
        tx.description = data.description
    if data.amount is not None:
        tx.amount = data.amount
    if data.category is not None:
        tx.category = data.category

    db.commit()
    db.refresh(tx)
    return tx


def summary_by_category(
    db: Session,
    date_from: datetime | None = None,
    date_to: datetime | None = None,
    category: str | None = None,
):
    q = db.query(
        Transaction.category.label("category"),
        func.coalesce(func.sum(Transaction.amount), 0.0).label("total_amount"),
    )

    if date_from is not None:
        q = q.filter(Transaction.timestamp >= date_from)
    if date_to is not None:
        q = q.filter(Transaction.timestamp <= date_to)
    if category is not None:
        q = q.filter(Transaction.category == category)

    q = q.group_by(Transaction.category).order_by(func.sum(Transaction.amount).desc())

    rows = q.all()

    total = sum(float(r.total_amount) for r in rows)
    by_category = [{"category": r.category, "total_amount": float(r.total_amount)} for r in rows]
    return total, by_category

def timeseries(
    db: Session,
    date_from: datetime | None = None,
    date_to: datetime | None = None,
    granularity: str = "day",
    category: str | None = None,
):
    """
    Возвращает суммы по периодам.
    granularity: "day" или "month"
    """
    if granularity not in ("day", "month"):
        raise ValueError("granularity must be 'day' or 'month'")

    if granularity == "day":
        # YYYY-MM-DD
        period_expr = func.to_char(Transaction.timestamp, "YYYY-MM-DD")
    else:
        # YYYY-MM
        period_expr = func.to_char(Transaction.timestamp, "YYYY-MM")

    q = db.query(
        period_expr.label("period"),
        func.coalesce(func.sum(Transaction.amount), 0.0).label("total_amount"),
    )

    if date_from is not None:
        q = q.filter(Transaction.timestamp >= date_from)
    if date_to is not None:
        q = q.filter(Transaction.timestamp <= date_to)
    if category is not None:
        q = q.filter(Transaction.category == category)

    q = q.group_by("period").order_by("period")

    rows = q.all()
    points = [{"period": r.period, "total_amount": float(r.total_amount)} for r in rows]
    return points

def export_rows(
    db: Session,
    date_from: datetime | None = None,
    date_to: datetime | None = None,
    category: str | None = None,
):
    q = db.query(Transaction).order_by(Transaction.timestamp.desc())

    if date_from is not None:
        q = q.filter(Transaction.timestamp >= date_from)
    if date_to is not None:
        q = q.filter(Transaction.timestamp <= date_to)
    if category is not None:
        q = q.filter(Transaction.category == category)

    return q.all()
