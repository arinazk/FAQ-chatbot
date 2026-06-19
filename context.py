import re

QUESTION_PREFIX = re.compile(
    r"^\s*(apa\s+itu|apa\s+sih|apa|siapa|kapan|di\s*mana|"
    r"bagaimana|kenapa|mengapa|gimana|apakah|berapa)\s+",
    re.IGNORECASE,
)
TRAILING_PUNCT = re.compile(r"[?!.]+\s*$")

REFERENCE_WORDS = {"dia", "itu", "ini", "tersebut", "nya"}
# Suffix "-nya" (mis. "pelaksananya", "lokasinya") adalah bentuk referensi
# implisit yang paling sering dipakai dalam bahasa Indonesia sehari-hari,
# jadi dideteksi terpisah dari token utuh di REFERENCE_WORDS.
REFERENCE_SUFFIX = re.compile(r"\b\w*nya\b", re.IGNORECASE)


def _has_entity_marker(token):
    """Anggap token punya 'tanda entitas' kalau ada huruf besar atau digit
    di teks asli (mis. 'IMPACT', '5.0'), beda dari predikat biasa yang full
    lowercase tanpa angka (mis. 'dilaksanakan')."""
    return any(c.isdigit() or c.isupper() for c in token)


def _strip_question_prefix(query):
    cleaned = TRAILING_PUNCT.sub("", query).strip()
    cleaned = QUESTION_PREFIX.sub("", cleaned).strip()
    return cleaned


def has_reference_word(text):
    tokens = re.findall(r"[a-zA-Z]+", text.lower())
    if any(token in REFERENCE_WORDS for token in tokens):
        return True
    return bool(REFERENCE_SUFFIX.search(text.lower()))


def extract_entity(query):
    """Langkah 2-3: cari entitas penting dari query mentah pakai string
    matching (hapus pola kata tanya di awal kalimat), bukan dari token hasil
    normalize_query, supaya casing & format asli (mis. "IMPACT 5.0") tetap
    utuh. Mengembalikan None kalau sisa kalimat cuma referensi/predikat
    tunggal (bukan entitas baru)."""
    candidate = _strip_question_prefix(query)
    if not candidate or has_reference_word(candidate):
        return None

    content_tokens = candidate.split()
    if len(content_tokens) == 1 and not _has_entity_marker(content_tokens[0]):
        return None

    return candidate


def resolve_query(query, last_entity):
    """Langkah 4: kalau query sekarang mengandung kata referensi ("dia",
    "itu", "tersebut", suffix "-nya") atau elipsis (cuma predikat tanpa
    entitas, mis. "Kapan dilaksanakan?"), sisipkan entitas terakhir di
    akhir kalimat. Urutan kata tidak masalah karena pencarian selanjutnya
    tetap berbasis keyword (Aho-Corasick), bukan berbasis frasa."""
    if not last_entity:
        return query

    candidate = _strip_question_prefix(query)
    content_tokens = candidate.split()

    is_referential = has_reference_word(candidate)
    is_elliptical = (not content_tokens) or (
        len(content_tokens) == 1 and not _has_entity_marker(content_tokens[0])
    )

    if is_referential or is_elliptical:
        cleaned = TRAILING_PUNCT.sub("", query).strip()
        return f"{cleaned} {last_entity}".strip()

    return query