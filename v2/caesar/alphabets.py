from dataclasses import dataclass
from string import ascii_lowercase, ascii_uppercase

from caesar.models import Language


@dataclass(frozen=True, slots=True)
class Alphabet:
    """Алфавит с нижним и верхним регистром. Знает, как сдвигать свои буквы."""

    lower: str
    upper: str

    def __post_init__(self) -> None:
        if len(self.lower) != len(self.upper):
            msg = "Lower and upper alphabets must have the same length"
            raise ValueError(msg)

    @property
    def size(self) -> int:
        return len(self.lower)

    def shift_char(self, char: str, shift: int) -> str | None:
        """Сдвигает букву; для чужого символа возвращает None."""
        for letters in (self.lower, self.upper):
            index = letters.find(char)
            if index != -1:
                return letters[(index + shift) % self.size]
        return None


ENGLISH = Alphabet(ascii_lowercase, ascii_uppercase)
RUSSIAN = Alphabet(
    "абвгдеёжзийклмнопрстуфхцчшщъыьэюя",
    "АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ",
)

ALPHABETS_BY_LANGUAGE: dict[Language, tuple[Alphabet, ...]] = {
    Language.EN: (ENGLISH,),
    Language.RU: (RUSSIAN,),
    Language.BOTH: (ENGLISH, RUSSIAN),
}


def alphabets_for(language: Language) -> tuple[Alphabet, ...]:
    """Диспетчеризация через словарь вместо цепочки if/elif."""
    return ALPHABETS_BY_LANGUAGE[language]
