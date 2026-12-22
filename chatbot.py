"""Chatbot : charge DistilCamemBERT (fine-tuné), prédit l'intention, renvoie la réponse.

Où est le modèle ? (dans cet ordre)
  1. variable d'environnement / secret Streamlit  CHATBOT_MODEL_ID  (dépôt Hugging Face ou dossier)
  2. dossier local  models/distilcamembert_intents_v3
  3. dépôt Hugging Face par défaut  MODELE_HF_PAR_DEFAUT  (à renseigner après l'envoi du modèle)
Fichier fourni :
    data/responses_fr.json   réponse en français pour chaque intention
"""
import json
import os
from pathlib import Path

from preprocessing import clean_text

BASE_DIR = Path(__file__).resolve().parent
DOSSIER_LOCAL = BASE_DIR / "models" / "distilcamembert_intents_v3"
RESPONSES_PATH = BASE_DIR / "data" / "responses_fr.json"

MODELE_HF_PAR_DEFAUT = "VOTRE_COMPTE/chatbot-bancaire-distilcamembert"  # <- à remplacer
SEUIL_CONFIANCE = 0.70  # en dessous, le chatbot dit qu'il n'est pas sûr (choisi sur le test manuel)
MAX_LEN = 48


def _source_modele() -> str:
    voulu = os.environ.get("CHATBOT_MODEL_ID")
    if not voulu:
        try:  # secret Streamlit Cloud, si défini
            import streamlit as st
            voulu = st.secrets.get("CHATBOT_MODEL_ID")
        except Exception:
            voulu = None
    if voulu:
        return str(voulu)
    if DOSSIER_LOCAL.exists():
        return str(DOSSIER_LOCAL)
    return MODELE_HF_PAR_DEFAUT


class Chatbot:
    def __init__(self, seuil: float = SEUIL_CONFIANCE):
        if not RESPONSES_PATH.exists():
            raise FileNotFoundError("Fichier manquant : data/responses_fr.json")
        source = _source_modele()
        if source.startswith("VOTRE_COMPTE"):
            raise FileNotFoundError(
                "Modèle introuvable. Copiez le dossier models/distilcamembert_intents_v3 depuis "
                "Google Drive, ou renseignez MODELE_HF_PAR_DEFAUT dans chatbot.py."
            )
        # imports tardifs : l'application démarre même sans modèle
        import torch
        from transformers import AutoModelForSequenceClassification, AutoTokenizer

        self._torch = torch
        self.tokenizer = AutoTokenizer.from_pretrained(source)
        self.model = AutoModelForSequenceClassification.from_pretrained(source)
        self.model.eval()
        # intentions lues dans le modèle lui-même (ordre garanti)
        self.labels = [self.model.config.id2label[i] for i in range(self.model.config.num_labels)]
        self.responses = json.loads(RESPONSES_PATH.read_text(encoding="utf-8"))
        self.seuil = seuil

        manquantes = [i for i in self.labels if i not in self.responses]
        if manquantes:
            raise ValueError(f"Intentions sans réponse dans responses_fr.json : {manquantes}")

    def predict(self, question: str):
        """Renvoie (intention, confiance entre 0 et 1)."""
        lot = self.tokenizer([clean_text(question)], truncation=True, max_length=MAX_LEN,
                             return_tensors="pt")
        with self._torch.no_grad():
            probas = self._torch.softmax(self.model(**lot).logits, dim=-1)[0]
        i = int(probas.argmax())
        return self.labels[i], float(probas[i])

    def answer(self, question: str) -> dict:
        """Renvoie un dictionnaire : intent, confidence, known, text."""
        question = (question or "").strip()
        if not question:
            return {"intent": None, "confidence": 0.0, "known": False,
                    "text": self.responses["_fallback"]}

        intent, confidence = self.predict(question)
        if intent == "hors_sujet" or confidence < self.seuil:
            texte = self.responses["hors_sujet"]["reponse"] if intent == "hors_sujet" \
                else self.responses["_fallback"]
            return {"intent": intent, "confidence": confidence, "known": False, "text": texte}

        return {"intent": intent, "confidence": confidence, "known": True,
                "text": self.responses[intent]["reponse"]}
