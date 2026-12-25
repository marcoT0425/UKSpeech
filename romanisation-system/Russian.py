from __future__ import annotations
import re
import unicodedata

COMBINING_ACUTE = "\u0301"

BASE_MAP: dict[str, str] = {
    "а": "a",
    "б": "b",
    "в": "v",
    "г": "g",
    "д": "d",
    "е": "e",      # overridden by iotation rule -> "ye"
    "ё": "ë",      # overridden by iotation rule -> "yë"
    "ж": "zh",
    "з": "z",
    "и": "i",
    "й": "y",
    "к": "k",
    "л": "l",
    "м": "m",
    "н": "n",
    "о": "o",
    "п": "p",
    "р": "r",
    "с": "s",
    "т": "t",
    "у": "u",
    "ф": "f",
    "х": "kh",
    "ц": "ts",
    "ч": "ch",
    "ш": "sh",
    "щ": "shh",
    "ъ": '"',
    "ы": "ï",
    "ь": "'",
    "э": "è",
    "ю": "yu",
    "я": "ya",
}

CYRILLIC_VOWELS = set("аеёиоуыэюя")
IOTATED_VOWELS = set("еёюя")
PRE_Y_DOT_VOWELS = set("ауэ")  # й -> y• before а, у, э

NON_DIGRAPH_PAIRS: dict[str, str] = {
    "тс": "t•s",
    "дз": "d•z",
    "сх": "s•kh",
    "зх": "z•kh",
    "шх": "sh•kh",
    "чх": "ch•kh",
    "сш": "s•sh",
    "зж": "z•zh",
    "тш": "t•sh",
}

ACUTE_ON_LATIN: dict[str, str] = {
    "a": "á",
    "e": "é",
    "ë": "ë́",
    "i": "í",
    "o": "ó",
    "u": "ú",
    "ï": "ḯ",
    "è": "è́",
}


def apply_acute_to_roman(token: str) -> str:
    if token.startswith("y") and len(token) > 1:
        head, rest = token[0], token[1:]
        if rest and rest[0] in ACUTE_ON_LATIN:
            return head + ACUTE_ON_LATIN[rest[0]] + rest[1:]
    for i, ch in enumerate(token):
        if ch in ACUTE_ON_LATIN:
            return token[:i] + ACUTE_ON_LATIN[ch] + token[i + 1 :]
    return token + COMBINING_ACUTE


def _tokenize_cyrillic_with_stress(text: str) -> list[tuple[str, bool]]:
    nfd = unicodedata.normalize("NFD", text)
    tokens: list[tuple[str, bool]] = []
    i = 0
    while i < len(nfd):
        ch = nfd[i]
        has_acute = False
        while i + 1 < len(nfd) and nfd[i + 1] == COMBINING_ACUTE:
            has_acute = True
            i += 1
        tokens.append((ch, has_acute))
        i += 1
    return tokens


def _classify_prev(prev_lower: str | None) -> str:
    if not prev_lower or not re.match(r"[а-яё]", prev_lower):
        return "NONE"
    if prev_lower == "й":
        return "Y"
    if prev_lower == "ъ":
        return "HARD"
    if prev_lower == "ь":
        return "SOFT"
    if prev_lower in CYRILLIC_VOWELS:
        return "VOWEL"
    return "CONS"


def _match_case(template: str, roman: str) -> str:
    if template.isupper():
        return roman.upper()
    if template and template[0].isupper():
        return roman[0].upper() + roman[1:]
    return roman


def romanise_russian(text: str, *, y_dot_before_o: bool = False) -> str:
    chars = _tokenize_cyrillic_with_stress(text)
    n = len(chars)
    out: list[str] = []

    pre_y_vowels = set(PRE_Y_DOT_VOWELS)
    if y_dot_before_o:
        pre_y_vowels.add("о")

    i = 0
    while i < n:
        ch, stressed = chars[i]
        low = ch.lower()

        if not re.match(r"[а-яё]", low):
            out.append(ch)
            i += 1
            continue

        prev_low = None
        for j in range(i - 1, -1, -1):
            cand = chars[j][0].lower()
            if re.match(r"[а-яё]", cand):
                prev_low = cand
                break

        next_low = None
        for j in range(i + 1, n):
            cand = chars[j][0].lower()
            if re.match(r"[а-яё]", cand):
                next_low = cand
                break

        prev_kind = _classify_prev(prev_low)

        if next_low is not None:
            pair = low + next_low
            if pair in NON_DIGRAPH_PAIRS:
                _, next_stressed = chars[i + 1]
                mapped = NON_DIGRAPH_PAIRS[pair]
                if stressed:
                    parts = mapped.split("•")
                    parts[0] = apply_acute_to_roman(parts[0])
                    mapped = "•".join(parts)
                roman = _match_case(ch, mapped)
                out.append(roman)
                i += 2
                if next_stressed and "•" in roman:
                    left, right = roman.split("•", 1)
                    out[-1] = f"{left}•{apply_acute_to_roman(right)}"
                continue

        if low == "й" and next_low in pre_y_vowels:
            roman = _match_case(ch, "y•")
            if stressed:
                roman = roman.rstrip("•") + COMBINING_ACUTE + "•"
            out.append(roman)
            i += 1
            continue

        if low == "э" and prev_kind == "CONS":
            roman = "•" + _match_case(ch, "è")
            if stressed:
                roman = "•" + apply_acute_to_roman(_match_case(ch, "è"))
            out.append(roman)
            i += 1
            continue

        if low in ("е", "ё"):
            jotated = prev_kind in ("NONE", "VOWEL", "Y", "HARD", "SOFT")
            base = ("y" if jotated else "") + ("e" if low == "е" else "ë")
            roman = _match_case(ch, base)
            if stressed:
                roman = apply_acute_to_roman(roman)
            out.append(roman)
            i += 1
            continue

        roman = _match_case(ch, BASE_MAP.get(low, low))
        if stressed:
            roman = apply_acute_to_roman(roman)

        if (
            low in CYRILLIC_VOWELS
            and low not in IOTATED_VOWELS
            and next_low in CYRILLIC_VOWELS
            and next_low not in IOTATED_VOWELS
        ):
            roman = roman + "•"

        out.append(roman)
        i += 1

    result = "".join(out)
    result = re.sub(r"•{2,}", "•", result)
    result = re.sub(r"•(?=\s|$|[.,!?;:])", "", result)
    return unicodedata.normalize("NFC", result)


if __name__ == "__main__":
    while True:
        raw = input("")
        if not raw:
            break
        print(romanise_russian(raw))
