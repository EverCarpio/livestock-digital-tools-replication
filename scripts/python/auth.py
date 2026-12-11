"""Author co-authorship edges; author variants differing only in punctuation are merged."""
from load import *
import itertools, re, networkx as nx, community.community_louvain as cl
from collections import Counter
def nm(a): return re.sub(r'\s+', ' ', a.replace('.', '').replace('‐', '-')).strip().upper()
def build(normf=nm):
    rows = []; cnt = Counter(); per = {}
    for sr, y, x in zip(M.SR, M.year, M.author):
        ps = sorted({normf(a) for a in str(x).split(';') if a.strip()}) if str(x) != 'nan' else []
        per[sr] = ps; cnt.update(ps)
        for a, b in itertools.combinations(ps, 2): rows.append((a, b, sr, y))
    E = pd.DataFrame(rows, columns=['s', 't', 'SR', 'year'])
    return E, cnt, per
def ordered(g):
    """Copy of g with nodes and edges in sorted order, so Louvain does not depend
    on Python's string-hash randomisation (PYTHONHASHSEED)."""
    K = nx.Graph(); K.add_nodes_from(sorted(g.nodes()))
    K.add_edges_from(sorted((min(u, v), max(u, v), d) for u, v, d in g.edges(data=True)))
    return K
