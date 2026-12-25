import unicodedata

CYR_TO_BASE = {
    "а": "a", "б": "b", "в": "v", "г": "g", "д": "d",
    "е": "e", "ё": "ë", "ж": "zh", "з": "z", "и": "i",
    "й": "y", "к": "k", "л": "l", "м": "m", "н": "n",
    "о": "o", "п": "p", "р": "r", "с": "s", "т": "t",
    "у": "u", "ф": "f", "х": "kh", "ц": "ts", "ч": "ch",
    "ш": "sh", "щ": "shh", "ъ": '"', "ы": "ï", "ь": "'",
    "э": "eh", "ю": "yu", "я": "ya",
}

ACUTE_MAP = {
    "a": "á", "e": "é", "ë": "ë\u0301", "i": "í", "o": "ó",
    "u": "ú", "ï": "ï\u0301", "eh": "éh", "yu": "yú", "ya": "yá",
    "ye": "yé", "yë": "yë\u0301",
}

VOWELS_CYR = set("аеёиоуыэюя")
IOTATION_TRIGGERS = set("аеёиоуыэюяйъь")

AMBIGUOUS_PAIRS = {
    ("т", "с"): "t•s",
    ("д", "з"): "d•z",
    ("с", "х"): "s•kh",
    ("з", "г"): "z•g",
    ("с", "ш"): "s•sh",
    ("з", "ж"): "z•zh",
    ("ш", "х"): "sh•kh",
    ("к", "х"): "k•kh",
    ("т", "ч"): "t•ch",
    ("ш", "щ"): "sh•shh",
}


def apply_acute(token: str, stressed: bool) -> str:
    if not stressed:
        return token
    if token in ACUTE_MAP:
        return ACUTE_MAP[token]
    return token + "\u0301"


def romanize_russian(text: str) -> str:
    normalized = unicodedata.normalize("NFD", text)
    tokens = []
    i = 0
    n = len(normalized)

    while i < n:
        ch = normalized[i]
        stressed = False
        if i + 1 < n and normalized[i + 1] == "\u0301":
            stressed = True
            i += 1
        tokens.append((ch, stressed))
        i += 1

    out = []
    prev_cyr = ""
    prev_is_word_char = False

    for idx, (ch, stressed) in enumerate(tokens):
        low = ch.lower()
        is_upper = ch.isupper()

        if low == "\u0301":
            if out:
                out[-1] = out[-1] + "\u0301"
            continue

        if low not in CYR_TO_BASE:
            out.append(ch)
            prev_cyr = ""
            prev_is_word_char = False
            continue

        next_ch, _ = tokens[idx + 1] if idx + 1 < n else ("", False)
        next_low = next_ch.lower()

        if (prev_cyr, low) in AMBIGUOUS_PAIRS:
            if out and out[-1].endswith(CYR_TO_BASE[prev_cyr]):
                out[-1] = out[-1][: -len(CYR_TO_BASE[prev_cyr])]
            piece = AMBIGUOUS_PAIRS[(prev_cyr, low)]
        elif low == "й" and next_low in {"а", "у", "э"}:
            piece = "y•"
        elif low == "э" and prev_cyr and prev_cyr not in VOWELS_CYR and prev_cyr != "й":
            piece = apply_acute("•e", stressed)
        elif low == "е":
            iotated = (not prev_is_word_char) or (prev_cyr in Ibr_triggers(prev_cyr) if False else prev_cyr in IOTATION_TRIGGERS)
            base = "ye" if iotated else "e"
            piece = apply_acute(base, stressed)
        elif low == "ё":
            iotated = (not prev_is_word_char) or (prev_cyr in IOTATION_TRIGGERS)
            base = "yë" if iotated else "ë"
            piece = apply_acute(base, stressed)
        else:
            piece = apply_acute(CYR_TO_BASE[low], stressed)

        if is_upper and piece:
            if piece.startswith(("•", "y•")):
                prefix_len = 2 if piece.startswith("y•") else 1
                piece = piece[:prefix_len] + piece[prefix_len:].upper()
            else:
                piece = piece[0].upper() + piece[1:]

        out.append(piece)
        prev_cyr = low
        prev_is_word_char = True

    return "".join(out)


if __name__ == "__main__":
    text = input("")
    print(romanize_russian(text))
