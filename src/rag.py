
from pypdf import PdfReader
from pathlib import Path
import uuid


def charger_documents(dossier: str) -> list[dict]:

    docs = []

    for f in Path(dossier).glob("*"):

        if not f.is_file():
            continue

        if f.suffix.lower() == ".pdf":

            for i, page in enumerate(PdfReader(f).pages, 1):

                docs.append({
                    "source": f.name,
                    "page": i,
                    "texte": page.extract_text() or ""
                })

        elif f.suffix.lower() in (".txt", ".md"):

            docs.append({
                "source": f.name,
                "page": None,
                "texte": f.read_text(encoding="utf-8")
            })

    return docs


def decouper(
    texte: str,
    taille: int = 800,
    chevauchement: int = 150,
    source: str = None,
    page: int = None
) -> list[dict]:

    if taille <= 0:
        raise ValueError("La taille doit être positive.")

    if not 0 <= chevauchement < taille:
        raise ValueError("Chevauchement invalide.")

    chunks = []
    debut = 0

    while debut < len(texte):

        contenu = texte[debut:debut + taille].strip()

        if len(contenu) > 50:

            chunks.append({
                "id": str(uuid.uuid4()),
                "source": source,
                "page": page,
                "texte": contenu
            })

        debut += taille - chevauchement

    return chunks


def preparer_chunks(dossier: str, taille=800, chevauchement=150):

    documents = charger_documents(dossier)

    tous_chunks = []

    for doc in documents:

        chunks = decouper(
            texte=doc["texte"],
            taille=taille,
            chevauchement=chevauchement,
            source=doc["source"],
            page=doc["page"]
        )

        tous_chunks.extend(chunks)

    return tous_chunks

