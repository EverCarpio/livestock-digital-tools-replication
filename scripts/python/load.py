"""Loads the BibFusion tables and keeps the 135 included articles (Appendix S2).

The five Web of Science copies removed during the audit are dropped first, so
that each included article is represented by its retained record."""
import os
import pandas as pd
from config import BIBFUSION_DIR, SCREENING_KEYS

D = BIBFUSION_DIR
if not os.path.isfile(os.path.join(D, "All_Articles.csv")):
    raise SystemExit(f"BibFusion output not found in {D}. Set BIBFUSION_DIR (see README).")
keys = pd.read_csv(SCREENING_KEYS)
INC = set(keys.loc[keys.Decision == "Include", "SR"])
assert len(INC) == 135
A = pd.read_csv(os.path.join(D, "All_Articles.csv"), low_memory=False)
# the five Web of Science copies without DOI removed in the audit (Appendix S2, sheet "Notes")
_aud = pd.read_csv(os.path.join(os.path.dirname(SCREENING_KEYS), "audit_removed_records.csv"))
_drop = A.SR.isin(_aud.SR) & (A["__source"] == "wos") & A.doi.isna() & \
    A["__is_main"].astype(str).str.lower().isin(["true", "1", "1.0"])
assert _drop.sum() == 5
A = A[~_drop]
M = A[A.SR.isin(INC) & (A["__is_main"].astype(str).str.lower().isin(["true", "1", "1.0"]))].drop_duplicates("SR")
assert len(M) == 135
CI = pd.read_csv(os.path.join(D, "All_Citation.csv"), low_memory=False)
