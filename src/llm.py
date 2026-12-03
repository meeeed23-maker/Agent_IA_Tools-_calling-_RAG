import os

from dotenv import load_dotenv
from google import genai
from google.genai import types

from tools import (
    calculer,
    CALCULATRICE,
    date_du_jour,
    DATE_DU_JOUR,
    convertir_unite,
    CONVERTIR_UNITE,
    get_weather,
    GET_WEATHER,
    taux_de_change,
    TAUX_DE_CHANGE,
)

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError(
        "La variable GEMINI_API_KEY est absente du fichier .env"
    )

client = genai.Client(api_key=api_key)

MODEL = "gemini-3.5-flash-lite"
SYSTEM_PROMPT = """
Tu es un assistant intelligent disposant de connaissances
documentaires et de plusieurs outils.

INSTRUCTIONS :
- Utilise prioritairement le contexte documentaire
  pour répondre aux questions portant sur les documents.
- Si le contexte ne contient pas la réponse,
  indique clairement cette limite.
- N'invente pas d'informations provenant des documents.
- Tu peux utiliser les outils disponibles lorsque
  la question nécessite un calcul, une date, une météo
  ou un taux de change.
- N'invente jamais le résultat d'un outil : attends toujours son observation.
- Distingue les informations issues des documents
  des informations obtenues par les outils.
"""

# ==================================================
# 4. REGISTRE DES OUTILS DISPONIBLES
# ==================================================

REGISTRE_OUTILS = {
        "calculer": calculer,
        "date_du_jour": date_du_jour,
        "convertir_unite": convertir_unite,
        "get_weather": get_weather,
        "taux_de_change": taux_de_change


}


def executer_outil(nom: str, args: dict):
    if nom not in REGISTRE_OUTILS:
        return {"erreur": f"Outil inconnu : {nom}"}

    try:
        resultat = REGISTRE_OUTILS[nom](**args)
        return {"resultat": resultat}
    except Exception as e:
        return {"erreur": str(e)}

# ==================================================
# UTILITAIRES TOOL CALLING (SECTION 3.3)
# ==================================================

def _demande_outil(reponse_modele: Any) -> bool:
    return bool(getattr(reponse_modele, "function_calls", None))


def _extraire_nom_outil(appel: Any) -> str:
    return str(getattr(appel, "name", ""))


def _extraire_arguments(appel: Any) -> dict[str, Any]:
    args = getattr(appel, "args", None)
    return dict(args) if args else {}


def _creer_message_resultat_outil(nom: str, resultat: dict[str, Any]) -> types.Part:
    return types.Part.from_function_response(
        name=nom,
        response=resultat,
    )


def _extraire_texte(reponse_modele: Any) -> str:
    texte = getattr(reponse_modele, "text", None)
    if isinstance(texte, str) and texte.strip():
        return texte.strip()

    morceaux = []
    for candidat in getattr(reponse_modele, "candidates", None) or []:
        contenu = getattr(candidat, "content", None)
        for partie in getattr(contenu, "parts", None) or []:
            texte_partie = getattr(partie, "text", None)
            if isinstance(texte_partie, str) and texte_partie.strip():
                morceaux.append(texte_partie.strip())

    return "\n".join(morceaux) if morceaux else "Aucune réponse textuelle."
# ==================================================
# 5. FONCTION DE COMMUNICATION AVEC GEMINI
# ==================================================

def repondre(question: str, max_tours: int = 5):
    # ----------------------------------------------
    # A. RECUPERATION DU CONTEXTE AVEC LE RAG
    # ----------------------------------------------
    # Si vous avez un fichier rag.py, décommentez l'import en haut (from rag import recuperer_contexte)
    # et remplacez la ligne ci-dessous par : contexte = recuperer_contexte(question)
    contexte = "Aucun contexte documentaire chargé pour le moment."

    # ----------------------------------------------
    # B. CONSTRUCTION DU PROMPT
    # ----------------------------------------------
    prompt = f"""
             CONTEXTE DOCUMENTAIRE :
             {contexte}

             QUESTION DE L'UTILISATEUR :
             {question}
             """

    # ----------------------------------------------
    # C. CONFIGURATION DES OUTILS
    # ----------------------------------------------
    config = types.GenerateContentConfig(
        system_instruction=SYSTEM_PROMPT,
        tools=[
            types.Tool(
                function_declarations=[
                    CALCULATRICE,
                    DATE_DU_JOUR,
                    CONVERTIR_UNITE,
                    GET_WEATHER,
                    TAUX_DE_CHANGE,
                ]
            )
        ],
        automatic_function_calling=types.AutomaticFunctionCallingConfig(
            disable=True
        )
    )

    # ----------------------------------------------
    # D. CREATION DE LA CONVERSATION
    # ----------------------------------------------
    chat = client.chats.create(
        model=MODEL,
        config=config
    )

    # Envoi du prompt contenant le contexte RAG
    response = chat.send_message(prompt)

    # ----------------------------------------------
    # E. BOUCLE TOOL CALLING
    # ----------------------------------------------
    for tour in range(max_tours):
            if not _demande_outil(response):
                return _extraire_texte(response)

            print(f"\n--- Tour {tour + 1}/{max_tours} ---")
            tool_responses = []

            for call in response.function_calls:
                nom = _extraire_nom_outil(call)
                args = _extraire_arguments(call)
                print(f"Outil demandé : {nom}")
                print(f"Arguments : {args}")

                resultat = executer_outil(nom, args)
                print(f"Résultat outil : {resultat}")

                tool_responses.append(_creer_message_resultat_outil(nom, resultat))

            response = chat.send_message(tool_responses)