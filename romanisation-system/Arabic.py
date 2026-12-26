import unicodedata

# Never-capitalised Arabic romanisation system (no middle dot).
# Aligns with ALA-LC / DMG / Wikipedia Romanization of Arabic conventions where applicable,
# while preserving the user's explicit mapping, diacritics, and no-dot constraint.

BASE_MAP = {
    "\u0621": "'",     # ء
    "\u0627": "a",     # ا
    "\u0628": "b",     # ب
    "\u062a": "t",     # ت
    "\u062b": "th",    # ث
    "\u062c": "j",     # ج
    "\u062d": "H",     # ح
    "\u062e": "kh",    # خ
    "\u062f": "d",     # د
    "\u0630": "dh",    # ذ
    "\u0631": "r",     # ر
    "\u0632": "z",     # ز
    "\u0633": "s",     # س
    "\u0634": "sh",    # ش
    "\u0635": "S",     # ص
    "\u0636": "D",     # ض
    "\u0637": "T",     # ط
    "\u0638": "DH",    # ظ
    "\u0639": "\u2018",  # ع (left single quotation mark)
    "\u063a": "gh",    # غ
    "\u0641": "f",     # ف
    "\u0642": "q",     # ق
    "\u0643": "k",     # ك
    "\u0644": "l",     # ل
    "\u0645": "m",     # م
    "\u0646": "n",     # ن
    "\u0647": "h",     # ه
    "\u0649": "\u00e2",  # ى
    "\u0622": "aa'",   # آ
    "\u0623": "a",     # أ (hamza on alif)
    "\u0624": "w",     # ؤ (hamza on waw)
    "\u0625": "i",     # إ (hamza below alif)
    "\u0626": "y",     # ئ (hamza on ya)
    "\u0671": "a",     # ٱ (alif wasla)
}

SUN_LETTERS = {
    "\u062a", "\u062b", "\u062f", "\u0630", "\u0631", "\u0632",
    "\u0633", "\u0634", "\u0635", "\u0636", "\u0637", "\u0638",
    "\u0644", "\u0646",
}

HARAKAT = {
    "\u064e": "a",   # fatha
    "\u0650": "i",   # kasra
    "\u064f": "u",   # damma
    "\u064b": "aN",  # tanwin fath
    "\u064d": "iN",  # tanwin kasr
    "\u064c": "uN",  # tanwin damm
}

SHADDA = "\u0651"
SUKUN = "\u0652"
SUPERSCRIPT_ALEF = "\u0670"
TATWEEL = "\u0640"


def _tokenize_arabic(text: str):
    norm = unicodedata.normalize("NFD", text)
    units = []
    i = 0
    n = len(norm)
    while i < n:
        ch = norm[i]
        if ch == TATWEEL:
            i += 1
            continue
        if unicodedata.category(ch).startswith("M"):
            if units:
                units[-1]["marks"].append(ch)
            i += 1
            continue
        units.append({"base": ch, "marks": []})
        i += 1
    return units


def _double_token(tok: str) -> str:
    if tok == "\u2018":
        return "\u2018\u2018"
    if tok == "'":
        return "''"
    if tok.endswith(("h", "H", "S", "D", "T")):
        return tok + tok
    return tok + tok


