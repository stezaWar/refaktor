"""Модели данных и константы предметной области."""

from dataclasses import asdict, dataclass
from enum import StrEnum
from typing import Self

DEFAULT_SHIFT = 3


class Language(StrEnum):
    EN = "en"
    RU = "ru"
    BOTH = "both"


DEFAULT_LANGUAGE = Language.EN


class Operation(StrEnum):
    ENCRYPT = "encrypt"
    DECRYPT = "decrypt"
    ENCRYPT_FILE = "encrypt_file"
    DECRYPT_FILE = "decrypt_file"


@dataclass(frozen=True, slots=True)
class BruteForceResult:

    shift: int
    text: str


@dataclass(frozen=True, slots=True)
class HistoryEntry:
    operation: Operation
    language: Language
    shift: int
    source: str
    result: str
    timestamp: str

    def to_dict(self) -> dict[str, str | int]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, str | int]) -> Self:
        return cls(
            operation=Operation(data["operation"]),
            language=Language(data["language"]),
            shift=int(data["shift"]),
            source=str(data["source"]),
            result=str(data["result"]),
            timestamp=str(data["timestamp"]),
        )
