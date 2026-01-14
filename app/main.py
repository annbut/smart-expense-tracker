from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.db import get_db
from app.schemas import TransactionCreate, TransactionRead, TransactionUpdate, SummaryResponse
from datetime import datetime
from app.schemas import TimeSeriesResponse  # добавь к импортам
import csv
from io import StringIO
from fastapi.responses import Response
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pathlib import Path
from fastapi import APIRouter
from app import crud
from app.schemas import TransactionCreate
from fastapi import FastAPI

router = APIRouter()

app = FastAPI(title="Smart Expense Tracker")
BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.post("/dev/seed")
def seed_demo_data(db: Session = Depends(get_db)):
    demo_data = [
        {"description": "Coffee", "amount": 3.50, "category": "food"},
        {"description": "Lunch", "amount": 12.00, "category": "food"},
        {"description": "Bus ticket", "amount": 2.50, "category": "transport"},
        {"description": "Dinner", "amount": 15.00, "category": "food"},
    ]

    for item in demo_data:
        transaction = TransactionCreate(**item)
        crud.create_transaction(db, transaction)

    return {"message": "Demo data seeded successfully"}

@app.get("/")
def ui():
    return FileResponse(STATIC_DIR / "index.html")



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
@app.get("/transactions/export.csv")
def export_csv(
    date_from: datetime | None = None,
    date_to: datetime | None = None,
    category: str | None = None,
    db: Session = Depends(get_db),
):
    rows = crud.export_rows(db, date_from=date_from, date_to=date_to, category=category)

    buf = StringIO()
    writer = csv.writer(buf)
    writer.writerow(["id", "timestamp", "description", "amount", "category"])

    for r in rows:
        writer.writerow([r.id, r.timestamp.isoformat(), r.description, r.amount, r.category])

    return Response(
        content=buf.getvalue(),
        media_type="text/csv",
        headers={"Content-Disposition": 'attachment; filename="transactions.csv"'},
    )

@app.get("/transactions/timeseries", response_model=TimeSeriesResponse)
def transactions_timeseries(
    date_from: datetime | None = None,
    date_to: datetime | None = None,
    granularity: str = "day",
    category: str | None = None,
    db: Session = Depends(get_db),
):
    points = crud.timeseries(
        db,
        date_from=date_from,
        date_to=date_to,
        granularity=granularity,
        category=category,
    )
    return {
        "date_from": date_from,
        "date_to": date_to,
        "granularity": granularity,
        "points": points,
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