import pytest

from caesar.alphabets import Alphabet
from caesar.models import Language
from caesar.service import CaesarService

service = CaesarService()


@pytest.mark.parametrize(
    ("text", "shift", "language", "expected"),
    [
        ("abc", 3, Language.EN, "def"),
        ("Hello, World!", 3, Language.EN, "Khoor, Zruog!"),
        ("xyz", 3, Language.EN, "abc"),
        ("Привет", 3, Language.RU, "Тулезх"),
        ("ё", 1, Language.RU, "ж"),
        ("я", 1, Language.RU, "а"),
        ("Hi Мир", 1, Language.BOTH, "Ij Нйс"),
    ],
)
def test_encrypt_known_values(text, shift, language, expected):
    assert service.encrypt(text, shift, language) == expected


def test_non_letters_are_unchanged():
    assert service.encrypt("123 !?\n", 5, Language.EN) == "123 !?\n"


def test_russian_letters_untouched_in_english_mode():
    assert service.encrypt("Привет", 3, Language.EN) == "Привет"


@pytest.mark.parametrize("shift", [0, 26, 52, -26])
def test_shift_multiple_of_alphabet_size_is_identity(shift):
    assert service.encrypt("Hello", shift, Language.EN) == "Hello"


def test_shift_bigger_than_alphabet_wraps():
    assert service.encrypt("abc", 29, Language.EN) == service.encrypt("abc", 3)


def test_negative_shift_goes_backwards():
    assert service.encrypt("abc", -1, Language.EN) == "zab"


@pytest.mark.parametrize("language", list(Language))
@pytest.mark.parametrize("shift", [-40, -1, 0, 1, 3, 25, 100])
def test_decrypt_reverses_encrypt(language, shift):
    text = "Hello, Мир! Ёжик 42"
    encrypted = service.encrypt(text, shift, language)
    assert service.decrypt(encrypted, shift, language) == text


def test_brute_force_english_has_25_variants():
    assert len(service.brute_force("abc", Language.EN)) == 25


def test_brute_force_russian_has_32_variants():
    assert len(service.brute_force("абв", Language.RU)) == 32


def test_brute_force_contains_original_text():
    secret = service.encrypt("Hello World", 5, Language.EN)
    results = service.brute_force(secret, Language.EN)
    assert any(r.shift == 5 and r.text == "Hello World" for r in results)


def test_empty_text():
    assert service.encrypt("", 3, Language.EN) == ""


def test_invalid_language_is_rejected():
    with pytest.raises(ValueError, match="not a valid Language"):
        Language("fr")


def test_alphabet_with_different_lengths_is_rejected():
    with pytest.raises(ValueError, match="same length"):
        Alphabet("abc", "AB")
