from __future__ import annotations
# pyright: reportMissingImports=false

import os
import time
from datetime import datetime
from pathlib import Path
from typing import List, Optional

from sqlalchemy import JSON, Boolean, Column, DateTime, Integer, Text, create_engine, desc
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import declarative_base, sessionmaker

from .base import BaseStore
from .models import QueryRun, QueryRunCreate

Base = declarative_base()


class QueryRunRow(Base):
    __tablename__ = "query_runs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    query = Column(Text, nullable=False)
    query_helpers = Column(JSON, nullable=False, default=list)
    pages = Column(JSON, nullable=False, default=list)
    final_response = Column(Text, nullable=False)
    summarize = Column(Boolean, nullable=True, default=False)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)


class SQLStore(BaseStore):
    """SQL-backed implementation (Postgres or SQLite fallback)."""

    def __init__(self, url: str | None = None):
        self.database_url = url or os.getenv("DATABASE_URL") or "sqlite:///./data/rag.sqlite3"
        if self.database_url.startswith("sqlite:///"):
            data_dir = Path(self.database_url.replace("sqlite:///", "")).parent
            data_dir.mkdir(parents=True, exist_ok=True)

        self.engine = create_engine(self.database_url, future=True)
        for attempt in range(3):
            try:
                Base.metadata.create_all(self.engine)
                break
            except SQLAlchemyError:
                if attempt == 2:
                    raise
                time.sleep(1)
        self.SessionLocal = sessionmaker(
            autocommit=False,
            autoflush=False,
            bind=self.engine,
            expire_on_commit=False,
            future=True,
        )

    def _to_model(self, row: QueryRunRow) -> QueryRun:
        return QueryRun(
            id=row.id,
            query=row.query,
            query_helpers=row.query_helpers or [],
            pages=row.pages or [],
            final_response=row.final_response,
            summarize=row.summarize,
            created_at=row.created_at,
        )

    def save_query_run(self, run: QueryRunCreate) -> QueryRun:
        session = self.SessionLocal()
        try:
            created_at = run.created_at or datetime.utcnow()
            row = QueryRunRow(
                query=run.query,
                query_helpers=run.query_helpers or [],
                pages=[page.model_dump() for page in run.pages],
                final_response=run.final_response,
                summarize=run.summarize,
                created_at=created_at,
            )
            session.add(row)
            session.commit()
            session.refresh(row)
            return self._to_model(row)
        except SQLAlchemyError:
            session.rollback()
            raise
        finally:
            session.close()

    def list_query_runs(self, limit: int = 20) -> List[QueryRun]:
        session = self.SessionLocal()
        try:
            rows = (
                session.query(QueryRunRow)
                .order_by(desc(QueryRunRow.created_at))
                .limit(limit)
                .all()
            )
            return [self._to_model(row) for row in rows]
        finally:
            session.close()

    def get_query_run(self, run_id: int) -> Optional[QueryRun]:
        session = self.SessionLocal()
        try:
            row = session.get(QueryRunRow, run_id)
            return self._to_model(row) if row else None
        finally:
            session.close()

    def delete_query_run(self, run_id: int) -> bool:
        session = self.SessionLocal()
        try:
            row = session.get(QueryRunRow, run_id)
            if not row:
                return False
            session.delete(row)
            session.commit()
            return True
        except SQLAlchemyError:
            session.rollback()
            raise
        finally:
            session.close()
