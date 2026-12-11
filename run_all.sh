#!/usr/bin/env bash
# Recomputes all results and figures from the BibFusion output.
# Set BIBFUSION_DIR to your all_data_wos_scopus/ folder first (see README).
set -e
export PYTHONHASHSEED=0   # identical drawing order of nodes and labels in every run
cd "$(dirname "$0")/scripts/python"
for s in performance_indicators table2_journals fig1_annual_production fig2_country_network fig3_journal_network \
         fig4_author_network fig5_thematic_map thematic_evolution intellectual_base fig6_coupling_map robustness; do
    echo "== $s"
    python "$s.py"
done
