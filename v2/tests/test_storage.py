import pytest

from caesar.models import HistoryEntry, Language, Operation
from caesar.storage import JsonHistoryStorage, StorageError


def make_entry(source: str = "abc") -> HistoryEntry:
    return HistoryEntry(
        Operation.ENCRYPT, Language.EN, 3, source, "def", "2026-01-01 00:00:00"
    )


def test_load_missing_file_returns_empty_list(tmp_path):
    assert JsonHistoryStorage(tmp_path / "none.json").load() == []


def test_append_and_load_roundtrip(tmp_path):
    storage = JsonHistoryStorage(tmp_path / "h.json")
    storage.append(make_entry("one"))
    storage.append(make_entry("two"))
    assert [e.source for e in storage.load()] == ["one", "two"]


def test_unicode_is_preserved(tmp_path):
    storage = JsonHistoryStorage(tmp_path / "h.json")
    storage.append(make_entry("Привет"))
    assert storage.load()[0].source == "Привет"


def test_corrupted_json_raises_storage_error(tmp_path):
    path = tmp_path / "h.json"
    path.write_text("{not json", encoding="utf-8")
    with pytest.raises(StorageError):
        JsonHistoryStorage(path).load()


def test_wrong_structure_raises_storage_error(tmp_path):
    path = tmp_path / "h.json"
    path.write_text('[{"operation": "encrypt"}]', encoding="utf-8")
    with pytest.raises(StorageError):
        JsonHistoryStorage(path).load()
