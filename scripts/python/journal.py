"""Journal citation network (Figure 3, section 3.3).

Each included article's journal is linked to the journal of each reference it
cites (references normalized by BibFusion, All_Citation.csv). The journal of a
reference is taken from the BibFusion record of that reference: the full
journal title if recorded, otherwise its abbreviated source title translated to
the full title with the title pairs available in the BibFusion output
(All_Journal.csv and All_Articles.csv). References whose journal cannot be
identified and preprint servers are excluded. Titles are compared in upper
case without punctuation, a leading "THE" or the "-BASEL" suffix that Web of
Science adds to MDPI titles, and the title variants listed in
data/thesaurus/journal_title_merges.csv are merged. Self-citations of a journal are dropped, links are
weighted by the number of citations and the main component is analysed.
"""
import os, re
import pandas as pd, networkx as nx
import community.community_louvain as cl
from collections import Counter
from config import BIBFUSION_DIR, LOUVAIN_SEED
from load import A, M, CI

_m = pd.read_csv(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "data", "thesaurus",
                              "journal_title_merges.csv"))
MERGE = dict(zip(_m.variant, _m.journal))
PREPRINT = r"ARXIV|BIORXIV|MEDRXIV|SSRN|RESEARCH SQUARE|PREPRINT"


def norm(x):
    if not isinstance(x, str):
        return None
    x = re.sub(r"[^A-Z0-9 &]", " ", x.upper())
    x = re.sub(r"\s+", " ", x).strip()
    x = re.sub(r"^THE ", "", x)
    x = re.sub(r" BASEL$", "", x)   # Web of Science suffix of MDPI titles (e.g. ANIMALS-BASEL)
    return MERGE.get(x, x) or None


J = pd.read_csv(os.path.join(BIBFUSION_DIR, "All_Journal.csv"))
pairs = pd.concat([J[["source_title", "journal"]], A[["source_title", "journal"]]])
pairs = pairs.assign(source_title=pairs.source_title.astype("string").str.strip(),
                     journal=pairs.journal.map(norm)).dropna()
ABBR_TO_FULL = pairs.groupby("source_title").journal.agg(lambda x: x.value_counts().index[0])
FULL_TO_ABBR = pairs.groupby("journal").source_title.agg(lambda x: x.value_counts().index[0])

R = A.drop_duplicates("SR").set_index("SR")
REF_JOURNAL = R.journal.map(norm).combine_first(R.source_title.astype("string").str.strip().map(ABBR_TO_FULL))
MAIN_JOURNAL = {s: norm(j) for s, j in zip(M.SR, M.journal)}


def citations():
    """One row per (citing article, cited reference) with both journals identified."""
    d = CI[CI.SR.isin(set(M.SR))].dropna().drop_duplicates().copy()
    d["source"] = d.SR.map(MAIN_JOURNAL)
    d["target"] = d.SR_ref.map(REF_JOURNAL)
    d = d.dropna(subset=["source", "target"])
    d = d[~d.target.str.contains(PREPRINT)]
    d["year"] = d.SR.map(dict(zip(M.SR, M.year.astype(int))))
    return d


def network():
    d = citations()
    e = d[d.source != d.target]
    u = e[["source", "target"]].min(axis=1); v = e[["source", "target"]].max(axis=1)
    w = pd.DataFrame(dict(u=u, v=v)).groupby(["u", "v"]).size().reset_index(name="weight")
    G = nx.from_pandas_edgelist(w, "u", "v", "weight")
    comp = max(nx.connected_components(G), key=len)
    # nodes and edges in sorted order, so that Louvain does not depend on Python's string hashing
    H = nx.Graph(); H.add_nodes_from(sorted(comp))
    H.add_weighted_edges_from(sorted((min(u, v), max(u, v), w) for u, v, w in G.subgraph(comp).edges(data="weight")))
    G = H
    part = cl.best_partition(G, random_state=LOUVAIN_SEED)
    size = Counter(part.values())
    order = [c for c, _ in size.most_common()]
    comm = {n: order.index(c) + 1 for n, c in part.items()}
    return d, G, comm


def short_name(full):
    """Abbreviated title for labels (e.g. JOURNAL OF DAIRY SCIENCE -> J Dairy Sci)."""
    a = FULL_TO_ABBR.get(full)
    if not isinstance(a, str) or len(a) > 28:
        a = full
    small = {"AND", "OF", "IN", "THE", "FOR", "ON", "&"}
    out = []
    for i, t in enumerate(a.replace("-", " - ").split()):
        if t == "-":
            out.append("-"); continue
        if t in {"PLOS", "IEEE", "BMC", "JDS", "ICT", "IOT"}:
            out.append(t); continue
        out.append(t.lower() if (t in small and i) else t.capitalize())
    return " ".join(out).replace(" - ", "-")
