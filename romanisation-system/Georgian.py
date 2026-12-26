import unicodedata

GEO_MAP = {
    "ა": "a", "ბ": "b", "გ": "g", "დ": "d", "ე": "e",
    "ვ": "v", "ზ": "z", "ჱ": "é", "თ": "t", "ი": "i",
    "კ": "k'", "ლ": "l", "მ": "m", "ნ": "n", "ჲ": "y",
    "ო": "o", "პ": "p'", "ჟ": "zh", "რ": "r", "ს": "s",
    "ტ": "t'", "ჳ": "w", "უ": "u", "ფ": "p", "ქ": "k",
    "ღ": "gh", "ყ": "q'", "შ": "sh", "ჩ": "ch", "ც": "ts",
    "ძ": "dz", "წ": "ts'", "ჭ": "ch'", "ხ": "kh", "ჴ": "q'",
    "ჯ": "j", "ჰ": "h", "ჵ": "ō",
}

VOWELS_GEO = set("აეიოუჱჵ")

AMBIGUOUS_PAIRS = {
    ("ტ", "ს"): "t'•s",
    ("თ", "ს"): "t•s",
    ("დ", "ზ"): "d•z",
    ("ძ", "ზ"): "dz•z",
    ("წ", "ს"): "ts'•s",
    ("ც", "ს"): "ts•s",
    ("ჭ", "შ"): "ch'•sh",
    ("ჩ", "შ"): "ch•sh",
    ("ს", "ხ"): "s•kh",
    ("ზ", "გ"): "z•g",
    ("ს", "შ"): "s•sh",
    ("ზ", "ჟ"): "z•zh",
    ("კ", "ხ"): "k'•kh",
    ("ქ", "ხ"): "k•kh",
    ("ტ", "ჩ"): "t'•ch",
    ("ტ", "ჭ"): "t'•ch'",
    ("თ", "ჩ"): "t•ch",
    ("თ", "ჭ"): "t•ch'",
    ("ნ", "გ"): "n•g",
    ("ღ", "ჰ"): "gh•h",
    ("ყ", "ჰ"): "q'•h",
    ("რ", "ჰ"): "r•h",
}

DIGRAPH_PREFIXES = ("zh", "kh", "gh", "sh", "ch", "ts", "dz")


def _apply_case(piece: str, upper: bool) -> str:
    if not upper or not piece:
        return piece
    return piece[0].upper() + piece[1:]


def romanize_georgian(text: str) -> str:
    normalized = unicodedata.normalize("NFC", text)
    out = []
    prev_low = ""
    prev_was_geo = False
    prev_piece = ""
    n = len(normalized)

    for i, ch in enumerate(normalized):
        low = ch.lower()
        is_upper = ch.isupper()

        if low not in GEO_MAP:
            out.append(ch)
            prev_low = ""
            prev_was_geo = False
            prev_piece = ""
            continue

        if prev_was_geo and (prev_low, low) in AMBIGUOUS_PAIRS:
            if out:
                out.pop()
            piece = AMBIGUOUS_PAIRS[(prev_low, low)]
            out.append(_apply_case(piece, is_upper))
            prev_low = low
            prev_was_geo = True
            prev_piece = piece
            continue

        piece = GEO_MAP[low]

        if prev_was_geo:
            if prev_low in VOWELS_GEO and low in VOWELS_GEO:
                piece = "•" + piece
            elif prev_piece.endswith("n") and piece.startswith("g"):
                piece = "•" + piece
            elif prev_piece.endswith("s") and piece.startswith("h"):
                piece = "•" + piece
            elif prev_piece.endswith("z") and piece.startswith("h"):
                piece = "•" + piece
            elif prev_piece.endswith("k") and piece.startswith("h"):
                piece = "•" + piece
            elif prev_piece.endswith("g") and piece.startswith("h"):
                piece = "•" + piece
            elif prev_piece.endswith("c") and piece.startswith("h"):
                piece = "•" + piece
            elif prev_piece.endswith("t") and piece.startswith("s"):
                piece = "•" + piece
            elif prev_piece.endswith("d") and piece.startswith("z"):
                piece = "•" + piece

        out.append(_apply_case(piece, is_upper))
        prev_low = low
        prev_was_geo = True
        prev_piece = piece

    return "".join(out)


if __name__ == "__main__":
    text = input("")
    print(romanize_georgian(text))
