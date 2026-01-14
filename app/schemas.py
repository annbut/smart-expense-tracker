from datetime import datetime
from pydantic import BaseModel, Field
from typing import Optional
from pydantic import ConfigDict
from typing import ClassVar

class TransactionCreate(BaseModel):
    description: str = Field(min_length=1, max_length=255)
    amount: float
    category: str = Field(min_length=1, max_length=100)


class TransactionRead(BaseModel):
    id: int
    description: str
    amount: float
    category: str
    timestamp: datetime

    # Аннотируем Config как ClassVar
    Config: ClassVar = ConfigDict(from_attributes=True)



class TransactionUpdate(BaseModel):
    # Все поля optional, потому что обновление может быть частичным
    description: Optional[str] = Field(default=None, min_length=1, max_length=255)
    amount: Optional[float] = None
    category: Optional[str] = Field(default=None, min_length=1, max_length=100)


class CategorySummary(BaseModel):
    category: str
    total_amount: float


class SummaryResponse(BaseModel):
    date_from: Optional[datetime]
    date_to: Optional[datetime]
    total_amount: float
    by_category: list[CategorySummary]

class TimeSeriesPoint(BaseModel):
    period: str  # например "2026-01-14"
    total_amount: float


class TimeSeriesResponse(BaseModel):
    date_from: Optional[datetime]
    date_to: Optional[datetime]
    granularity: str  # "day" или "month"
    points: list[TimeSeriesPoint]
