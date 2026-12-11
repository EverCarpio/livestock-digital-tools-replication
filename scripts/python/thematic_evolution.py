"""Thematic evolution between 2017-2023 and 2024-2026 (section 3.5).

In each period the 41 retained terms (keywords.py) that occur in the period's
articles are clustered as in Figure 5 (walktrap on co-occurrences). A theme is
named after its most frequent term and is kept if at least one of its terms
occurs in two or more documents of the period. Two themes of consecutive
periods are linked when they share terms; the inclusion index is the number of
shared terms divided by the size of the smaller theme.
Writes data/derived/thematic_evolution_themes.csv and thematic_evolution_links.csv.
"""
import os
from collections import Counter
import pandas as pd
from config import ROOT
from keywords import DOCS, YEARS, RETAINED
from thematic import cooccurrence, walktrap

PERIODS = [(2017, 2023), (2024, 2026)]
keep = set(RETAINED)
themes = {}
rows = []
for lo, hi in PERIODS:
    docs = [d & keep for d, y in zip(DOCS, YEARS) if lo <= y <= hi]
    f = Counter(t for d in docs for t in d)
    terms = sorted(f, key=lambda t: (-f[t], t))
    member = walktrap(cooccurrence(docs, terms), terms)
    groups = {}
    for t, g in member.items():
        groups.setdefault(g, []).append(t)
    per = f"{lo}-{hi}"
    for g, ts in groups.items():
        if max(f[t] for t in ts) < 2:
            continue
        ts = sorted(ts, key=lambda t: (-f[t], t))
        name = ts[0].lower()
        themes[(per, name)] = set(ts)
        rows.append(dict(period=per, documents=len(docs), theme=name, n_terms=len(ts),
                         occurrences=sum(f[t] for t in ts), terms="; ".join(t.lower() for t in ts)))
    print(per, len(docs), "articles")
th = pd.DataFrame(rows).sort_values(["period", "occurrences"], ascending=[True, False])
links = []
p1, p2 = [f"{a}-{b}" for a, b in PERIODS]
for (pa, a), sa in themes.items():
    if pa != p1:
        continue
    for (pb, b), sb in themes.items():
        if pb != p2:
            continue
        s = sa & sb
        if s:
            links.append(dict(from_theme=a, to_theme=b, shared_terms="; ".join(sorted(t.lower() for t in s)),
                              inclusion=len(s) / min(len(sa), len(sb))))
lk = pd.DataFrame(links).sort_values(["from_theme", "inclusion"], ascending=[True, False])
assert th.documents.unique().tolist() == [64, 71]
out = os.path.join(ROOT, "data", "derived")
th.to_csv(os.path.join(out, "thematic_evolution_themes.csv"), index=False)
lk.to_csv(os.path.join(out, "thematic_evolution_links.csv"), index=False, float_format="%.3f")
print(th.drop(columns="terms").to_string(index=False))
print(lk.to_string(index=False))
