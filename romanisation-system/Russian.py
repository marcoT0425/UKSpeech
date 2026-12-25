import re
import unicodedata

# Russian romanisation system:
# - Middle dot (•) resolves non-digraphs (тс -> t•s), y• before а/у/э, •e after non-й consonants, and ambiguities
# - Acute accent (á, é, í, ó, ú, ʏ́, ë́) marks manual stress (NFC/NFD normalized)
# - Base map:
#   А/а: a, Б/б: b, В/в: v, Г/г: g, Д/д: d, Е/е: e OR ye, Ё/ё: yë, Ж/ж: zh, З/з: z, И/и: i, Й/й: y,
#   К/к: k, Л/л: l, М/м: m, Н/н: n, О/о: o, П/п: p, Р/р: r, С/с: s, Т/т: t, У/у: u, Ф/ф: f, Х/х: kh,
#   Ц/ц: ts, Ч/ч: ch, Ш/ш: sh, Щ/щ: shh, Ъ/ъ: ", Ы/ы: ʏ, Ь/ь: ', Э/э: ᴇ, Ю/ю: yu, Я/я: ya

BASE_MAP = {
    "а": "a", "б": "b", "в": "v", "г": "g", "д": "d", "е": "e", "ё": "yë",
    "ж": "zh", "з": "z", "и": "i", "й": "y", "к": "k", "л": "l", "м": "m",
    "н": "n", "о": "o", "п": "p", "р": "r", "с": "s", "т": "t", "у": "u",
    "ф": "f", "х": "kh", "ц": "ts", "ч": "ch", "ш": "sh", "щ": "shh",
    "ъ": '"', "ы": "ʏ", "ь": "'", "э": "ᴇ", "ю": "yu", "я": "ya",
}

VOWELS_CYR = set("аеёиоуыэюя")
IOTATED_CYR = {"е": "ye", "ё": "yë", "ю": "yu", "я": "ya"}
DIGRAPH_CONSONANTS = {"ж": "zh", "к": "kh", "ц": "ts", "ч": "ch", "ш": "sh", "щ": "shh"}
COMBINING_ACUTE = "\u0301"


def _apply_acute(text: str) -> str:
    if not text:
        return text
    if text.startswith("y") and len(text) > 1:
        return "y" + unicodedata.normalize("NFC", text[1] + COMBINING_ACUTE) + text[2:]
    return unicodedata.normalize("NFC", text[0] + COMBINING_ACUTE) + text[1:]


def _match_case(src: str, out: str) -> str:
    if src.isupper():
        return out.upper()
    if src and src[0].isupper():
        return out[0].upper() + out[1:]
    return out


def romanize_russian(raw: str) -> str:
    # Preserve manual acute accents on Cyrillic vowels (including ё + acute)
    decomposed = unicodedata.normalize("NFD", raw)
    tokens = []
    i = 0
    while i < len(decomposed):
        ch = decomposed[i]
        stressed = False
        if i + 1 < len(decomposed) and decomposed[i + 1] == COMBINING_ACUTE:
            stressed = True
            i += 1
        tokens.append((ch, stressed))
        i += 1

    result = []
    n = len(tokens)

    for idx, (ch, stressed) in enumerate(tokens):
        low = ch.lower()
        prev_ch, _ = tokens[idx - 1] if idx > 0 else ("", False)
        next_ch, _ = tokens[idx + 1] if idx + 1 < n else ("", False)
        prev_low = prev_ch.lower()
        next_low = next_ch.lower()

        prev_is_cyr_cons = prev_low.isalpha() and prev_low not in VOWELS_CYR and prev_low != "й"
        prev_is_word_start = not prev_ch.isalpha()
        prev_is_vowel = prev_low in VOWELS_CYR
        prev_is_iot_trigger = prev_is_word_start or prev_is_vowel or prev_low in {"й", "ъ", "ь"}

        if low not in BASE_MAP:
            out = ch + (COMBINING_ACUTE if stressed else "")
            result.append(unicodedata.normalize("NFC", out))
            continue

        # 1. Non-digraphs: т + с -> t•s (and other ambiguous consonant pairs)
        if low == "т" and next_low == "с":
            result.append(_match_case(ch, "t•"))
            continue

        # Ambiguous consonant-digraph boundaries (e.g., з + ж, с + х, т + ш, д + ж)
        if low == "з" and next_low == "ж":
            result.append(_match_case(ch, "z•"))
            continue
        if low == "с" and next_low == "х":
            result.append(_match_case(ch, "s•"))
            continue
        if low == "н" and next_low == "г":
            result.append(_match_case(ch, "n•"))
            continue

        # 2. й before а, у, э -> y•
        if low == "й":
            if next_low in {"а", "у", "э"}:
                result.append(_match_case(ch, "y•"))
            else:
                result.append(_match_case(ch, "y"))
            continue

        # 3. е / ё / ю / я
        if low in IOTATED_CYR:
            if low == "е":
                if prev_is_iot_trigger:
                    base = "ye"
                elif prev_low == "ъ" or prev_low == "ь":
                    base = "ye"
                elif prev_is_cyr_cons:
                    base = "•e"
                else:
                    base = "e"
            elif low == "ё":
                base = "yë" if prev_is_iot_trigger else "ë"
            else:
                base = IOTATED_CYR[low]

            # Ambiguous vowel hiatus after vowel (e.g., ао, оа, ии)
            if prev_is_vowel and low not in {"е", "ё", "ю", "я"}:
                base = "•" + base

            out = _apply_acute(base) if stressed else base
            result.append(_match_case(ch, out))
            continue

        # 4. Non-iotated vowels + hiatus/ambiguity dot
        if low in VOWELS_CYR:
            base = BASE_MAP[low]
            prefix_dot = "•" if (prev_is_vowel and low == prev_low) else ""
            out = prefix_dot + (_apply_acute(base) if stressed else base)
            result.append(_match_case(ch, out))
            continue

        # 5. Standard consonants (with ambiguity dot if followed by same-onset digraph)
        base = BASE_MAP[low]
        if low in {"с", "з", "к", "д", "т"} and next_low in DIGRAPH_CONSONANTS:
            dg = DIGRAPH_CONSONANTS[next_low]
            if base.endswith(dg[0]):
                base = base + "•"
        result.append(_match_case(ch, base))

    text = "".join(result)
    # Clean accidental double dots or post-sign dots
    text = re.sub(r"•{2,}", "•", text)
    text = re.sub(r"(['\"])•", r"\1", text)
    return text


user_input = input[""]
print(romanize_russian(user_input))
