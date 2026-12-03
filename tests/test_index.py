
from pathlib import Path
import sys

SRC_DIR = str(Path(__file__).resolve().parents[1] / "src")
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

from rag import preparer_chunks
from indexation import Index

# ETAPE 1 : Préparer les chunks
chunks = preparer_chunks(
    dossier="data",
    taille=800,
    chevauchement=150
)

print("Nombre de chunks :", len(chunks))


# ETAPE 2 : Créer l'index
index = Index()

# ETAPE 3 : Transformer les chunks en embeddings
index.ajouter(chunks)

print("Indexation terminée !")


# ETAPE 4 : Poser une question
question = "Qu'est-ce que l'intelligence artificielle ?"

resultats = index.chercher(question, k=4)


# ETAPE 5 : Afficher les résultats
print("\nRésultats de la recherche :")

for i, resultat in enumerate(resultats, 1):

    print(f"\nRésultat {i}")
    print("Source :", resultat["source"])
    print("Page :", resultat["page"])
    print("Score :", round(resultat["score"], 4))
    print("Texte :", resultat["texte"])

