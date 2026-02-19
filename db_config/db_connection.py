from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

DATABASE_URL = "postgresql://postgres:5455@localhost:5455/VP_DEMO_latest"

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()






if __name__ == "__main__":
    Base.metadata.create_all(bind=engine)
