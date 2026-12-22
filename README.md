# BankBot – Chatbot d'assistance bancaire

## 1. Présentation du projet

BankBot est un chatbot d'assistance bancaire développé dans le cadre du mini-projet d'Intelligence Artificielle Avancée (IDD S3).

Il utilise un modèle **DistilCamemBERT** fine-tuné pour identifier l'intention de l'utilisateur à partir d'une question en français et fournir une réponse adaptée.

L'application est développée avec Streamlit. Il s'agit d'une simulation pédagogique qui ne donne pas accès à de véritables comptes bancaires.

## 2. Technologies utilisées

- Python
- PyTorch
- Transformers (Hugging Face)
- DistilCamemBERT
- Streamlit
- Pandas
- Scikit-learn

## 3. Structure du projet

```text
chatbot_bancaire/
│
├── app.py
├── chatbot.py
├── preprocessing.py
├── requirements.txt
├── README.md
│
├── data/
│   ├── responses_fr.json
│   ├── dataset_fr.csv
│   ├── test_manuel.csv
│   ├── phrases_supplementaires.csv
│   └── phrases_politesse.csv
│
├── models/
│   ├── config.json
│   ├── labels.json
│   ├── metrics.json
│   ├── training_curves.png
│   └── confusion_matrix.png
│
└── notebooks/
    └── chatbot_bancaire.ipynb
```

## 4. Dataset et préparation des données

Le dataset d'origine utilisé est **Bitext Retail Banking**, disponible sur Hugging Face :

https://huggingface.co/datasets/bitext/Bitext-retail-banking-llm-chatbot-training-dataset

Licence : CDLA-Sharing 1.0.

Les données d'origine sont en anglais et synthétiques. Elles ont été adaptées au français selon les étapes suivantes :

- Traduction automatique avec le modèle Helsinki-NLP/opus-mt-en-fr.
- Correction des erreurs de traduction et adaptation du vocabulaire bancaire.
- Sélection et organisation des phrases par intention.

Le projet contient également des phrases supplémentaires et des phrases de politesse pour enrichir les données d'entraînement.

Les fichiers de données sont organisés dans le dossier `data/` :

- `dataset_fr.csv` : dataset d'entraînement en français.
- `test_manuel.csv` : questions destinées aux tests manuels.
- `phrases_supplementaires.csv` : phrases ajoutées à l'entraînement.
- `phrases_politesse.csv` : expressions de politesse.
- `responses_fr.json` : réponses associées aux intentions.

Les données dérivées du dataset original respectent les conditions de partage de sa licence.

## 5. Entraînement du modèle

Le modèle utilisé est **DistilCamemBERT**, adapté à la classification des intentions en français.

Le processus d'entraînement est réalisé dans Google Colab et documenté dans :

`notebooks/chatbot_bancaire.ipynb`

Le modèle apprend à associer chaque question à une intention bancaire, comme la consultation des opérations, l'activation d'une carte ou la réalisation d'un virement.

## 6. Modèle Hugging Face

Le modèle fine-tuné est hébergé sur Hugging Face Hub :

https://huggingface.co/Rihaab/chatbot-bancaire-distilcamembert

Cette solution permet de récupérer le modèle sans intégrer les fichiers volumineux directement dans le dépôt GitHub.

## 7. Évaluation

Les résultats de l'entraînement sont documentés dans le dossier `models/`.

- `metrics.json` : mesures d'évaluation.
- `training_curves.png` : courbes d'entraînement.
- `confusion_matrix.png` : matrice de confusion.

Le fichier `test_manuel.csv` permet également de tester les réponses du chatbot avec des questions en français.

## 8. Installation et lancement

Installer les dépendances :

```bash
pip install -r requirements.txt
```

Lancer l'application :

```bash
streamlit run app.py
```

L'application sera accessible à l'adresse :

text
http://localhost:8501

## 9. Limites du projet

BankBot est une simulation pédagogique. Il ne consulte pas les données bancaires réelles, ne réalise pas de transactions et ne demande aucune information bancaire confidentielle.

Les réponses sont générées à partir des intentions reconnues par le modèle et des réponses prédéfinies dans `responses_fr.json`.