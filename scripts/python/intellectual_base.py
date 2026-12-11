"""Most shared references of the corpus (section 3.5, intellectual base).

A cited work is identified by its first author and year in the references
normalized by BibFusion (All_Citation.csv). Variants of the same author whose
initials are a shortened form of a longer variant (e.g. AKER J and AKER JC) are
merged. The count is the number of included articles citing the work.
Writes data/derived/most_shared_references.csv.
"""
import os
import pandas as pd
from config import ROOT
from load import M, CI

ci = CI[CI.SR.isin(set(M.SR))].dropna().drop_duplicates().copy()
n_with_refs = ci.SR.nunique()
p = ci.SR_ref.str.split(",")
ci["author"] = p.str[0].str.strip()
ci["year"] = p.str[1].str.strip()
ci = ci[ci.year.str.fullmatch(r"\d{4}") & ~ci.author.str.contains("ANONYMOUS")]
ci["surname"] = ci.author.str.rsplit(" ", n=1).str[0]
ci["initials"] = ci.author.str.rsplit(" ", n=1).str[-1]


def canonical(g):
    ini = sorted(g.initials.unique(), key=len, reverse=True)
    rep = {}
    for i in ini:
        rep[i] = next((j for j in ini if len(j) > len(i) and j.startswith(i)), i)
    return g.surname + " " + g.initials.map(rep)


ci["work"] = ci.groupby(["surname", "year"], group_keys=False)[["surname", "initials"]].apply(canonical)
top = (ci.groupby(["work", "year"]).SR.nunique().reset_index(name="citing_articles")
       .sort_values(["citing_articles", "work"], ascending=[False, True]))
top["pct_of_articles_with_references"] = 100 * top.citing_articles / n_with_refs
t = top.set_index(["work", "year"]).citing_articles

# checks against the article
assert n_with_refs == 110
assert top.iloc[0][["work", "year", "citing_articles"]].tolist() == ["BERCKMANS D", "2017", 15]
for w, y, n in [("MICHELS M", "2019", 8), ("LOVARELLI D", "2020", 7), ("DAVIS FD", "1989", 5),
                ("VENKATESH V", "2003", 5), ("WOLFERT S", "2017", 5), ("KLERKX L", "2019", 5), ("AKER JC", "2011", 5)]:
    assert t[(w, y)] == n, (w, y, t[(w, y)])
top.head(50).to_csv(os.path.join(ROOT, "data", "derived", "most_shared_references.csv"), index=False, float_format="%.1f")
print(top.head(20).to_string(index=False))
