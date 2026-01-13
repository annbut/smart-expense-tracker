from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db import get_db
from app import crud
from app.schemas import TransactionCreate, TransactionRead, TransactionUpdate, SummaryResponse
from datetime import datetime

app = FastAPI(title="Smart Expense Tracker")


@app.get("/")
def root():
    return {"message": "Hello World"}


@app.post("/transactions", response_model=TransactionRead, status_code=status.HTTP_201_CREATED)
def create_tx(payload: TransactionCreate, db: Session = Depends(get_db)):
    return crud.create_transaction(db, payload)


@app.get("/transactions", response_model=list[TransactionRead])
def list_txs(limit: int = 100, offset: int = 0, db: Session = Depends(get_db)):
    return crud.list_transactions(db, limit=limit, offset=offset)

@app.get("/transactions/summary", response_model=SummaryResponse)
def transactions_summary(
    date_from: datetime | None = None,
    date_to: datetime | None = None,
    category: str | None = None,
    db: Session = Depends(get_db),
):
    total, by_category = crud.summary_by_category(db, date_from=date_from, date_to=date_to, category=category)
    return {
        "date_from": date_from,
        "date_to": date_to,
        "total_amount": total,
        "by_category": by_category,
    }

@app.get("/transactions/{tx_id}", response_model=TransactionRead)
def get_tx(tx_id: int, db: Session = Depends(get_db)):
    tx = crud.get_transaction(db, tx_id)
    if not tx:
        raise HTTPException(status_code=404, detail="Transaction not found")
    return tx


@app.delete("/transactions/{tx_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_tx(tx_id: int, db: Session = Depends(get_db)):
    ok = crud.delete_transaction(db, tx_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Transaction not found")
    return None

@app.patch("/transactions/{tx_id}", response_model=TransactionRead)
def update_tx(tx_id: int, payload: TransactionUpdate, db: Session = Depends(get_db)):
    tx = crud.update_transaction(db, tx_id, payload)
    if not tx:
        raise HTTPException(status_code=404, detail="Transaction not found")
    return tx



