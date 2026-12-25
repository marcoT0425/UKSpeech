import unicodedata

ARM_MAP = {
    "ա": "a", "բ": "b", "գ": "g", "դ": "d", "ե": "e",
    "զ": "z", "է": "ê", "ը": "ə", "թ": "t'", "ժ": "zh",
    "ի": "i", "լ": "l", "խ": "kh", "ծ": "c", "կ": "k",
    "հ": "h", "ձ": "dz", "ղ": "gh", "ճ": "ch", "մ": "m",
    "յ": "y", "ն": "n", "շ": "sh", "ո": "vo", "չ": "ch'",
    "պ": "p", "ջ": "j", "ռ": "rr", "ս": "s", "վ": "v",
    "տ": "t", "ր": "r", "ց": "c'", "ւ": "w", "փ": "p'",
    "ք": "k'", "օ": "ô", "ֆ": "f",
}

VOWELS_ARM = set("աեէըիոօուև")

AMBIGUOUS_PAIRS = {
    ("տ", "ս"): "t•s",
    ("դ", "զ"): "d•z",
    ("ս", "խ"): "s•kh",
    ("զ", "գ"): "z•g",
    ("ս", "շ"): "s•sh",
    ("զ", "ժ"): "z•zh",
    ("կ", "խ"): "k•kh",
    ("տ", "չ"): "t•ch",
    ("տ", "ճ"): "t•ch",
    ("ն", "գ"): "n•g",
    ("ձ", "զ"): "dz•z",
    ("ր", "ռ"): "r•rr",
    ("ռ", "ր"): "rr•r",
}

DIGRAPH_PREFIXES = ("kh", "zh", "dz", "gh", "ch", "sh", "vo", "rr")


def _apply_case(text: str, upper: bool) -> str:
    if not upper or not text:
        return text
    return text[0].upper() + text[1:]


def romanize_armenian(text: str) -> str:
    normalized = unicodedata.normalize("NFC", text)
    out = []
    prev_low = ""
    prev_was_arm = False
    prev_piece = ""
    i = 0
    n = len(normalized)

    while i < n:
        ch = normalized[i]
        low = ch.lower()
        is_upper = ch.isupper()

        if low == "և" or (low == "ե" and i + 1 < n and normalized[i + 1].lower() == "ւ"):
            ev_upper = ch.isupper() or (
                low == "ե" and i + 1 < n and normalized[i + 1].isupper()
            )
            piece = "ev" if not prev_was_arm else "ev"
            if prev_was_arm and prev_low in VOWELS_ARM:
                piece = "•ev"
            out.append(_apply_case(piece, ev_upper))
            prev_low = "և"
            prev_was_arm = True
            prev_piece = piece
            i += 2 if low == "ե" else 1
            continue

        if low == "ո" and i + 1 < n and normalized[i + 1].lower() == "ւ":
            piece = "u"
            if prev_was_arm and prev_low in VOWELS_ARM:
                piece = "•u"
            out.append(_apply_case(piece, is_upper))
            prev_low = "ու"
            prev_was_arm = True
            prev_piece = piece
            i += 2
            continue

        if low not in ARM_MAP:
            out.append(ch)
            prev_low = ""
            prev_was_arm = False
            prev_piece = ""
            i += 1
            continue

        if prev_was_arm and (prev_low, low) in AMBIGUOUS_PAIRS:
            if out:
                out.pop()
            piece = AMBIGUOUS_PAIRS[(prev_low, low)]
            out.append(_apply_case(piece, is_upper))
            prev_low = low
            prev_was_arm = True
            prev_piece = piece
            i += 1
            continue

        piece = ARM_MAP[low]

        if low == "ո" and prev_was_arm:
            piece = "o"

        if prev_was_arm and prev_low == "ր" and low == "հ":
            piece = "•h"
        elif prev_was_arm and prev_piece.endswith("n") and piece.startswith("g"):
            piece = "•" + piece
        elif prev_was_arm and prev_piece.endswith("s") and piece.startswith("h"):
            piece = "•" + piece
        elif prev_was_arm and prev_piece.endswith("t") and piece.startswith("h"):
            piece = "•" + piece
        elif prev_was_arm and prev_piece.endswith("d") and piece.startswith("z"):
            piece = "•" + piece
        elif prev_was_arm and prev_piece.endswith("k") and piece.startswith("h"):
            piece = "•" + piece
        elif prev_was_arm and prev_low in VOWELS_ARM and low in VOWELS_ARM:
            piece = "•" + piece

        out.append(_apply_case(piece, is_upper))
        prev_low = low
        prev_was_arm = True
        prev_piece = piece
        i += 1

    return "".join(out)


if __name__ == "__main__":
    text = input("")
    print(romanize_armenian(text))
