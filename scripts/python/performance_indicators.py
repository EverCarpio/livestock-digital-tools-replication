"""Performance indicators reported in sections 3.1-3.4 and Tables 1 and 5.

Annual growth, share of recent articles, citations per article, authorship
indicators, international co-authorship and production and citations by
first-author country. Writes data/derived/performance_indicators.csv and
data/derived/first_author_countries.csv.
"""
import os
import pandas as pd
from config import ROOT
from load import M
from country import norm
from auth import build

y = M.year.astype(int)
n_year = y.value_counts()
tc = M.cited_by.fillna(0).astype(float)
n_auth_doc = M.author.astype(str).map(lambda s: len([a for a in s.split(";") if a.strip()]))
_, art_per_author, _ = build()
countries = M.country.astype(str).map(lambda s: {norm(c) for c in s.split(";") if c.strip() and c.strip() != "NAN"})
first = M.country.astype(str).map(lambda s: norm(s.split(";")[0]) if s.strip() and s != "nan" else None)

ind = {
    "Articles": len(M),
    "Compound annual growth rate 2017-2025 (%)": 100 * ((n_year[2025] / n_year[2017]) ** (1 / 8) - 1),
    "Articles published 2024-2026 (%)": 100 * n_year[[2024, 2025, 2026]].sum() / len(M),
    "Citations per article": tc.mean(),
    "Authors": len(art_per_author),
    "Authors per article": n_auth_doc.mean(),
    "Single-author articles": int((n_auth_doc == 1).sum()),
    "Authors with a single article (%)": 100 * sum(v == 1 for v in art_per_author.values()) / len(art_per_author),
    "Authors with two or more articles": sum(v >= 2 for v in art_per_author.values()),
    "International co-authorship (%)": 100 * (countries.map(len) > 1).mean(),
}
I = pd.DataFrame(dict(indicator=list(ind), value=list(ind.values())))

fa = pd.DataFrame(dict(country=first, citations=tc)).groupby("country").agg(
    articles=("citations", "size"), citations=("citations", "sum")).reset_index()
fa["articles_pct"] = 100 * fa.articles / len(M)
fa["citations_pct"] = 100 * fa.citations / tc.sum()
fa = fa.sort_values(["articles", "citations"], ascending=False)

# checks against the article
r = lambda k, d=1: round(ind[k], d)
assert r("Compound annual growth rate 2017-2025 (%)") == 27.5 and r("Articles published 2024-2026 (%)") == 52.6
assert r("Citations per article") == 12.9 and ind["Authors"] == 618 and r("Authors per article", 2) == 4.87
assert ind["Single-author articles"] == 2 and r("Authors with a single article (%)") == 94.3
assert ind["Authors with two or more articles"] == 35 and r("International co-authorship (%)") == 26.7
t = fa.set_index("country")
for c, a, ci in [("INDIA", 15, 88), ("ITALY", 12, 280), ("UNITED STATES", 9, 290), ("CHINA", 9, 30), ("THAILAND", 7, 13)]:
    assert (t.loc[c, "articles"], int(t.loc[c, "citations"])) == (a, ci)

out = os.path.join(ROOT, "data", "derived")
I.to_csv(os.path.join(out, "performance_indicators.csv"), index=False, float_format="%.2f")
fa.to_csv(os.path.join(out, "first_author_countries.csv"), index=False, float_format="%.1f")
print(I.to_string(index=False))
print(fa.head(10).to_string(index=False))
