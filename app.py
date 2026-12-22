"""Interface Streamlit du chatbot d'assistance bancaire (simulation pédagogique)."""
import json
from pathlib import Path

import pandas as pd
import streamlit as st

from chatbot import Chatbot

BASE_DIR = Path(__file__).resolve().parent
MODELS_DIR = BASE_DIR / "models"

st.set_page_config(page_title="BankBot - Assistant bancaire", page_icon="🏦", layout="wide")

# ---------------------------------------------------------------- données de l'interface
SUGGESTIONS = {
    "Comptes": ["Comment ouvrir un compte ?", "Quels sont les types de comptes ?",
                "Comment fermer mon compte ?"],
    "Cartes": ["Comment bloquer ma carte ?", "Quelle est la différence entre Visa et Mastercard ?",
               "Le distributeur a avalé ma carte"],
    "Virements": ["Comment faire un virement ?", "Je veux annuler mon virement"],
    "Dépôts et retraits": ["Comment déposer de l'argent ?", "Quel est le plafond de retrait ?"],
    "Frais": ["Quels sont les frais bancaires ?", "Combien coûte ma carte par an ?"],
    "Crédits": ["Comment demander un prêt ?", "Comment faire un prêt immobilier ?"],
    "Agences et contact": ["Où trouver une agence ?", "Je veux parler à un conseiller"],
}
ACCUEIL_QUESTIONS = ["Comment ouvrir un compte ?", "Comment bloquer ma carte ?",
                     "Comment faire un virement ?", "Quels sont les frais bancaires ?",
                     "Où trouver une agence ?", "Quels sont les types de comptes ?"]
MESSAGE_ACCUEIL = ("Bonjour, je suis BankBot, un assistant bancaire de démonstration. "
                   "Posez-moi une question sur les comptes, les cartes, les virements, "
                   "les dépôts et retraits, les frais, les crédits ou les agences.")

LOGO_SVG = """
<svg width="44" height="44" viewBox="0 0 64 64" xmlns="http://www.w3.org/2000/svg">
  <rect width="64" height="64" rx="14" fill="#1E63D6"/>
  <path d="M32 12 L52 24 H12 Z" fill="#FFFFFF"/>
  <rect x="16" y="27" width="6" height="18" fill="#FFFFFF"/>
  <rect x="29" y="27" width="6" height="18" fill="#FFFFFF"/>
  <rect x="42" y="27" width="6" height="18" fill="#FFFFFF"/>
  <rect x="12" y="48" width="40" height="5" rx="2" fill="#FFFFFF"/>
</svg>"""

