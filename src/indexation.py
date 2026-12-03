
import numpy as np
from sentence_transformers import SentenceTransformer

# Chargement du modèle multilingue
modele = SentenceTransformer(
    "paraphrase-multilingual-MiniLM-L12-v2"
)


class Index:

    def __init__(self):
        self.chunks = []
        self.vecteurs = None

    def ajouter(self, chunks: list[dict]):

        if not chunks:
            return

        textes = [c["texte"] for c in chunks]

        # Transformation des chunks en embeddings
        v = modele.encode(
            textes,
            normalize_embeddings=True,
            show_progress_bar=True
        )

        self.chunks.extend(chunks)

        if self.vecteurs is None:
            self.vecteurs = v
        else:
            self.vecteurs = np.vstack(
                [self.vecteurs, v]
            )

    def chercher(self, question: str, k: int = 4):

        if self.vecteurs is None:
            return []

        # Transformation de la question en embedding
        q = modele.encode(
            [question],
            normalize_embeddings=True
        )[0]

        # Calcul des similarités
        scores = self.vecteurs @ q

        # Sélection des k meilleurs résultats
        top = np.argsort(-scores)[:k]

        return [
            {
                **self.chunks[i],
                "score": float(scores[i])
            }
            for i in top
        ]

