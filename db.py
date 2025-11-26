import os
from sqlalchemy import (create_engine, Column, String, JSON, DateTime)
from sqlalchemy.orm import declarative_base, sessionmaker
from sqlalchemy.dialects.postgresql import UUID
import uuid
from datetime import datetime

DATABASE_URL = os.environ.get('DATABASE_URL') or 'postgresql+psycopg://dedupe:dedupe@localhost:5432/dedupe_db'

engine = create_engine(DATABASE_URL, echo=False)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
Base = declarative_base()

class Record(Base):
    __tablename__ = 'records'
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    fingerprint = Column(String(128), nullable=False, unique=True, index=True)
    source = Column(String(64), nullable=True)
    payload = Column(JSON, nullable=False)
    status = Column(String(32), nullable=False, default='unique')
    created_at = Column(DateTime, default=datetime.utcnow)

def init_db():
    Base.metadata.create_all(bind=engine)

if __name__ == '__main__':
    init_db()
    print('DB initialized')
