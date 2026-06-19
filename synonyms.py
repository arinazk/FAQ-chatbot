from indexing import stem_word

_RAW_GROUPS = [
    {"order", "pesanan", "checkout", "pembelian"},
    {"produk", "barang", "item"},
    {"harga", "biaya", "price", "cost"},
    {"pengiriman", "shipping", "delivery", "kurir"},
    {"pembayaran", "payment", "bayar"},
    {"refund", "pengembalian", "uang kembali"},
    {"pembatalan", "cancel", "batalkan"},
    {"diskon", "promo", "potongan"},
    {"akun", "user", "profil", "account"},
    {"stok", "inventory", "ketersediaan"}
]

_STEM_TO_GROUP = {}
for group in _RAW_GROUPS:
    stemmed_group = {stem_word(w) for w in group}
    for stem in stemmed_group:
        _STEM_TO_GROUP.setdefault(stem, set()).update(stemmed_group)


def expand_synonyms(stem_terms, vocab):
    expanded = list(stem_terms)
    seen = set(stem_terms)
    for term in stem_terms:
        for synonym in _STEM_TO_GROUP.get(term, ()):
            if synonym not in seen and synonym in vocab:
                expanded.append(synonym)
                seen.add(synonym)
    return expanded