import re
import unicodedata

_LIGATURES = str.maketrans({"ﬁ":"fi", "ﬂ":"fl", "ﬀ":"ff", "ﬃ":"ffi", "ﬄ":"ffl", "ﬅ":"st", "ﬆ":"st"})

def normalize(value: str) -> str:
    value = unicodedata.normalize("NFC", value or "").translate(_LIGATURES)
    value = re.sub(r"(?<=\w)-\s*\n\s*(?=\w)", "", value)
    value = re.sub(r"[\r\n\t\f\v]+", " ", value)
    return re.sub(r"\s+", " ", value).strip()
