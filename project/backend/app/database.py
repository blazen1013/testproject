from contextlib import contextmanager
from typing import Iterator

import os
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
from dotenv import load_dotenv

# .env 파일 로드
load_dotenv()

# 환경 변수에서 DATABASE_URL 읽기 (없으면 기본값은 SQLite)
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "sqlite:///./app.db"  # 기본값: SQLite (로컬 파일)
)

# MySQL 예시:
# DATABASE_URL = "mysql+pymysql://root:1234@127.0.0.1:3306/colink?charset=utf8mb4"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {},
    future=True,
)

SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)

Base = declarative_base()


def init_db() -> None:
    """모든 데이터베이스 테이블을 생성합니다."""
    from . import models  # noqa: F401 (모델을 등록하기 위해 import)
    Base.metadata.create_all(bind=engine)


@contextmanager
def session_scope() -> Iterator[sessionmaker]:
    """트랜잭션 범위를 제공하는 유틸리티 함수"""
    session = SessionLocal()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def get_db() -> Iterator[sessionmaker]:
    """FastAPI Depends()에서 쓰이는 DB 세션"""
    with session_scope() as session:
        yield session
