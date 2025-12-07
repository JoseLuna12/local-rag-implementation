from __future__ import annotations

from typing import Optional

from .base import BaseStore
from .models import QueryRunCreate
from .sql import SQLStore

_store: Optional[BaseStore] = None


def get_store() -> BaseStore:
    global _store
    if _store is None:
        _store = SQLStore()
    return _store


def log_query_run(run: QueryRunCreate) -> None:
    try:
        store = get_store()
        store.save_query_run(run)
    except Exception as exc:  # noqa: BLE001
        # Storage must never break inference
        print(f"[storage] Failed to persist query run: {exc}")
