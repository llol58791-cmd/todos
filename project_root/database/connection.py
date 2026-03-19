from sqlmodel import create_engine

# SQLite database (can be changed to PostgreSQL, etc.)
engine = create_engine("sqlite:///database.db", echo=True)