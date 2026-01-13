from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# URL как в alembic.ini (тот же драйвер psycopg)
DATABASE_URL = "postgresql+psycopg://user:password@db:5432/expenses"

engine = create_engine(DATABASE_URL, echo=False)
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)


def get_db():
    """
    Dependency для FastAPI.
    Открывает сессию БД на запрос и гарантированно закрывает её после.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
