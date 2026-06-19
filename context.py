import re

QUESTION_PREFIX = re.compile(
    r"^\s*(apa\s+itu|apa\s+sih|apa|siapa|kapan|di\s*mana|"
    r"bagaimana|kenapa|mengapa|gimana|apakah|berapa)\s+",
    re.IGNORECASE,
)
TRAILING_PUNCT = re.compile(r"[?!.]+\s*$")

REFERENCE_WORDS = {"dia", "itu", "ini", "tersebut", "nya"}
REFERENCE_SUFFIX = re.compile(r"\b\w*nya\b", re.IGNORECASE)


def _has_entity_marker(token):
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
    candidate = _strip_question_prefix(query)
    if not candidate or has_reference_word(candidate):
        return None

    content_tokens = candidate.split()
    if len(content_tokens) == 1 and not _has_entity_marker(content_tokens[0]):
        return None

    return candidate


def resolve_query(query, last_entity):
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