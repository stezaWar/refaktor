
import json
from pathlib import Path
from typing import Protocol

from caesar.models import HistoryEntry


class StorageError(Exception):
    """Ошибка работы с хранилищем истории."""
class HistoryStorage(Protocol):
    def load(self) -> list[HistoryEntry]: ...

    def append(self, entry: HistoryEntry) -> None: ...


class JsonHistoryStorage:

    def __init__(self, path: Path) -> None:
        self._path = path

    def load(self) -> list[HistoryEntry]:
        if not self._path.exists():
            return []
        try:
            with self._path.open(encoding="utf-8") as file:
                raw = json.load(file)
            return [HistoryEntry.from_dict(item) for item in raw]
        except (ValueError, KeyError, TypeError) as exc:
            msg = f"History file is corrupted: {self._path}"
            raise StorageError(msg) from exc

    def append(self, entry: HistoryEntry) -> None:
        entries = self.load()
        entries.append(entry)
        payload = [item.to_dict() for item in entries]
        with self._path.open("w", encoding="utf-8") as file:
            json.dump(payload, file, ensure_ascii=False, indent=2)
