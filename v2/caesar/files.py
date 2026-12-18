from collections.abc import Callable
from pathlib import Path


def transform_file(source: Path, target: Path, transform: Callable[[str], str]) -> None:
    """Читает source, применяет transform и пишет результат в target."""
    text = source.read_text(encoding="utf-8")
    target.write_text(transform(text), encoding="utf-8")