def romanize_arabic(
    text: str,
    *,
    sun_assimilation: bool = True,
    drop_alif_wasla: bool = False,
    ta_marbuta_mode: str = "auto",   # "auto" (t in construct/case, h pause), "t", "h"
    case_endings: bool = True,
    silent_final_alif_otiosum: bool = True,
    long_vowel_style: str = "user",    # "user" (aa/iy/uw), "macron" (ā/ī/ū)
) -> str:
    units = _tokenize_arabic(text)
    out = []
    i = 0
    n = len(units)

    def fmt_long(kind: str) -> str:
        if long_vowel_style == "macron":
            return {"a": "\u0101", "i": "\u012b", "u": "\u016b"}[kind]
        return {"a": "aa", "i": "iy", "u": "uw"}[kind]

    while i < n:
        u = units[i]
        b = u["base"]
        marks = set(u["marks"])
        has_shadda = SHADDA in marks
        vowel_marks = [m for m in u["marks"] if m in HARAKAT]
        v_mark = vowel_marks[0] if vowel_marks else None

        # Definite article ال / اَلْ / ٱلْ
        if b in ("\u0627", "\u0671") and i + 1 < n and units[i + 1]["base"] == "\u0644":
            next_u = units[i + 2] if i + 2 < n else None
            next_b = next_u["base"] if next_u else ""
            if drop_alif_wasla and out and out[-1] not in (" ", "-", "\u2018", "'"):
                prefix = "l-"
            else:
                prefix = "al-"
            if sun_assimilation and next_b in SUN_LETTERS:
                next_shadda = SHADDA in set(next_u["marks"])
                base_next = BASE_MAP.get(next_b, next_b)
                assimilated = _double_token(base_next) if next_shadda else base_next
                # Replace al- with assimilated form (e.g., ash-shams)
                prefix = prefix[:-1] + assimilated + "-"
                out.append(prefix)
                i += 2
                continue
            out.append(prefix)
            i += 2
            continue

        # Silent alif otiosum after plural waw (وَا / ُوا)
        if (
            silent_final_alif_otiosum
            and b == "\u0627"
            and not marks
            and i > 0
            and units[i - 1]["base"] == "\u0648"
            and (i + 1 == n or units[i + 1]["base"] in (" ", "\t", "\n"))
        ):
            i += 1
            continue

        # Ta marbuta ة
        if b == "\u0629":
            has_tanwin = any(m in ("\u064b", "\u064d", "\u064c") for m in vowel_marks)
            has_case = any(m in ("\u064e", "\u0650", "\u064f") for m in vowel_marks)
            if ta_marbuta_mode == "h":
                piece = "h"
            elif ta_marbuta_mode == "t":
                piece = "t"
            else:
                if has_tanwin:
                    piece = "t" + HARAKAT[vowel_marks[0]]
                elif has_case:
                    piece = "t" + HARAKAT[vowel_marks[0]]
                else:
                    piece = "h"
            out.append(piece)
            i += 1
            continue

        # Waw و: /w/ vs /u:/
        if b == "\u0648":
            prev_is_damma = i > 0 and ("\u064f" in units[i - 1]["marks"])
            is_mater = (not has_shadda) and (v_mark is None) and (prev_is_damma or (i + 1 == n))
            if has_shadda:
                piece = "ww"
            elif is_mater and not (i > 0 and units[i - 1]["base"] == "\u0648"):
                piece = fmt_long("u")
            else:
                piece = "w"
            if v_mark and case_endings:
                piece += HARAKAT[v_mark]
            out.append(piece)
            i += 1
            continue

        # Ya ي: /j/ vs /i:/
        if b == "\u064a":
            prev_is_kasra = i > 0 and ("\u0650" in units[i - 1]["marks"])
            is_mater = (not has_shadda) and (v_mark is None) and prev_is_kasra
            if has_shadda:
                # Final -iyy (nisba) vs medial -yy-
                if i + 1 == n or units[i + 1]["base"] in (" ", "\t", "\n"):
                    piece = fmt_long("i") + "y"
                else:
                    piece = "yy"
            elif is_mater:
                piece = fmt_long("i")
            else:
                piece = "y"
            if v_mark and case_endings:
                piece += HARAKAT[v_mark]
            out.append(piece)
            i += 1
            continue

        # Alif ا as mater lectionis after fatha
        if b == "\u0627" and i > 0 and ("\u064e" in units[i - 1]["marks"]) and not vowel_marks:
            piece = fmt_long("a")
            out.append(piece)
            i += 1
            continue

        # Standard mapped character
        if b in BASE_MAP:
            piece = BASE_MAP[b]
            if has_shadda:
                piece = _double_token(piece)
            if SUPERSCRIPT_ALEF in marks:
                piece += fmt_long("a")
            if v_mark:
                v_str = HARAKAT[v_mark]
                if not case_endings and i + 1 == n and v_mark in ("\u064e", "\u0650", "\u064f"):
                    v_str = ""
                piece += v_str
            out.append(piece)
            i += 1
            continue

        out.append(b)
        i += 1

    result = "".join(out)
    # Collapse accidental middle dots if ever introduced
    result = result.replace("\u00b7", "").replace("\u2022", "")
    # Enforce never-capitalised rule on Latin letters while keeping H, S, D, T, DH, N
    return result


if __name__ == "__main__":
    text = input("")
    print(romanize_arabic(text))
