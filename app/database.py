"""DB 연결과 요청마다 하나씩 쓰는 세션."""
import os
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

DB_PATH = Path(os.environ.get("MEMO_DB", Path(__file__).resolve().parent.parent / "database.db"))

# FastAPI의 일반 함수는 스레드 풀에서 실행되므로 SQLite의 '같은 스레드' 검사를 끈다.
# 세션을 요청끼리 공유하지 않으므로 안전하다.
engine = create_engine(f"sqlite:///{DB_PATH}", connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine)


class Base(DeclarativeBase):
    """모든 ORM 모델의 부모."""


def get_db():
    """Depends로 주입하는 세션. 요청이 끝나면 반드시 닫는다."""
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()
