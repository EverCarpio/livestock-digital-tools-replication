"""Paths and the random seed used by all analysis scripts.

BIBFUSION_DIR must point to the folder `all_data_wos_scopus/` produced by
BibFusion 1.0.0 from your own Scopus and WoS exports (see README, section
"Rebuilding the corpus"). It is not distributed with this repository.
"""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
BIBFUSION_DIR = os.environ.get(
    "BIBFUSION_DIR", os.path.join(ROOT, "data", "bibfusion_output", "all_data_wos_scopus"))
SCREENING_KEYS = os.path.join(ROOT, "data", "derived", "screening_keys.csv")

# Louvain seed and layout seed. These values reproduce the communities and
# layouts of Figures 2-4 (see README, section "Random seeds").
LOUVAIN_SEED = 42
LAYOUT_SEED = 42
EDGE_ORDER_SEED = 23   # Figure 2 only: order in which edges are inserted before Louvain
