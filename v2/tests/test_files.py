import pytest

from caesar.files import transform_file
from caesar.models import Language
from caesar.service import CaesarService


def test_file_encrypt_decrypt_roundtrip(tmp_path):
    service = CaesarService()
    source = tmp_path / "plain.txt"
    encrypted = tmp_path / "enc.txt"
    restored = tmp_path / "dec.txt"
    source.write_text("Hello, Мир!", encoding="utf-8")

    transform_file(source, encrypted, lambda t: service.encrypt(t, 4, Language.BOTH))
    transform_file(encrypted, restored, lambda t: service.decrypt(t, 4, Language.BOTH))

    assert encrypted.read_text(encoding="utf-8") != "Hello, Мир!"
    assert restored.read_text(encoding="utf-8") == "Hello, Мир!"


def test_missing_source_file_raises(tmp_path):
    with pytest.raises(FileNotFoundError):
        transform_file(tmp_path / "no.txt", tmp_path / "out.txt", str.upper)
