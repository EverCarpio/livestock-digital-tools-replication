"""Figure 2. International co-authorship network of countries.

(a) network, (b) community sizes, (c) new countries and links per year.
Data: BibFusion output filtered to the 135 included articles.
"""
from country import *
from style import *
from config import LOUVAIN_SEED, LAYOUT_SEED, EDGE_ORDER_SEED
import numpy as np, random
import community.community_louvain as cl
from collections import Counter
from matplotlib.patches import Patch
from matplotlib.lines import Line2D

E = edges().drop_duplicates(['from', 'to', 'SR', 'year'])
W = E.groupby(['from', 'to']).SR.nunique().reset_index(name='Weight')
G = nx.from_pandas_edgelist(W, 'from', 'to', 'Weight')
# checks against the article
assert (G.number_of_nodes(), G.number_of_edges()) == (37, 83)
assert round(nx.density(G), 3) == 0.125 and E.SR.nunique() == 36
# Louvain on the same graph with a fixed edge-insertion order and seed (reproduces the published partition)
ed = list(W.itertuples(index=False)); random.Random(EDGE_ORDER_SEED).shuffle(ed)
H = nx.Graph()
for a, b, w in ed: H.add_edge(a, b, Weight=w)
part = cl.best_partition(H, random_state=LOUVAIN_SEED)
sizes = Counter(part.values()); order = [c for c, _ in sizes.most_common()]
comm = {n: order.index(c) + 1 for n, c in part.items()}
assert sorted(sizes.values(), reverse=True) == [11, 10, 9, 7]
assert {n for n in comm if comm[n] == 1} >= {'FRANCE', 'SENEGAL', 'ETHIOPIA', 'KENYA', 'UGANDA', 'EGYPT'}
assert {n for n in comm if comm[n] == 2} == {'BANGLADESH', 'BELGIUM', 'COSTA RICA', 'IRELAND', 'MEXICO', 'NETHERLANDS', 'NORWAY', 'SWEDEN', 'TANZANIA', 'UNITED KINGDOM'}
deg = dict(G.degree()); assert deg['UNITED KINGDOM'] == 13 and deg['UNITED STATES'] == 10

NAME = {'TURKEY': 'Türkiye', 'UNITED STATES': 'United States', 'UNITED KINGDOM': 'United Kingdom'}
lab = lambda n: NAME.get(n, n.title())
COL = {i: COMMUNITY[i - 1] for i in range(1, 5)}
def size(d): return 70 if d <= 2 else 150 if d <= 5 else 260 if d <= 8 else 400

fig = plt.figure(figsize=(FIG_WIDTH, 7.75))
outer = fig.add_gridspec(2, 1, height_ratios=[5.15, 2.2], hspace=0.17,
                         left=0.095, right=0.985, top=0.985, bottom=0.078)
top = outer[0].subgridspec(2, 1, height_ratios=[4.45, 0.7], hspace=0.06)
bot = outer[1].subgridspec(1, 2, wspace=0.34)
ax = fig.add_subplot(top[0]); ax.axis('off')
pos0 = nx.spring_layout(G, seed=LAYOUT_SEED, k=2.4 / np.sqrt(G.number_of_nodes()), iterations=500)
pos = nx.kamada_kawai_layout(G, pos=pos0)
pos = nx.spring_layout(G, pos=pos, seed=LAYOUT_SEED, k=3.2 / np.sqrt(G.number_of_nodes()), iterations=60)
nx.draw_networkx_edges(G, pos, ax=ax, width=[0.6 + 0.9 * (G[u][v]['Weight'] - 1) for u, v in G.edges()],
                       edge_color=EDGE_GREY, alpha=0.7)
nodes = list(G.nodes())
nx.draw_networkx_nodes(G, pos, ax=ax, nodelist=nodes, node_size=[size(deg[n]) for n in nodes],
                       node_color=[COL[comm[n]] for n in nodes], edgecolors='black', linewidths=0.5)
