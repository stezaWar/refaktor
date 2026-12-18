from collections.abc import Callable
from datetime import datetime
from pathlib import Path

from caesar.files import transform_file
from caesar.models import (
    DEFAULT_LANGUAGE,
    DEFAULT_SHIFT,
    HistoryEntry,
    Language,
    Operation,
)
from caesar.service import CaesarService
from caesar.storage import HistoryStorage, StorageError

MENU = """1) encrypt text
2) decrypt text
3) brute force
4) encrypt file
5) decrypt file
6) history
7) exit"""
EXIT_CHOICE = "7"

TextAction = Callable[[str, int, Language], str]


def parse_shift(raw: str) -> int:
    """Пустая строка даёт сдвиг по умолчанию; нечисло — ValueError."""
    value = raw.strip()
    if not value:
        return DEFAULT_SHIFT
    try:
        return int(value)
    except ValueError:
        msg = f"Bad shift: {raw!r}"
        raise ValueError(msg) from None


def parse_language(raw: str) -> Language:
    """Пустая строка даёт язык по умолчанию; неизвестный язык — ValueError."""
    value = raw.strip().lower()
    if not value:
        return DEFAULT_LANGUAGE
    try:
        return Language(value)
    except ValueError:
        msg = f"Unknown language: {raw!r}"
        raise ValueError(msg) from None


def _now() -> str:
    return str(datetime.now())


class CaesarCli:
    def __init__(
        self,
        service: CaesarService,
        storage: HistoryStorage,
        read: Callable[[str], str] = input,
        write: Callable[[str], None] = print,
        clock: Callable[[], str] = _now,
    ) -> None:
        self._service = service
        self._storage = storage
        self._read = read
        self._write = write
        self._clock = clock
        self._operations_done = 0
        self._text_actions: dict[Operation, TextAction] = {
            Operation.ENCRYPT: service.encrypt,
            Operation.DECRYPT: service.decrypt,
        }
        self._commands: dict[str, Callable[[], None]] = {
            "1": lambda: self._process_text(Operation.ENCRYPT),
            "2": lambda: self._process_text(Operation.DECRYPT),
            "3": self._brute_force,
            "4": lambda: self._process_file(Operation.ENCRYPT),
            "5": lambda: self._process_file(Operation.DECRYPT),
            "6": self._show_history,
        }

    def run(self) -> None:
        self._write("=== CAESAR TOOL v2 ===")
        while True:
            self._write(MENU)
            choice = self._read("> ").strip()
            if choice == EXIT_CHOICE:
                self._write(f"Bye! ops this session: {self._operations_done}")
                return
            self._dispatch(choice)

    def _dispatch(self, choice: str) -> None:
        command = self._commands.get(choice)
        if command is None:
            self._write("unknown option")
            return
        try:
            command()
        except (ValueError, OSError, StorageError) as exc:
            self._write(f"Error: {exc}")

    def _ask_language(self) -> Language:
        return parse_language(self._read("Language (en/ru/both) [en]: "))

    def _ask_shift(self) -> int:
        try:
            return parse_shift(self._read("Shift [3]: "))
        except ValueError:
            self._write(f"bad shift, using {DEFAULT_SHIFT}")
            return DEFAULT_SHIFT

    def _process_text(self, operation: Operation) -> None:
        text = self._read("Text: ")
        language = self._ask_language()
        shift = self._ask_shift()
        result = self._text_actions[operation](text, shift, language)
        self._write(f"Result: {result}")
        self._record(operation, language, shift, text, result)

    def _process_file(self, operation: Operation) -> None:
        source = self._read("Input file: ")
        target = self._read("Output file: ")
        language = self._ask_language()
        shift = self._ask_shift()
        action = self._text_actions[operation]
        transform_file(
            Path(source),
            Path(target),
            lambda text: action(text, shift, language),
        )
        self._write(f"done, file saved to {target}")
        file_operation = Operation(f"{operation}_file")
        self._record(file_operation, language, shift, source, target)

    def _brute_force(self) -> None:
        text = self._read("Text: ")
        language = self._ask_language()
        for item in self._service.brute_force(text, language):
            self._write(f"shift {item.shift}: {item.text}")

    def _show_history(self) -> None:
        entries = self._storage.load()
        if not entries:
            self._write("History is empty")
        for entry in entries:
            self._write(
                f"[{entry.timestamp}] {entry.operation} "
                f"({entry.language}, shift {entry.shift}): "
                f"{entry.source} -> {entry.result}"
            )

    def _record(
        self,
        operation: Operation,
        language: Language,
        shift: int,
        source: str,
        result: str,
    ) -> None:
        entry = HistoryEntry(operation, language, shift, source, result, self._clock())
        self._storage.append(entry)
        self._operations_done += 1
