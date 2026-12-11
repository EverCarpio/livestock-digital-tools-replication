# Replication material: Digital tools for livestock management

Replication material for the article **"Digital tools for livestock management: A scientometric analysis and systematic review of channels, adoption and effects (2017–2026)"** by Ever Carpio-Meza, Jesús Andrés Martínez Torres, Cristian David Torres González and Juan Eduardo Suárez Herrón (Universidad Nacional de Colombia, Sede La Paz).

All bibliometric results and the six figures are computed in Python from the output of BibFusion 1.0.0, the tool used to merge the Scopus and Web of Science exports. Every script checks its results against the values reported in the article and stops if they differ.

Archived on Zenodo: https://doi.org/10.5281/zenodo.25078501

## Contents

```
.
├── README.md, LICENSE, CITATION.cff, .zenodo.json, requirements.txt, run_all.sh
├── appendices/
│   ├── Appendix_S1_Search_strategy.docx             # Scopus and WoS queries, dates and filters
│   ├── Appendix_S2_Screening_record.xlsx            # 268 screened records: decision, reason, borderline flag; sheet "Notes"
│   └── Appendix_S3_Codebook_and_coding_matrix.xlsx  # codebook and coding of the 135 included studies
├── data/
│   ├── thesaurus/
│   │   ├── keyword_thesaurus.csv        # keyword variants merged into a preferred term
│   │   ├── removed_terms.txt            # broad terms excluded from the thematic analysis
│   │   └── journal_title_merges.csv     # journal title variants merged in the journal network
│   ├── reference/journal_quartiles_sjr2025.csv  # SJR quartiles, 2025 edition, of the journals in Table 2
│   ├── derived/                         # tables written by the scripts (see below)
│   ├── hashes/SHA256SUMS.txt            # SHA-256 of the original exports and of the BibFusion output
│   └── logs/                            # BibFusion configuration, completion record and execution log
├── figures/                             # Figure_1 ... Figure_6, PNG (600 dpi, RGB) and vector PDF
└── scripts/python/
    ├── config.py, style.py              # paths, random seeds and shared figure style
    ├── load.py                          # reads the BibFusion output and keeps the 135 included articles
    ├── country.py, auth.py, journal.py  # country, author and journal networks
    ├── keywords.py, thematic.py         # keyword preparation, co-word clustering, centrality and density
    ├── performance_indicators.py        # sections 3.1–3.4, Table 1
    ├── table2_journals.py               # Table 2
    ├── fig1_annual_production.py        # Figure 1
    ├── fig2_country_network.py          # Figure 2
    ├── fig3_journal_network.py          # Figure 3
    ├── fig4_author_network.py           # Figure 4
    ├── fig5_thematic_map.py             # Figure 5
    ├── thematic_evolution.py            # thematic evolution, section 3.5
    ├── intellectual_base.py             # most shared references, section 3.5
    ├── fig6_coupling_map.py             # Figure 6
    └── robustness.py                    # analyses without the 27 borderline cases, Table 5
```

## Software

- Python 3.13; packages pinned in `requirements.txt` (pandas, NumPy, NetworkX, python-louvain, python-igraph, Matplotlib, Pillow, openpyxl).
- BibFusion 1.0.0 (revision ffda6561f812a2645c9fb234fa0536a798d694e3) to merge the Scopus and Web of Science exports and normalize authors, affiliations, journals and cited references.

## How to run

1. Rebuild the corpus and run BibFusion 1.0.0 on the exports (see "Rebuilding the corpus").
2. Point the scripts to the BibFusion output folder `all_data_wos_scopus/`:
   `export BIBFUSION_DIR=/path/to/all_data_wos_scopus`
   (alternatively, copy the folder to `data/bibfusion_output/all_data_wos_scopus/`).
3. `pip install -r requirements.txt`
4. `bash run_all.sh`

The figures are written to `figures/` and the result tables to `data/derived/`.

## Methods implemented in the scripts

**Corpus.** `load.py` keeps the 135 articles marked *Include* in Appendix S2 (`data/derived/screening_keys.csv` links each screening ID to its BibFusion key). The five Web of Science copies without DOI removed during the audit (`data/derived/audit_removed_records.csv`) are discarded first, so each article is represented by its retained record.

**Journals (Table 2).** Articles are grouped by the journal title recorded by BibFusion; titles that differ only in punctuation or spacing are treated as one journal (`journal.norm`), which gives 101 journals. Citations are those recorded in Scopus and Web of Science on the search date, and the h-index is computed within the corpus. Quartiles come from SCImago Journal Rank, 2025 edition (`data/reference/journal_quartiles_sjr2025.csv`).

