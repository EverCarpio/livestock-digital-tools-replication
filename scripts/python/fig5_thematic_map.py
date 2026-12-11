"""Figure 5. Thematic map by centrality and density.

Retained terms: author and index keywords combined, thesaurus applied, removed
terms discarded, present in at least three documents (keywords.py).
Themes: walktrap communities; centrality and density as in thematic.py.
Writes data/derived/thematic_map_themes.csv and thematic_map_terms.csv.
"""
import os
import numpy as np, pandas as pd
from style import *
from config import ROOT
from keywords import DOCS, FREQ, RETAINED
from thematic import cooccurrence, walktrap, callon

C = cooccurrence(DOCS, RETAINED)
member = walktrap(C, RETAINED)
T = callon(C, RETAINED, member)

# theme name = the label used in the article, identified by the theme's most frequent term
NAME = {
    "PRECISION LIVESTOCK FARMING": "Precision livestock farming, applications and decision support",
    "INTERNET OF THINGS": "IoT, artificial intelligence and language models",
    "TECHNOLOGY ADOPTION": "Technology adoption, ICT and extension",
    "TRACEABILITY": "Traceability",
    "SOCIAL MEDIA AND MESSAGING": "Social media and messaging",
}
rows, trows = [], []
for g, t in T.items():
    lead = max(t["terms"], key=lambda w: FREQ[w])
    rows.append(dict(theme=NAME[lead], leading_term=lead.lower(), n_terms=t["n_terms"],
                     occurrences=t["occurrences"], centrality=t["centrality"], density=t["density"]))
    for w in sorted(t["terms"], key=lambda w: (-FREQ[w], w)):
        trows.append(dict(theme=NAME[lead], term=w.lower(), documents=FREQ[w]))
d = pd.DataFrame(rows).sort_values("occurrences", ascending=False).reset_index(drop=True)

# checks against the article (section 2.3 and 3.5)
assert len(RETAINED) == 41
assert d.occurrences.tolist() == [147, 110, 69, 8, 3] and d.n_terms.tolist() == [15, 14, 9, 2, 1]
mc, md = d.centrality.mean(), d.density.mean()
q = d.set_index("theme")
assert q.loc["IoT, artificial intelligence and language models", "centrality"] > mc
assert q.loc["IoT, artificial intelligence and language models", "density"] > md          # motor theme
for th in ("Precision livestock farming, applications and decision support", "Technology adoption, ICT and extension"):
    assert q.loc[th, "centrality"] > mc and q.loc[th, "density"] < md                        # basic themes
for th in ("Traceability", "Social media and messaging"):
    assert q.loc[th, "centrality"] < mc and q.loc[th, "density"] > md                        # niche themes

out = os.path.join(ROOT, "data", "derived")
d.to_csv(os.path.join(out, "thematic_map_themes.csv"), index=False, float_format="%.6f")
pd.DataFrame(trows).to_csv(os.path.join(out, "thematic_map_terms.csv"), index=False)
print(d.to_string())

# ------------------------------------------------------------------ figure
fig, ax = plt.subplots(figsize=(FIG_WIDTH, 4.6))
fig.subplots_adjust(left=0.085, right=0.975, top=0.975, bottom=0.11)
ax.set_xlim(-0.2, 2.45); ax.set_ylim(25, 36)
area = 14 * d.occurrences            # bubble area proportional to term occurrences
ax.scatter(d.centrality, d.density, s=area, color=BUBBLE, alpha=0.55,
           edgecolors=OKABE_ITO["blue"], linewidths=0.6, zorder=3)
ax.axvline(mc, color=GUIDE, ls="--", lw=0.8, zorder=1)
ax.axhline(md, color=GUIDE, ls="--", lw=0.8, zorder=1)
LABEL = {  # theme: text position in data units
    "Traceability": (0.42, 32.35),
    "Social media and messaging": (-0.12, 34.75),
    "IoT, artificial intelligence and language models": (1.62, 32.55),
    "Precision livestock farming, applications and decision support": (1.33, 30.0),
    "Technology adoption, ICT and extension": (-0.12, 29.4),
}
WRAP = {
    "Social media and messaging": "Social media and\nmessaging",
    "IoT, artificial intelligence and language models": "IoT, artificial intelligence\nand language models",
    "Precision livestock farming, applications and decision support": "Precision livestock farming, applications\nand decision support",
    "Technology adoption, ICT and extension": "Technology adoption,\nICT and extension",
}
for _, r in d.iterrows():
    rad = np.sqrt(14 * r.occurrences) / 2
    ax.annotate(f"{WRAP.get(r.theme, r.theme)} (n = {r.occurrences})", (r.centrality, r.density),
                xytext=LABEL[r.theme], textcoords="data", ha="left", va="center",
                fontsize=FS_NODE_LABEL, path_effects=HALO, zorder=5,
                arrowprops=dict(arrowstyle="-", color="#666666", lw=0.6, shrinkA=2, shrinkB=rad * 0.6))
qs = dict(fontsize=FS_ANNOT, color="#666666", style="italic", transform=ax.transAxes)
ax.text(0.02, 0.975, "Niche themes", ha="left", va="top", **qs)
ax.text(0.98, 0.975, "Motor themes", ha="right", va="top", **qs)
ax.text(0.02, 0.025, "Emerging or\ndeclining themes", ha="left", va="bottom", **qs)
ax.text(0.98, 0.025, "Basic and\ntransversal themes", ha="right", va="bottom", **qs)
ax.set_xlabel("Centrality (relevance)"); ax.set_ylabel("Density (development)")
save(fig, 5)
