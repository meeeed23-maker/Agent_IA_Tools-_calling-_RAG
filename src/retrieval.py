
from google.genai import types

from rag import preparer_chunks
from indexation import Index


# ==========================================
# 1. INITIALISATION DU RAG
# ==========================================

_index = None


def initialiser_index():

    global _index

    if _index is not None:
        return _index

    chunks = preparer_chunks(
        dossier="data",
        taille=800,
        chevauchement=150
    )

    _index = Index()
    _index.ajouter(chunks)

    print(
        f"RAG initialisé : {len(chunks)} chunks indexés."
    )

    return _index


# ==========================================
# 2. RECHERCHE DOCUMENTAIRE
# ==========================================

def rechercher_documents(question: str, k = 4):

    index = initialiser_index()

    resultats = index.chercher(
        question,
        k=k
    )

    if not resultats:

        return {
            "message": "Aucun passage documentaire disponible.",
            "resultats": []
        }

    passages = []

    for r in resultats:

        passages.append({
            "source": r["source"],
            "page": r["page"],
            "texte": r["texte"],
            "score": r["score"]
        })

    return {
        "nombre_resultats": len(passages),
        "resultats": passages
    }


# ==========================================
# 3. DECLARATION DU RAG COMME OUTIL
# ==========================================

RECHERCHER_DOCUMENTS = types.FunctionDeclaration(

    name="rechercher_documents",

    description=(
        "Recherche des informations dans les documents "
        "PDF, TXT et Markdown fournis à l'agent. "
        "Utiliser cet outil lorsque la question porte "
        "sur le contenu de ces documents ou nécessite "
        "une information qui doit être vérifiée dans "
        "la documentation disponible. "
        "Ne pas utiliser cet outil pour les calculs, "
        "la météo ou les conversions."
    ),

    parameters=types.Schema(

        type=types.Type.OBJECT,

        properties={

            "question": types.Schema(
                type=types.Type.STRING,
                description=(
                    "Question précise à rechercher "
                    "dans les documents."
                )
            )

        },

        required=["question"]
    )
)

