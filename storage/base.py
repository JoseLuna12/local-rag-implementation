from __future__ import annotations

from abc import ABC, abstractmethod
from typing import List, Optional

from .models import QueryRun, QueryRunCreate


class BaseStore(ABC):
    """Abstract storage contract for persisting query runs."""

    @abstractmethod
    def save_query_run(self, run: QueryRunCreate) -> QueryRun:
        ...

    @abstractmethod
    def list_query_runs(self, limit: int = 20) -> List[QueryRun]:
        ...

    @abstractmethod
    def get_query_run(self, run_id: int) -> Optional[QueryRun]:
        ...

    @abstractmethod
    def delete_query_run(self, run_id: int) -> bool:
        ...
