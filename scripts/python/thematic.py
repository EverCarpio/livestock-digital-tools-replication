"""Co-word network, walktrap clustering and Callon centrality and density.

The computation follows bibliometrix 5.1.1 (thematicMap; Aria & Cuccurullo, 2017):
  * co-occurrence matrix of the retained terms (documents in which two terms appear together);
  * themes = walktrap communities (igraph, 4 steps) of the co-occurrence network,
    weighted by the number of co-occurrences, without self-loops;
  * association strength e_ij = c_ij / (c_i * c_j), where c_i is the number of
    documents containing term i;
  * with terms ordered by decreasing frequency and the upper triangle of e
    (diagonal included), for each theme:
        centrality = sum of e_ij between a term of the theme (row) and a term outside it;
        density    = 100 * sum of e_ij within the theme / number of terms in the theme.
"""
import numpy as np
import igraph as ig


def cooccurrence(docs, terms):
    idx = {t: i for i, t in enumerate(terms)}
    C = np.zeros((len(terms), len(terms)))
    for d in docs:
        ii = [idx[t] for t in d if t in idx]
        for a in ii:
            for b in ii:
                C[a, b] += 1
    return C


def walktrap(C, terms):
    W = C.copy()
    np.fill_diagonal(W, 0)
    g = ig.Graph.Weighted_Adjacency(W.tolist(), mode="undirected", loops=False)
    g.vs["name"] = list(terms)
    g.delete_vertices([v.index for v in g.vs if v.degree() == 0])
    cl = g.community_walktrap(weights="weight", steps=4).as_clustering()
    return dict(zip(g.vs["name"], cl.membership))


def callon(C, terms, member):
    """Centrality and density of each theme (terms must be ordered by decreasing frequency)."""
    keep = [i for i, t in enumerate(terms) if t in member]
    C = C[np.ix_(keep, keep)]
    terms = [terms[i] for i in keep]
    D = np.diag(C)
    E = np.triu(C / np.outer(D, D))
    out = {}
    for g in sorted(set(member.values())):
        ins = [i for i, t in enumerate(terms) if member[t] == g]
        outs = [i for i in range(len(terms)) if i not in ins]
        out[g] = dict(n_terms=len(ins), occurrences=int(D[ins].sum()),
                      centrality=float(E[np.ix_(ins, outs)].sum()),
                      density=float(E[np.ix_(ins, ins)].sum() / len(ins) * 100),
                      terms=[terms[i] for i in ins])
    return out