**Country, journal and author networks (Figures 2–4).** NetworkX graphs; communities with the Louvain algorithm (python-louvain). The journal network links the journal of each included article to the journal of each reference it cites, using the references normalized by BibFusion; preprint servers are excluded and the main component is analysed (`journal.py`).

**Thematic map (Figure 5).** Author keywords and database-assigned keywords are combined, variants are merged with `keyword_thesaurus.csv`, the terms in `removed_terms.txt` are discarded and the 41 terms present in at least three documents are retained. Themes are the walktrap communities (igraph, four steps) of the co-occurrence network. Centrality and density follow Callon et al. (1991) on the association strength between terms, as implemented in bibliometrix 5.1.1 (`thematicMap`); see `thematic.py`.

**Thematic evolution.** The same 41 terms are clustered separately for 2017–2023 (64 articles) and 2024–2026 (71 articles), and themes of the two periods are linked by the share of terms they have in common.

**Bibliographic coupling (Figure 6).** Two articles are linked by the number of references they share; references cited by only one article are left out. Communities: walktrap (igraph, four steps). Centrality is the mean PageRank of the community's articles and impact the mean normalized citation score (citations divided by the mean citations of the included articles of the same year) of its articles with a score of at least 1, as in bibliometrix 5.1.1 (`couplingMap`).

## Random seeds

| Figure | Script | Step | Seed |
|---|---|---|---|
| 2 | fig2_country_network.py | order in which edges are inserted before Louvain | 23 |
| 2 | fig2_country_network.py | Louvain community detection | 42 |
| 2 | fig2_country_network.py | spring layout | 42 |
| 3 | fig3_journal_network.py | Louvain community detection | 42 |
| 4 | fig4_author_network.py | Louvain community detection | 42 |
| 1, 5, 6 | – | no random steps (walktrap and PageRank are deterministic) | – |

The seeds are set in `scripts/python/config.py`.

## Result tables in `data/derived/`

| File | Content |
|---|---|
| figure1_annual_production.csv | articles per year and database, citations per year |
| performance_indicators.csv | growth rate, citations per article, authorship and co-authorship indicators |
| first_author_countries.csv | articles and citations by first-author country (Table 1) |
| table2_journals.csv | journals with two or more articles: articles, citations, h-index in the corpus, SJR quartile (Table 2) |
| journal_network_nodes.csv | journals of the main component of the citation network: community, strength, degree |
| thematic_map_themes.csv, thematic_map_terms.csv | themes of Figure 5 with centrality and density, and their terms |
| thematic_evolution_themes.csv, thematic_evolution_links.csv | themes per period and links between periods |
| most_shared_references.csv | cited works shared by the most included articles |
| coupling_communities.csv, coupling_documents.csv | communities of Figure 6 and the articles in each one |
| robustness_without_borderline.csv | main results without the 27 borderline cases (Table 5) |
| screening_reverification.csv | screening decisions of the first author (R1) and of the subsequent logged re-verification by the AI assistant (R2), with the final decision for each of the 268 records; agreement 248 of 268, Cohen's κ = 0.85; the 20 discrepancies were resolved by the first author, who retained the R1 decisions |

## Rebuilding the corpus

The original exports (`scopus.csv`, 213 records; `wos.txt`, 188 records; 17 October 2026) cannot be redistributed under the Scopus and Web of Science licence terms. To rebuild the corpus:

1. Run the queries in Appendix S1 in Scopus and in the Web of Science Core Collection with the same filters.
2. Export the full records (Scopus CSV; WoS plain text, full record and cited references).
3. Run BibFusion 1.0.0 with the configuration in `data/logs/bibfusion_configuration.json`.
4. Compare your files with `data/hashes/SHA256SUMS.txt`. Because the databases are updated continuously, a later search may return slightly different records; Appendix S2 lists the DOI and title of the 268 screened records so that the corpus can be matched record by record.

## Licences

- Code (`scripts/`, `run_all.sh`): MIT licence (see `LICENSE`).
- Appendices, thesaurus, derived data and figures (`appendices/`, `data/`, `figures/`): Creative Commons Attribution 4.0 International (CC BY 4.0).

## Citation

If you use this material, please cite the article and the Zenodo archive (https://doi.org/10.5281/zenodo.25078501). The citation data are in `CITATION.cff` and in the "Cite this repository" button of GitHub.

## Contact

Ever Carpio-Meza, Universidad Nacional de Colombia, Sede La Paz, ecarpio@unal.edu.co
