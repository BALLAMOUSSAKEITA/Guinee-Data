"""Itérateurs de pagination."""

from __future__ import annotations

from collections.abc import Iterator
from typing import Any, Callable, Generic, TypeVar

T = TypeVar("T")


class Paginator(Generic[T]):
    """Itère sur toutes les pages d'une liste paginée."""

    def __init__(
        self,
        fetch_page: Callable[[int, int], tuple[list[T], int]],
        page_size: int = 100,
    ) -> None:
        self._fetch_page = fetch_page
        self._page_size = page_size

    def __iter__(self) -> Iterator[T]:
        page = 1
        total = None
        while total is None or (page - 1) * self._page_size < total:
            items, total = self._fetch_page(page, self._page_size)
            if not items:
                break
            yield from items
            page += 1
