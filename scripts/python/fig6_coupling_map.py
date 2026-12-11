"""Figure 6. Bibliographic coupling communities of documents.

Coupling network: two included articles are linked by the number of references
they share (references normalized by BibFusion, All_Citation.csv); references
cited by a single article are left out because they cannot couple documents.
Isolated articles are removed. Communities: walktrap (igraph, 4 steps) on the
weighted network. Following bibliometrix 5.1.1 (couplingMap):
  centrality = 100 * mean PageRank of the community's articles (weighted network);
  impact     = mean normalized citation score (citations / mean citations of the
               included articles of the same year) of the community's articles
               whose score is 1 or more (0 if none).
Writes data/derived/coupling_communities.csv and coupling_documents.csv.
"""
import os
import numpy as np, pandas as pd, igraph as ig
from style import *
from config import ROOT
from load import M, CI

inc = set(M.SR)
ci = CI[CI.SR.isin(inc)].dropna().drop_duplicates()
n_with_refs = ci.SR.nunique()
rc = ci.SR_ref.value_counts()
ci2 = ci[ci.SR_ref.isin(rc[rc >= 2].index)]
docs = sorted(ci2.SR.unique()); refs = sorted(ci2.SR_ref.unique())
di = {d: i for i, d in enumerate(docs)}; ri = {r: i for i, r in enumerate(refs)}
X = np.zeros((len(docs), len(refs)))
for s, r in zip(ci2.SR, ci2.SR_ref):
    X[di[s], ri[r]] = 1
W = X @ X.T
np.fill_diagonal(W, 0)
g = ig.Graph.Weighted_Adjacency(W.tolist(), mode="undirected", loops=False)
g.vs["name"] = docs
g.delete_vertices([v.index for v in g.vs if v.degree() == 0])
cl = g.community_walktrap(weights="weight", steps=4).as_clustering()
pr = g.pagerank(weights="weight")

Md = M.set_index("SR")
tc = Md.cited_by.fillna(0).astype(float)
yr = Md.year.astype(int)
ncs = (tc / tc.groupby(yr).transform("mean")).fillna(0)

D = pd.DataFrame(dict(document=g.vs["name"], community=cl.membership, pagerank=pr))
D["year"] = D.document.map(yr); D["citations"] = D.document.map(tc).astype(int)
D["normalized_citations"] = D.document.map(ncs)
size = D.community.value_counts()
rank = {c: i + 1 for i, c in enumerate(sorted(size.index, key=lambda c: (-size[c], c)))}
D["community"] = D.community.map(rank)
agg = []
for c, s in D.groupby("community"):
    hi = s.normalized_citations[s.normalized_citations >= 1]
    agg.append(dict(community=c, documents=len(s), centrality=s.pagerank.mean() * 100,
                    impact=hi.mean() if len(hi) else 0.0,
                    most_cited=s.sort_values("normalized_citations", ascending=False).document.iloc[0]))
A = pd.DataFrame(agg).sort_values("community").reset_index(drop=True)

# checks against the article (sections 2.3 and 3.5)
assert n_with_refs == 110 and g.vcount() == 99
assert A.documents.tolist()[:9] == [31, 18, 10, 7, 5, 5, 3, 3, 3]
assert A.centrality.idxmax() == 0                                  # largest community is the most central
big = A[A.documents >= 5]
assert set(big.nsmallest(2, "impact").documents) == {5}            # the two 5-document communities: lowest impact

# community names used in the article, identified by a member article
NAME = {
    "GROHER T, 2020, ANIMAL": "Precision livestock farming: sensors, welfare and adoption",
    "MARESCOTTI ME, 2021, J RURAL STUD": "App adoption and on-farm information management",
    "MOE AST, 2025, SMART AGR TECHNOL": "Computer vision and deep learning for diagnosis",
    "LIU E, 2025, J DAIRY SCI": "AI agents and language models in dairy farming",
    "SHIKUKU KM, 2025, FOOD POLICY": "Effects of ICT-mediated extension and social media",
    "GIRMA Y, 2021, COGENT FOOD AGR": "Mobile phones in pastoral and small-scale systems",
    "MALIK M, 2026, TRANSP RES E LOGIST TRANSP REV": "Traceability with RFID, NFC and blockchain",
    "HIMEL G, 2025": "IoT in poultry",
    "NTALAMPIRAS S, 2023, ECOL INFORM": "IoT for farm monitoring",
}
lab = {}
for doc, name in NAME.items():
    c = int(D.loc[D.document == doc, "community"].iloc[0]); assert c not in lab; lab[c] = name
A["name"] = A.community.map(lab)
out = os.path.join(ROOT, "data", "derived")
A.to_csv(os.path.join(out, "coupling_communities.csv"), index=False, float_format="%.6f")
D.sort_values(["community", "normalized_citations"], ascending=[True, False]).to_csv(
    os.path.join(out, "coupling_documents.csv"), index=False, float_format="%.6f")
print(A.to_string())

# ------------------------------------------------------------------ figure
d = A[A.documents >= 3].copy()
assert d.name.notna().all()
fig, ax = plt.subplots(figsize=(FIG_WIDTH, 4.6))
fig.subplots_adjust(left=0.075, right=0.975, top=0.975, bottom=0.11)
ax.set_xlim(0.15, 1.9); ax.set_ylim(-0.6, 4.7)
K = 40
ax.scatter(d.centrality, d.impact, s=K * d.documents, color=BUBBLE, alpha=0.55,
           edgecolors=OKABE_ITO["blue"], linewidths=0.6, zorder=3)
ax.axvline(d.centrality.mean(), color=GUIDE, ls="--", lw=0.8, zorder=1)
ax.axhline(d.impact.mean(), color=GUIDE, ls="--", lw=0.8, zorder=1)
LABEL = {
    "Traceability with RFID, NFC and blockchain": ("Traceability with\nRFID, NFC and blockchain", (0.97, 4.32)),
    "AI agents and language models in dairy farming": ("AI agents and language\nmodels in dairy farming", (0.97, 3.67)),
    "Precision livestock farming: sensors, welfare and adoption": ("Precision livestock farming: sensors,\nwelfare and adoption", (1.20, 3.27)),
    "Computer vision and deep learning for diagnosis": ("Computer vision and deep\nlearning for diagnosis", (0.22, 2.77)),
    "App adoption and on-farm information management": ("App adoption and on-farm\ninformation management", (1.12, 1.45)),
    "IoT in poultry": ("IoT in poultry", (0.22, 1.60)),
    "IoT for farm monitoring": ("IoT for farm\nmonitoring", (0.22, 0.75)),
    "Mobile phones in pastoral and small-scale systems": ("Mobile phones in pastoral\nand small-scale systems", (1.15, 0.55)),
    "Effects of ICT-mediated extension and social media": ("Effects of ICT-mediated\nextension and social media", (0.25, -0.30)),
}
for _, r in d.iterrows():
    txt, xy = LABEL[r["name"]]
    rad = np.sqrt(K * r.documents) / 2
    ax.annotate(f"{txt} (n = {r.documents})", (r.centrality, r.impact), xytext=xy, textcoords="data",
                ha="left", va="center", fontsize=FS_NODE_LABEL, path_effects=HALO, zorder=5,
                arrowprops=dict(arrowstyle="-", color="#666666", lw=0.6, shrinkA=2, shrinkB=rad * 0.6))
ax.set_xlabel("Centrality in the coupling network"); ax.set_ylabel("Impact (normalized citations)")
save(fig, 6)
