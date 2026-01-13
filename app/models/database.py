from databases import Database

DATABASE_URL = "postgresql+asyncpg://user:password@db/expenses"
database = Database(DATABASE_URL)
