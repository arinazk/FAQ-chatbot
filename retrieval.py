import re
import math

from indexing import analyze, stem_tokens, tokenize
from matching import AhoCorasick, closest_vocabulary_term

from synonyms import expand_synonyms

MONEY_PATTERN = re.compile(r"Rp\.?\s?\d[\d.,]*", re.IGNORECASE)
DATE_PATTERN = re.compile(
    r"\d{1,2}\s+(?:Januari|Februari|Maret|April|Mei|Juni|Juli|Agustus|"
    r"September|Oktober|November|Desember)\s+\d{4}",
    re.IGNORECASE,
)
YEAR_PATTERN = re.compile(r"\b(?:19|20)\d{2}\b")

QUESTION_WORDS = {
    "berapa", "apa", "siapa", "kapan", "dimana", "bagaimana", "kenapa",
    "mengapa", "gimana", "apakah", "saja", "tahun", "aja",
}

K1 = 1.5   
B = 0.75   

STAGE1_TOPN = 30   
LEX_NUDGE = 0.10    
SEM_THRESHOLD = 0.30  

def detect_intent(query):
    q = query.lower()

    if any(x in q for x in ["harga", "biaya", "berapa", "cost"]):
        return "price"

    if any(x in q for x in ["kirim", "lama", "pengiriman", "shipping"]):
        return "shipping"

    if any(x in q for x in ["refund", "kembali", "uang kembali"]):
        return "refund"

    if any(x in q for x in ["batal", "cancel"]):
        return "cancel"

    if any(x in q for x in ["bayar", "payment", "checkout"]):
        return "payment"

    return "general"


def build_index(sentence_records, with_embeddings=False):
    sentences = []
    df = {}
    postings = {}
    total_len = 0
    for i, rec in enumerate(sentence_records):
        tokens = analyze(rec["raw"])
        sentences.append({
    "id": i, "raw": rec["raw"],
    "answer": rec.get("answer", rec["raw"]),
    "page": rec["page"], "tokens": tokens,
    "stemmed_str": " ".join(tokens), "length": len(tokens),
})
        total_len += len(tokens)
        for term in set(tokens):
            df[term] = df.get(term, 0) + 1
            postings.setdefault(term, set()).add(i)

    n = len(sentences) or 1
    avgdl = total_len / n
    idf = {
        term: math.log(1 + (n - freq + 0.5) / (freq + 0.5))
        for term, freq in df.items()
    }
    vocab = set(df.keys())
    embeddings = None
    if with_embeddings:
        from embedding import embed_texts
        embeddings = embed_texts([s["raw"] for s in sentences])
    return {"sentences": sentences, "idf": idf, "avgdl": avgdl,
            "vocab": vocab, "embeddings": embeddings, "postings": postings}


def prepare_query_terms(query, index):
    raw_tokens = [t for t in tokenize(query) if t not in QUESTION_WORDS]
    stemmed = stem_tokens(raw_tokens)

    terms = []
    for term in stemmed:
        if term in index["vocab"]:
            terms.append(term)
        else:
            corrected = closest_vocabulary_term(term, index["vocab"])
            terms.append(corrected if corrected else term)
    seen = set()
    deduped = [t for t in terms if not (t in seen or seen.add(t))]
    return expand_synonyms(deduped, index["vocab"])


def bm25_score(term_freqs, sentence, index):
    score = 0.0
    for term, freq in term_freqs.items():
        idf = index["idf"].get(term, 0.0)
        denom = freq + K1 * (1 - B + B * sentence["length"] / index["avgdl"])
        score += idf * (freq * (K1 + 1)) / denom if denom else 0.0
    return score


def search(query, index, top_k=3):
    intent = detect_intent(query)
    terms = prepare_query_terms(query, index)
    if not terms:
        return [], intent
    matcher = AhoCorasick(terms)

    candidate_ids = set()
    for term in terms:
        candidate_ids |= index["postings"].get(term, set())

    scored = []
    for sid in candidate_ids:
        sentence = index["sentences"][sid]
        hits = matcher.search(sentence["stemmed_str"])
        if not hits:
            continue
        term_freqs = {term: len(pos) for term, pos in hits.items()}
        score = bm25_score(term_freqs, sentence, index)

        if intent == "money" and MONEY_PATTERN.search(sentence["raw"]):
            score *= 1.8
        elif intent == "date" and (DATE_PATTERN.search(sentence["raw"])
                                   or YEAR_PATTERN.search(sentence["raw"])):
            score *= 1.8

        scored.append((score, sentence))

    if not scored:
        return [], intent

    scored.sort(key=lambda item: item[0], reverse=True)
    candidates = scored[:STAGE1_TOPN]

    embeddings = index.get("embeddings")
    if embeddings is None:
        return [(s, bm, None) for bm, s in candidates[:top_k]], intent

    from embedding import embed_query
    qv = embed_query(query)

    bms = [bm for bm, _ in candidates]
    lo, hi = min(bms), max(bms)
    span = (hi - lo) or 1.0

    reranked = []
    for bm, sentence in candidates:
        cos = float(embeddings[sentence["id"]] @ qv)
        bm_norm = (bm - lo) / span
        final = cos + LEX_NUDGE * bm_norm
        reranked.append((final, cos, sentence))

    reranked.sort(key=lambda item: item[0], reverse=True)
    print(f"[DEBUG] query={query!r}")  # tambahkan baris ini
    for fin, cos, s in reranked[:5]:                          # tambahkan
        print(f"  final={fin:.3f} cos={cos:.3f} -> {s['raw']!r}")  # tambahkan
    reranked = [(s, fin, cos) for fin, cos, s in reranked if cos >= SEM_THRESHOLD]
    return reranked[:top_k], intent


def compose_answer(scored, intent):
    if not scored: return None
    best, best_score, _ = scored[0]
    answer = best["answer"]
    if intent == "money":
        nominal = MONEY_PATTERN.findall(answer)
        lead = f"Nominal yang tercatat: {', '.join(nominal[:3])}. " if nominal else ""
        return f"{lead}{answer}"
    if intent == "date":
        tanggal = DATE_PATTERN.findall(answer)
        lead = f"Tanggal yang tercatat: {', '.join(tanggal[:2])}. " if tanggal else ""
        return f"{lead}{answer}"
    return answer


def answer_query(query, index):
    scored, intent = search(query, index)
    return compose_answer(scored, intent)