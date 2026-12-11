"""Figure 1. Annual scientific production (by database) and total citations, 2017-2026*.

Annual counts of the 135 included articles, by database of the retained
BibFusion record (Appendix S2, column Databases; an article may be in both),
and total citations recorded in Scopus/WoS on the search date. The values are
written to data/derived/figure1_annual_production.csv. No random steps.
"""
import os
import numpy as np
import pandas as pd
from style import *
from config import ROOT
from load import M, keys

s2 = pd.read_excel(os.path.join(ROOT, "appendices", "Appendix_S2_Screening_record.xlsx"), sheet_name="Screening record")
m = M[["SR", "year", "cited_by"]].merge(keys[["ID", "SR"]], on="SR").merge(s2[["ID", "Databases"]], on="ID")
m["year"] = m.year.astype(int)
db = m.Databases.str.lower()
m["scopus"] = db.str.contains("scopus").astype(int); m["wos"] = db.str.contains("wos").astype(int)
d = m.groupby("year").agg(scopus=("scopus", "sum"), wos=("wos", "sum"), total_articles=("SR", "size"),
                          total_citations=("cited_by", "sum")).reset_index()
d["total_citations"] = d.total_citations.astype(int)
d.insert(1, "year_label", [f"{y}*" if y == 2026 else str(y) for y in d.year])
d.to_csv(os.path.join(ROOT, "data", "derived", "figure1_annual_production.csv"), index=False)
yrs = d.year_label.tolist()
tot, cit, sco, wos = (d[c].tolist() for c in ("total_articles", "total_citations", "scopus", "wos"))
assert tot == [4, 5, 7, 11, 18, 10, 9, 18, 28, 25]
assert cit == [109, 178, 417, 273, 298, 139, 78, 108, 126, 16]
assert sco == [4, 3, 6, 8, 15, 6, 7, 17, 27, 21]
assert wos == [1, 3, 4, 8, 12, 8, 7, 11, 14, 18]

C_WOS, C_SCO = OKABE_ITO["skyblue"], OKABE_ITO["blue"]
C_TOT, C_CIT = OKABE_ITO["black"], OKABE_ITO["vermillion"]
fig, ax = plt.subplots(figsize=(FIG_WIDTH, 3.6))
x = np.arange(len(yrs)); w = 0.38
b1 = ax.bar(x - w / 2, wos, w, color=C_WOS, label="Web of Science", zorder=2)
b2 = ax.bar(x + w / 2, sco, w, color=C_SCO, label="Scopus", zorder=2)

def barlab(xc, v, dark_bar):
    if v >= 10:   # inside the bar, near the top
        ax.text(xc, v - 0.35, str(v), ha="center", va="top", fontsize=FS_ANNOT,
                color="white" if dark_bar else "#0b2f4a", zorder=6)
    else:         # above the bar
        ax.text(xc, v + 0.3, str(v), ha="center", va="bottom", fontsize=FS_ANNOT,
                color=C_SCO if dark_bar else "#1f4e6e", zorder=6, path_effects=HALO)

for i in range(len(x)):
    barlab(x[i] - w / 2, wos[i], False)
    barlab(x[i] + w / 2, sco[i], True)
l1, = ax.plot(x, tot, "-o", color=C_TOT, ms=4, lw=1.3, label="Total articles", zorder=4)
TOT_OFF = {5: (9, 3)}   # 2022: right of the point, clear of the citation line
for i, v in enumerate(tot):
    ax.annotate(str(v), (x[i], v), xytext=TOT_OFF.get(i, (-9, 5)), textcoords="offset points", ha="center", va="bottom",
                fontsize=FS_ANNOT + 0.5, fontweight="bold", color=C_TOT, zorder=7, path_effects=HALO)
ax.set_ylabel("Articles"); ax.set_xlabel("Year")
ax.set_xticks(x); ax.set_xticklabels(yrs); ax.set_ylim(0, 33)
ax2 = ax.twinx(); ax2.spines["right"].set_visible(True)
l2, = ax2.plot(x, cit, "--s", color=C_CIT, ms=4, lw=1.3, label="Total citations", zorder=4)
# label offsets (points) from each citation marker; white box so labels never sit on bars or lines
C_OFF = {0: (10, 5), 1: (10, 5), 2: (10, 5), 3: (10, 5), 4: (10, 5), 5: (16, -2),
         6: (0, -9), 7: (0, -9), 8: (0, -9), 9: (-15, 4)}
for i, v in enumerate(cit):
    dx, dy = C_OFF[i]
    ax2.annotate(str(v), (x[i], v), xytext=(dx, dy), textcoords="offset points", ha="center",
                 va="top" if dy < 0 else "bottom", fontsize=FS_ANNOT + 0.5, color=C_CIT, zorder=8,
                 bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none"))
ax2.set_ylabel("Citations", color=C_CIT); ax2.tick_params(axis="y", colors=C_CIT); ax2.set_ylim(0, 480)
ax.legend(handles=[l1, l2, b2, b1], loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=4, columnspacing=1.4)
fig.tight_layout()
save(fig, 1)
