
![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![Gemini](https://img.shields.io/badge/LLM-Gemini-orange)

[![Python CI - Tests de l'Agent IA](https://github.com/meeeed23-maker/Agent_IA_Tools-_calling-_RAG/actions/workflows/ci.yml/badge.svg)](https://github.com/meeeed23-maker/Agent_IA_Tools-_calling-_RAG/actions/workflows/ci.yml)




## 📝 Description

**TP_Assistant** est un agent conversationnel intelligent basé sur le principe **ReAct** (Reasoning and Acting). Il est capable de comprendre une question en langage naturel et de choisir dynamiquement la meilleure stratégie pour y répondre :
1. **Réponse directe** via le LLM (Gemini).
2. **Appel d'outils (Tool Calling)** : calculatrice sécurisée, météo, taux de change, conversion d'unités.
3. **Recherche documentaire (RAG)** : analyse de documents PDF locaux via des embeddings vectoriels.

## 🏗️ Architecture

Le projet respecte une séparation stricte des responsabilités (Clean Architecture).

```text
TP_Assistant/
│
├── data/                           # Base de connaissances (PDF, TXT)
├── eval/                           # Jeu de questions pour tester l'agent
│
├── src/                            # Code source principal
│   ├── agent.py                    # Orchestrateur principal (Boucle ReAct)
│   ├── llm.py                      # Configuration de l'API Gemini
│   ├── tools.py                    # Schémas et fonctions des outils
│   ├── api_clients.py              # Clients API externes (Météo, Change)
│   ├── rag.py                      # Extraction et découpage des documents
│   ├── indexation.py               # Embeddings et stockage vectoriel
│   ├── retrieval.py                # Recherche des passages pertinents
│   └── main.py                     # Point d'entrée CLI (Interface terminal)
│
├── test/                           # Tests unitaires (pytest)
├── .github/workflows/ci.yml        # Pipeline d'Intégration Continue
├── requirements.txt                # Dépendances Python
└── README.md
```
⚙️ Fonctionnalités Clés
1. La boucle ReAct (Orchestration)
   L'agent ne se contente pas de générer du texte. Il réfléchit :

Thought : Analyse la question de l'utilisateur.

Action : Choisit l'outil approprié (ex: rechercher_documents).

Observation : Reçoit le résultat de l'outil.

Final Answer : Formule une réponse basée sur les faits observés (sans hallucination).

2. Sécurité et Robustesse
   Calculatrice sécurisée : Utilisation du module ast au lieu de eval() pour empêcher l'injection de code malveillant.

Validation stricte : Les données entrantes sont validées par Pydantic avant d'être envoyées aux outils.

Gestion des erreurs : Les appels API (Open-Meteo, Frankfurter) intègrent un mécanisme de retry via tenacity en cas de coupure réseau.

3. Système RAG (Retrieval-Augmented Generation)
   Extraction de texte depuis des PDF (pypdf).

Découpage intelligent en chunks (taille 800, chevauchement 150).

Vectorisation avec le modèle multilingue paraphrase-multilingual-MiniLM-L12-v2.

Recherche par similarité cosinus pour trouver les passages les plus pertinents.

🚀 Installation et Utilisation:
Prérequis
Python 3.10 ou supérieur.

Une clé API Gemini (Google AI Studio).

1. Cloner le projet
   bash
   git clone https://github.com/meeeed23-maker/Cr-ation-d-un-Agent-IA-avec-Tools-calling-et-RAG.git
   cd TP_Assistant
2. Créer l'environnement virtuel
   bash
   python -m venv .venv
# Sur Windows :
.venv\Scripts\activate
# Sur Mac/Linux :
source .venv/bin/activate
3. Installer les dépendances
   bash
   pip install -r requirements.txt
4. Configurer les variables d'environnement
   Créez un fichier .env à la racine et ajoutez votre clé :

env
GEMINI_API_KEY=votre_cle_api_ici
5. Lancer l'application
   bash
   python src/main.py
   🧪 Tests et CI/CD
   Le projet intègre un pipeline GitHub Actions (.github/workflows/ci.yml) qui s'exécute à chaque push. Il vérifie automatiquement que les outils et le système RAG fonctionnent correctement via pytest.

Pour lancer les tests manuellement :

bash
pytest test/ -v
💡 Exemples de requêtes
Une fois l'application lancée, vous pouvez tester :

Calcul : Combien font (17.5 * 42) + 3**4 ?

Météo : Quel temps fait-il à Casablanca ?

Change : Convertis 500 EUR en USD.

RAG : D'après les documents, qu'est-ce que le blanchiment d'argent ?

Sécurité (test) : Calcule __import__('os').system('dir') (L'agent doit refuser).