CSS = """
<style>
:root { --bleu:#0B3D91; --bleu-clair:#1E63D6; --gris:#F3F5F9; --gris-texte:#5B6475; }
.block-container { padding-top: 2rem; max-width: 1100px; }
.hero { background: linear-gradient(135deg, #0B3D91, #1E63D6); color: #fff;
        padding: 1.6rem 1.8rem; border-radius: 16px; margin-bottom: 1.2rem; }
.hero h1 { color:#fff; margin:0; font-size: 1.9rem; }
.hero p { margin:.4rem 0 0 0; color:#E6EEFF; }
.entete { display:flex; align-items:center; gap:.8rem; margin-bottom:.6rem; }
.carte { background: var(--gris); border-radius: 14px; padding: 1rem 1.2rem; height: 100%;
         border: 1px solid #E1E6EF; }
.carte h4 { color: var(--bleu); margin: 0 0 .4rem 0; }
.carte p { color: var(--gris-texte); margin: 0; font-size: .95rem; }
[data-testid="stChatMessage"] { border-radius: 14px; border: 1px solid #E1E6EF; }
[data-testid="stSidebar"] { background: var(--gris); }
.stButton > button { border-radius: 10px; border: 1px solid #C9D3E6; }
.stButton > button:hover { border-color: var(--bleu-clair); color: var(--bleu-clair); }
@media (max-width: 640px) {
  .hero { padding: 1.1rem; } .hero h1 { font-size: 1.4rem; }
}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)


# ---------------------------------------------------------------- état de la session
def nouvelle_conversation():
    return [{"role": "assistant", "content": MESSAGE_ACCUEIL}]


if "messages" not in st.session_state:
    st.session_state.messages = nouvelle_conversation()
if "archives" not in st.session_state:
    st.session_state.archives = []
if "pending" not in st.session_state:
    st.session_state.pending = None
if "page" not in st.session_state:
    st.session_state.page = "Accueil"


def poser_question(question: str):
    """Appelée par un bouton de suggestion : prépare la question et ouvre la discussion."""
    st.session_state.pending = question
    st.session_state.page = "Discussion"


def recommencer():
    """Archive la conversation en cours (si elle contient des questions) et repart de zéro."""
    questions = [m["content"] for m in st.session_state.messages if m["role"] == "user"]
    if questions:
        st.session_state.archives.append(questions)
    st.session_state.messages = nouvelle_conversation()
    st.session_state.pending = None


@st.cache_resource(show_spinner="Chargement du modèle…")
def charger_chatbot():
    return Chatbot()


# ---------------------------------------------------------------- barre latérale
with st.sidebar:
    st.markdown(f'<div class="entete">{LOGO_SVG}<b style="font-size:1.2rem;color:#0B3D91">BankBot</b></div>',
                unsafe_allow_html=True)
    st.radio("Navigation", ["Accueil", "Discussion", "Modèle IA"], key="page")
    st.button("🔄 Recommencer la conversation", on_click=recommencer, use_container_width=True)

    st.subheader("Catégories")
    for categorie, questions in SUGGESTIONS.items():
        with st.expander(categorie):
            for i, q in enumerate(questions):
                st.button(q, key=f"side_{categorie}_{i}", on_click=poser_question,
                          args=(q,), use_container_width=True)

    with st.expander("Historique des conversations"):
        if not st.session_state.archives:
            st.caption("Aucune conversation archivée.")
        for n, questions in enumerate(st.session_state.archives, start=1):
            st.markdown(f"**Conversation {n}**")
            for q in questions:
                st.caption(f"• {q}")

    st.caption("Simulation pédagogique : aucune donnée réelle n'est demandée ni utilisée.")


# ---------------------------------------------------------------- pages
def page_accueil():
    st.markdown(f"""
    <div class="hero">
      <div class="entete">{LOGO_SVG}<h1>BankBot, votre assistant bancaire</h1></div>
      <p>Posez vos questions sur les comptes, les cartes, les virements, les frais et les agences.
      Un modèle d'intelligence artificielle (DistilCamemBERT) reconnaît votre intention et vous répond en français.</p>
    </div>""", unsafe_allow_html=True)

    colonnes = st.columns(3)
    cartes = [("Comprendre", "Le modèle lit votre question et détecte ce que vous voulez faire."),
              ("Répondre", "Une réponse claire en français est affichée pour l'intention détectée."),
              ("Rester prudent", "Si le modèle n'est pas sûr, il le dit au lieu d'inventer une réponse.")]
    for col, (titre, texte) in zip(colonnes, cartes):
        col.markdown(f'<div class="carte"><h4>{titre}</h4><p>{texte}</p></div>', unsafe_allow_html=True)

    st.subheader("Questions fréquentes")
    cols = st.columns(2)
    for i, q in enumerate(ACCUEIL_QUESTIONS):
        cols[i % 2].button(q, key=f"home_{i}", on_click=poser_question, args=(q,),
                           use_container_width=True)
    st.info("Ceci est une simulation pédagogique. Ne saisissez jamais de mot de passe, de code PIN "
            "ou de numéro de carte : le chatbot n'en a pas besoin et n'effectue aucune opération réelle.")


def page_discussion():
    try:
        bot = charger_chatbot()
    except Exception as erreur:  # modèle absent, TensorFlow absent, etc.
        st.error("Le modèle n'a pas pu être chargé.")
        st.code(str(erreur))
        st.stop()

    question = st.chat_input("Posez votre question bancaire…")
    if st.session_state.pending:
        question, st.session_state.pending = st.session_state.pending, None

    if question:
        st.session_state.messages.append({"role": "user", "content": question})
        resultat = bot.answer(question)
        if resultat["known"]:
            meta = f"Intention détectée : {resultat['intent']} · confiance {resultat['confidence']:.0%}"
        else:
            meta = f"Confiance insuffisante ou hors sujet ({resultat['confidence']:.0%})"
        st.session_state.messages.append(
            {"role": "assistant", "content": resultat["text"], "meta": meta})

    for message in st.session_state.messages:
        with st.chat_message(message["role"], avatar="🧑" if message["role"] == "user" else "🏦"):
            st.markdown(message["content"])
            if message.get("meta"):
                st.caption(message["meta"])


def page_modele():
    st.title("Le modèle d'intelligence artificielle")
    st.write("Les chiffres ci-dessous sont lus dans les fichiers produits par le notebook "
             "d'entraînement. Rien n'est écrit à la main.")

    config_path = MODELS_DIR / "config.json"
    if config_path.exists():
        config = json.loads(config_path.read_text(encoding="utf-8"))
        st.subheader("Description")
        st.table(pd.DataFrame({"Paramètre": list(config.keys()),
                               "Valeur": [str(v) for v in config.values()]}))
    else:
        st.warning("models/config.json est absent : lancez le notebook d'entraînement.")

    metrics_path = MODELS_DIR / "metrics.json"
    if metrics_path.exists():
        metrics = json.loads(metrics_path.read_text(encoding="utf-8"))
        st.subheader("Performances")
        noms = {"validation": "Validation", "test": "Test", "test_manuel": "Test manuel (160 phrases)"}
        lignes = []
        for cle, titre in noms.items():
            m = metrics.get(cle)
            if isinstance(m, dict):
                lignes.append({"Jeu": titre, "Phrases": m.get("n"),
                               "Exactitude": f"{m['accuracy']:.1%}",
                               "Précision (macro)": f"{m['precision_macro']:.1%}",
                               "Rappel (macro)": f"{m['recall_macro']:.1%}",
                               "F1 (macro)": f"{m['f1_macro']:.1%}"})
        if lignes:
            st.table(pd.DataFrame(lignes))
        st.caption("Les jeux de validation et de test viennent du même jeu de données généré "
                   "(phrases très proches). Le test manuel, écrit à la main, est la mesure la plus réaliste.")
    else:
        st.warning("models/metrics.json est absent : lancez le notebook d'entraînement.")

    for fichier, titre in [("training_curves.png", "Courbes d'entraînement"),
                           ("confusion_matrix.png", "Matrice de confusion")]:
        chemin = MODELS_DIR / fichier
        if chemin.exists():
            st.subheader(titre)
            st.image(str(chemin), use_container_width=True)


PAGES = {"Accueil": page_accueil, "Discussion": page_discussion, "Modèle IA": page_modele}
PAGES[st.session_state.page]()
