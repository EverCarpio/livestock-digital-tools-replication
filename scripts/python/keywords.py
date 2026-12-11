"""Keyword preparation for the thematic analysis (Figure 5 and thematic evolution).

Author keywords and database-assigned (index) keywords of each included article
are combined, variants are merged with the thesaurus in
data/thesaurus/keyword_thesaurus.csv, the terms listed in
data/thesaurus/removed_terms.txt are discarded, and each term is counted once
per document.
"""
import os
from collections import Counter
import pandas as pd
from config import ROOT
from load import M

THESAURUS = os.path.join(ROOT, "data", "thesaurus", "keyword_thesaurus.csv")
REMOVED = os.path.join(ROOT, "data", "thesaurus", "removed_terms.txt")
MIN_DOCS = 3   # a term is retained if it appears in at least three documents

_t = pd.read_csv(THESAURUS)
SYN = dict(zip(_t.variant, _t.preferred_term))
with open(REMOVED) as f:
    STOP = {l.strip() for l in f if l.strip()}


def doc_terms(row):
    terms = set()
    for col in ("author_keywords", "index_keywords"):
        v = row[col]
        if isinstance(v, str):
            for k in v.split(";"):
                k = k.strip()
                if k:
                    terms.add(SYN.get(k, k))
    return terms - STOP


DOCS = [doc_terms(r) for _, r in M.iterrows()]   # one set of terms per article, same order as M
YEARS = M.year.astype(int).tolist()
FREQ = Counter(t for d in DOCS for t in d)
RETAINED = sorted([t for t, n in FREQ.items() if n >= MIN_DOCS], key=lambda t: (-FREQ[t], t))
