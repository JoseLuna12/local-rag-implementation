from __future__ import annotations

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field


class PageRecord(BaseModel):
    url: str
    title: Optional[str] = None
    published_at: Optional[str] = None
    summary: Optional[str] = None
    accepted: bool = True


class QueryRunBase(BaseModel):
    query: str
    query_helpers: List[str] = Field(default_factory=list)
    pages: List[PageRecord] = Field(default_factory=list)
    final_response: str
    summarize: bool | None = None


class QueryRunCreate(QueryRunBase):
    created_at: datetime | None = None


class QueryRun(QueryRunBase):
    id: int
    created_at: datetime

    model_config = {"from_attributes": True}
