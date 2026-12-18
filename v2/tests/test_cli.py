import pytest

from caesar.cli import CaesarCli, parse_language, parse_shift
from caesar.models import Language
from caesar.service import CaesarService
from caesar.storage import JsonHistoryStorage

FIXED_TIME = "2026-01-01 00:00:00"


def run_cli(inputs, tmp_path):
    answers = iter(inputs)
    output: list[str] = []
    storage = JsonHistoryStorage(tmp_path / "history.json")
    cli = CaesarCli(
        CaesarService(),
        storage,
        read=lambda _prompt: next(answers),
        write=output.append,
        clock=lambda: FIXED_TIME,
    )
    cli.run()
    return output, storage


def test_encrypt_text_flow(tmp_path):
    output, _ = run_cli(["1", "Hello", "en", "3", "7"], tmp_path)
    assert "Result: Khoor" in output


def test_defaults_are_used_for_empty_input(tmp_path):
    output, _ = run_cli(["1", "abc", "", "", "7"], tmp_path)
    assert "Result: def" in output


def test_bad_shift_falls_back_to_default(tmp_path):
    output, _ = run_cli(["1", "abc", "en", "xx", "7"], tmp_path)
    assert "bad shift, using 3" in output
    assert "Result: def" in output


def test_unknown_language_shows_error_and_continues(tmp_path):
    output, _ = run_cli(["1", "abc", "fr", "7"], tmp_path)
    assert any(line.startswith("Error: Unknown language") for line in output)


def test_unknown_menu_option(tmp_path):
    output, _ = run_cli(["99", "7"], tmp_path)
    assert "unknown option" in output


def test_operations_are_saved_to_history(tmp_path):
    output, storage = run_cli(["1", "abc", "en", "3", "6", "7"], tmp_path)
    assert len(storage.load()) == 1
    assert any("encrypt (en, shift 3): abc -> def" in line for line in output)


def test_empty_history_message(tmp_path):
    output, _ = run_cli(["6", "7"], tmp_path)
    assert "History is empty" in output


def test_brute_force_prints_all_shifts(tmp_path):
    output, _ = run_cli(["3", "def", "en", "7"], tmp_path)
    assert "shift 3: abc" in output
    assert sum(line.startswith("shift ") for line in output) == 25


def test_encrypt_file_flow(tmp_path):
    source = tmp_path / "in.txt"
    target = tmp_path / "out.txt"
    source.write_text("abc", encoding="utf-8")
    run_cli(["4", str(source), str(target), "en", "3", "7"], tmp_path)
    assert target.read_text(encoding="utf-8") == "def"


def test_missing_input_file_shows_error(tmp_path):
    missing = str(tmp_path / "missing.txt")
    target = str(tmp_path / "out.txt")
    output, _ = run_cli(["4", missing, target, "", "", "7"], tmp_path)
    assert any(line.startswith("Error:") for line in output)


@pytest.mark.parametrize(("raw", "expected"), [("", 3), (" 5 ", 5), ("-2", -2)])
def test_parse_shift(raw, expected):
    assert parse_shift(raw) == expected


def test_parse_shift_rejects_text():
    with pytest.raises(ValueError, match="Bad shift"):
        parse_shift("abc")


@pytest.mark.parametrize(
    ("raw", "expected"),
    [("", Language.EN), ("RU", Language.RU), ("both", Language.BOTH)],
)
def test_parse_language(raw, expected):
    assert parse_language(raw) == expected
