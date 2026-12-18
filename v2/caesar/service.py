from caesar.alphabets import Alphabet, alphabets_for
from caesar.models import BruteForceResult, Language


class CaesarService:
    
    def encrypt(self, text: str, shift: int, language: Language = Language.EN) -> str:
        return self._transform(text, shift, language)

    def decrypt(self, text: str, shift: int, language: Language = Language.EN) -> str:
        return self._transform(text, -shift, language)

    def brute_force(
        self, text: str, language: Language = Language.EN
    ) -> list[BruteForceResult]:
        max_size = max(alphabet.size for alphabet in alphabets_for(language))
        return [
            BruteForceResult(shift, self.decrypt(text, shift, language))
            for shift in range(1, max_size)
        ]

    def _transform(self, text: str, shift: int, language: Language) -> str:
        alphabets = alphabets_for(language)
        return "".join(self._shift_char(char, shift, alphabets) for char in text)

    @staticmethod
    def _shift_char(char: str, shift: int, alphabets: tuple[Alphabet, ...]) -> str:
        for alphabet in alphabets:
            shifted = alphabet.shift_char(char, shift)
            if shifted is not None:
                return shifted
        return char
