"""Nettoyage des textes.

Ce code est identique à la fonction clean() du notebook d'entraînement (cellules 17-18).
Si on le change, il faut réentraîner le modèle.
"""
import re
import unicodedata

_URL = re.compile(r"https?://\S+")


def clean_text(text) -> str:
    """Minuscules, sans URL ni ponctuation, apostrophes séparées du mot suivant.

    Exemple : "Ma carte est BLOQUÉE !!" -> "ma carte est bloquée"
              "Comment ouvrir l'application ?" -> "comment ouvrir l' application"
    """
    text = unicodedata.normalize("NFKC", str(text)).lower()
    text = _URL.sub(" ", text)
    text = re.sub(r"[\u2019']", "' ", text)
    text = re.sub(r"[^\w\s']", " ", text)
    return re.sub(r"\s+", " ", text).strip()
