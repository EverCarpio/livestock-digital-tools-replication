"""Country co-authorship edges (one edge per pair of countries per article)."""
from load import *
import itertools, networkx as nx
UK = {'ENGLAND', 'SCOTLAND', 'WALES', 'NORTH IRELAND', 'NORTHERN IRELAND', 'UNITED KINGDOM', 'UK'}
US = {'USA', 'UNITED STATES', 'UNITED STATES OF AMERICA'}
def norm(c):
    c = c.strip().upper().rstrip('.')
    if c in UK: return 'UNITED KINGDOM'
    if c in US: return 'UNITED STATES'
    return c
def edges(nm=True):
    rows = []
    for sr, y, x in M[['SR', 'year', 'country']].itertuples(index=False):
        cs = sorted({(norm(c) if nm else c.strip()) for c in str(x).split(';') if c.strip() and c.strip() != 'NAN'})
        for a, b in itertools.combinations(cs, 2): rows.append((a, b, sr, y))
    return pd.DataFrame(rows, columns=['from', 'to', 'SR', 'year'])
