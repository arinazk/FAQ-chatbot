import pickle
from indexing import load_faq
from retrieval import build_index

INDEX_PATH = "index.pkl"

def build_and_save(faq_path="faq.json", out_path=INDEX_PATH):
    index = build_index(load_faq(faq_path), with_embeddings=True)
    with open(out_path, "wb") as f:
        pickle.dump(index, f)
    return index

if __name__ == "__main__":
    build_and_save()