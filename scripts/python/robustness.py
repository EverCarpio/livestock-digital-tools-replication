"""Robustness check without the 27 borderline cases (n = 108; Table 5 and section 3.5).

Borderline cases are flagged in Appendix S2 (column "Borderline"). The
bibliometric indicators, the bibliographic coupling communities and the
thematic map are recomputed on the remaining articles with the same methods
as fig6_coupling_map.py and fig5_thematic_map.py (the thematic map uses the
41 terms retained in the full corpus).
Writes data/derived/robustness_without_borderline.csv.
"""
import os
import numpy as np, pandas as pd, igraph as ig
from collections import Counter
from config import ROOT, SCREENING_KEYS
from load import M, CI
from country import norm
from keywords import DOCS, RETAINED
from thematic import cooccurrence, walktrap, callon

s2 = pd.read_excel(os.path.join(ROOT, "appendices", "Appendix_S2_Screening_record.xlsx"), sheet_name="Screening record")
keys = pd.read_csv(SCREENING_KEYS)
flag = s2.loc[(s2.Decision == "Include") & s2.Borderline.astype(str).str.strip().str.lower().isin(["yes", "y", "1", "true", "sí", "si"]), "ID"]
border = set(keys.loc[keys.ID.isin(flag), "SR"])
assert len(border) == 27
keep = ~M.SR.isin(border).values
R = M[keep]
assert len(R) == 108

res = {}
y = R.year.astype(int).value_counts()
res["Compound annual growth rate 2017-2025 (%)"] = 100 * ((y[2025] / y[2017]) ** (1 / 8) - 1)
res["Articles published 2024-2026 (%)"] = 100 * y.reindex([2024, 2025, 2026], fill_value=0).sum() / len(R)
cs = R.country.astype(str).map(lambda s: {norm(c) for c in s.split(";") if c.strip() and c.strip() != "NAN"})
res["International co-authorship (%)"] = 100 * (cs.map(len) > 1).mean()

# bibliographic coupling
ci = CI[CI.SR.isin(set(R.SR))].dropna().drop_duplicates()
rc = ci.SR_ref.value_counts(); ci = ci[ci.SR_ref.isin(rc[rc >= 2].index)]
docs = sorted(ci.SR.unique()); refs = sorted(ci.SR_ref.unique())
di = {d: i for i, d in enumerate(docs)}; ri = {r: i for i, r in enumerate(refs)}
X = np.zeros((len(docs), len(refs)))
for a, b in zip(ci.SR, ci.SR_ref): X[di[a], ri[b]] = 1
W = X @ X.T; np.fill_diagonal(W, 0)
g = ig.Graph.Weighted_Adjacency(W.tolist(), mode="undirected", loops=False); g.vs["name"] = docs
g.delete_vertices([v.index for v in g.vs if v.degree() == 0])
sizes = sorted(Counter(g.community_walktrap(weights="weight", steps=4).as_clustering().membership).values(), reverse=True)
res["Coupling communities with 5 or more articles"] = ", ".join(str(x) for x in sizes if x >= 5)

# thematic map
D = [d for d, k in zip(DOCS, keep) if k]
f = Counter(t for d in D for t in d)
# same 41 terms as the full-corpus map, so that both maps are comparable
terms = sorted([t for t in RETAINED if f[t] > 0], key=lambda t: (-f[t], t))
C = cooccurrence(D, terms)
T = callon(C, terms, walktrap(C, terms))
mc = np.mean([t["centrality"] for t in T.values()]); md = np.mean([t["density"] for t in T.values()])
def quadrant(t):
    return ("motor" if t["density"] > md else "basic") if t["centrality"] > mc else ("niche" if t["density"] > md else "emerging or declining")
themes = sorted(T.values(), key=lambda t: -t["occurrences"])
res["Thematic map: retained terms"] = len(terms)
res["Thematic map: themes"] = "; ".join(f"{max(t['terms'], key=lambda w: f[w]).lower()} ({t['occurrences']}, {quadrant(t)})" for t in themes)

# checks against Table 5 and section 3.5
assert round(res["Compound annual growth rate 2017-2025 (%)"], 1) == 29.7
assert round(res["Articles published 2024-2026 (%)"], 1) == 55.6
assert round(res["International co-authorship (%)"], 1) == 26.9
lead = {max(t["terms"], key=lambda w: f[w]): t for t in themes}
assert quadrant(lead["PRECISION LIVESTOCK FARMING"]) == "motor"
assert "INTERNET OF THINGS" in lead["PRECISION LIVESTOCK FARMING"]["terms"] and "MOBILE PHONES" in lead
out = pd.DataFrame(dict(indicator=list(res), without_borderline=list(res.values())))
out.to_csv(os.path.join(ROOT, "data", "derived", "robustness_without_borderline.csv"), index=False, float_format="%.1f")
print(out.to_string(index=False))