xs = np.array([p[0] for p in pos.values()]); ys = np.array([p[1] for p in pos.values()])
ax.set_xlim(xs.min() - 0.13 * np.ptp(xs), xs.max() + 0.13 * np.ptp(xs))
ax.set_ylim(ys.min() - 0.04 * np.ptp(ys), ys.max() + 0.05 * np.ptp(ys))
# label direction: away from the neighbours' centroid, with manual overrides in the dense centre
OVR = {'NETHERLANDS': (0.35, -1), 'SWEDEN': (1, -0.25), 'NORWAY': (0, 1), 'BELGIUM': (-0.6, -1),
       'TANZANIA': (1, 0.2), 'INDIA': (0, -1), 'UGANDA': (1, 0.1), 'CANADA': (-0.7, 1),
       'UNITED KINGDOM': (0.1, 1), 'IRELAND': (0, -1)}
EXTRA = {'NETHERLANDS': 3.5, 'SWEDEN': 2.5}   # extra distance (points) to clear neighbouring nodes
for n in nodes:
    p = np.array(pos[n]); nb = np.array([pos[m] for m in G.neighbors(n)]).mean(0)
    v = p - nb; v = v / (np.linalg.norm(v) + 1e-9)
    if n in OVR: v = np.array(OVR[n], float); v = v / np.linalg.norm(v)
    r = np.sqrt(size(deg[n])) / 2 + 1.5 + EXTRA.get(n, 0)
    ha = 'left' if v[0] > 0.35 else 'right' if v[0] < -0.35 else 'center'
    va = 'bottom' if v[1] > 0.35 else 'top' if v[1] < -0.35 else 'center'
    ax.annotate(lab(n), pos[n], xytext=(v[0] * r, v[1] * r), textcoords='offset points', ha=ha, va=va,
                fontsize=FS_NODE_LABEL, zorder=5, path_effects=HALO)
panel(ax, 'a', network=True)
# legend
lg = fig.add_subplot(top[1]); lg.axis('off')
h1 = [Patch(facecolor=COL[i], edgecolor='black', lw=0.4, label=str(i)) for i in range(1, 5)]
h2 = [Line2D([], [], marker='o', ls='', mfc='#bbbbbb', mec='black', mew=0.5, ms=np.sqrt(size(d)), label=l)
      for d, l in [(1, '1–2'), (4, '3–5'), (7, '6–8'), (10, '≥ 9')]]
h3 = [Line2D([], [], color=EDGE_GREY, lw=0.6 + 0.9 * (w - 1), label=str(w)) for w in (1, 2)]
for hs, t, x, cs in [(h1, 'Community', 0.0, 0.9), (h2, 'Degree (partner countries)', 0.31, 1.3), (h3, 'Shared articles', 0.80, 0.9)]:
    l = lg.legend(handles=hs, title=t, ncol=len(hs), loc='center left', bbox_to_anchor=(x, 0.5),
                  handletextpad=0.5 if t == 'Community' else 0.75, columnspacing=cs, borderaxespad=0)
    l._legend_box.align = 'left'; l._legend_box.sep = 9; lg.add_artist(l)
# (b)
axb = fig.add_subplot(bot[0, 0])
size_panel(axb, list(sizes.values()), 'Number of countries'); panel(axb, 'b')
# (c)
yrs = list(range(2017, 2027))
f = E[E['from'] != E['to']]
ecount = f.groupby('year').size(); ep = ecount / ecount.max()
co = pd.concat([f[['from', 'year']].rename(columns={'from': 'CO'}),
                E[['to', 'year']].rename(columns={'to': 'CO'})]).drop_duplicates()
ncount = co.groupby('CO').year.min().value_counts(); npct = ncount / ncount.max()
axc = fig.add_subplot(bot[0, 1])
series_panel(axc, yrs, [npct.get(y, 0) for y in yrs], [ep.get(y, 0) for y in yrs],
             'New countries (nodes)', 'Links (edges)')
panel(axc, 'c')
print('communities', sorted(sizes.values(), reverse=True))
print('nodes%', {y: round(float(npct.get(y, 0)), 2) for y in yrs})
print('edges%', {y: round(float(ep.get(y, 0)), 2) for y in yrs})
save(fig, 2)
