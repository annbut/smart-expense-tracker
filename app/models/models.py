from sqlalchemy import Column, Integer, String, Float, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.sql import func

# Создаём базовый класс для моделей
Base = declarative_base()

class Transaction(Base):
    __tablename__ = 'transactions'

    id = Column(Integer, primary_key=True, index=True)  # Уникальный идентификатор транзакции
    description = Column(String, index=True)  # Описание транзакции (например, "покупка еды")
    amount = Column(Float)  # Сумма транзакции
    category = Column(String)  # Категория (например, "еда", "транспорт")
    timestamp = Column(DateTime, default=func.now())  # Время транзакции (по умолчанию текущее время)
