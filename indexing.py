import json
from Sastrawi.Stemmer.StemmerFactory import StemmerFactory
import functools
import re

STOPWORDS = {
    "yang", "untuk", "dengan", "pada", "dari", "dan", "atau", "adalah",
    "ini", "itu", "di", "ke", "the", "a", "an", "is", "are", "of", "to"
}

_stemmer = StemmerFactory().create_stemmer()

@functools.lru_cache(maxsize=50000)
def stem_word(word):
    return _stemmer.stem(word)

def tokenize(text):
    text = text.lower()
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    return [t for t in text.split() if t and t not in STOPWORDS]

def stem_tokens(tokens):
    return [stem_word(t) for t in tokens]

def analyze(text):
    return stem_tokens(tokenize(text))

def load_faq(path):
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    return [
        {"page": item.get("category", item.get("id", "")),
         "raw": item["question"],
         "answer": item["answer"]}
        for item in data
    ]