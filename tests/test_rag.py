
from pathlib import Path
import sys

SRC_DIR = str(Path(__file__).resolve().parents[1] / "src")
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

from rag import charger_documents, preparer_chunks
from indexation import Index

# 1. Vérifier le dossier
dossier = Path("data")

print("Dossier existe :", dossier.exists())

if not dossier.exists():
    raise FileNotFoundError("Le dossier data est introuvable.")

# 2. Vérifier les fichiers détectés
print("\nFichiers détectés :")

for f in dossier.glob("*"):
    print(f.name)

# 3. Charger les documents
docs = charger_documents(str(dossier))

print("\nNombre de documents/pages chargés :", len(docs))

for doc in docs:
    print("\nSource :", doc["source"])
    print("Page :", doc["page"])
    print("Nombre de caractères :", len(doc["texte"]))
    print("Début du texte :", doc["texte"][:200])

# 4. Découper les documents en chunks
chunks = preparer_chunks(
    dossier="data",
    taille=800,
    chevauchement=150
)

# 5. Afficher les résultats
print("\nNombre de chunks :", len(chunks))

for chunk in chunks[:3]:
    print("\n", chunk)

