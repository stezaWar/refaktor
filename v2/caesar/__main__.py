

from pathlib import Path

from caesar.cli import CaesarCli
from caesar.service import CaesarService
from caesar.storage import JsonHistoryStorage

HISTORY_FILE = Path("history.json")


def main() -> None:
    cli = CaesarCli(CaesarService(), JsonHistoryStorage(HISTORY_FILE))
    cli.run()


if __name__ == "__main__":
    main()
