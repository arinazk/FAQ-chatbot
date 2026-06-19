import numpy as np

MODEL_NAME = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"

_model = None


def get_model():
    global _model
    if _model is None:
        from sentence_transformers import SentenceTransformer
        _model = SentenceTransformer(MODEL_NAME)
    return _model


def embed_texts(texts, batch_size=64):
    model = get_model()
    emb = model.encode(
        texts, batch_size=batch_size,
        normalize_embeddings=True, show_progress_bar=True,
    )
    return np.asarray(emb, dtype=np.float32)


def embed_query(text):
    return embed_texts([text], batch_size=1)[0]