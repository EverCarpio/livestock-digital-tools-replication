"""Table 2. Journals with two or more articles.

Counts the included articles and their citations by journal, using the journal
title recorded by BibFusion (variants that differ only in punctuation are
merged with journal.norm), and computes each journal's h-index within the
corpus. SJR quartiles (SCImago Journal Rank, 2025 edition) are read from
data/reference/journal_quartiles_sjr2025.csv. Writes data/derived/table2_journals.csv.
"""
import os
import pandas as pd
from config import ROOT
from load import M
from journal import norm

d = pd.DataFrame({"journal": M.journal.map(norm),
                  "tc": M.cited_by.fillna(0).astype(float).astype(int)})
assert d.journal.notna().all()
n_journals = d.journal.nunique()


def h_index(c):
    c = sorted(c, reverse=True)
    return sum(1 for i, x in enumerate(c, 1) if x >= i)


t = d.groupby("journal").agg(articles=("tc", "size"), citations=("tc", "sum"),
                             h_index=("tc", h_index)).reset_index()
t["percent"] = (100 * t.articles / len(M)).round(1)
t = t[t.articles >= 2].sort_values(["articles", "citations", "journal"], ascending=[False, False, True])
q = pd.read_csv(os.path.join(ROOT, "data", "reference", "journal_quartiles_sjr2025.csv"), dtype=str)
t = t.merge(q, on="journal", how="left", validate="one_to_one")
assert t.display_name.notna().all(), "journal missing from journal_quartiles_sjr2025.csv"
t["sjr_quartile_2025"] = t.sjr_quartile_2025.fillna("–")
t = t[["display_name", "articles", "percent", "citations", "h_index", "sjr_quartile_2025", "journal"]]

print("journals:", n_journals)
print(t.to_string(index=False))
assert n_journals == 101 and len(t) == 19
assert t.articles.max() == 5
assert t.set_index("journal").loc[["ANIMALS", "JOURNAL OF DAIRY SCIENCE"], "citations"].tolist() == [271, 127]
q1 = (t.sjr_quartile_2025 == "Q1").sum(); with_q = (t.sjr_quartile_2025 != "–").sum()
print(f"Q1: {q1} of {with_q} journals with an assigned quartile")
out = os.path.join(ROOT, "data", "derived", "table2_journals.csv")
t.to_csv(out, index=False)
print("written", out)
