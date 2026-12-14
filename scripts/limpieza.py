import html
import re

import nltk
from nltk.corpus import stopwords

try:
    STOP_ES = set(stopwords.words("spanish"))
except LookupError:
    nltk.download("stopwords")
    STOP_ES = set(stopwords.words("spanish"))

EXTRA = {"buen", "dia", "buenos", "dias", "buenas", "tardes", "noches",
         "saludos", "cordial", "cordiales", "atte", "atentamente", "fw", "rv"}
STOP = STOP_ES | EXTRA


def limpiar_texto_v2(texto):
    if not isinstance(texto, str):
        return ""
    t = html.unescape(texto)
    t = re.sub(r"<[^>]+>", " ", t)
    t = t.lower()
    t = re.sub(r"http\S+|www\.\S+", " ", t)
    t = re.sub(r"\S+@\S+", " ", t)
    t = re.sub(r"[^a-z0-9áéíóúñü\s]", " ", t)
    tokens = [w for w in t.split() if w not in STOP and len(w) > 1]
    return " ".join(tokens)