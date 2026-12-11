"""Figure 3. Journal citation network.

(a) journals with strength >= 10 among the ten strongest of each of the three
largest communities, and the links between them with two or more citations;
(b) community sizes; (c) new journals and citation links per year.
Network construction in journal.py.
"""
from journal import *
from style import *
from config import LAYOUT_SEED, ROOT
import numpy as np
from matplotlib.patches import Patch
from matplotlib.lines import Line2D

d, G, comm = network()
s = dict(G.degree(weight="weight"))
sizes = Counter(comm.values())
top3 = sorted(G, key=lambda n: -s[n])[:3]
print("citations:", len(d), "| citing articles:", d.SR.nunique())
print("main component:", G.number_of_nodes(), "journals,", G.number_of_edges(), "links,", len(sizes), "communities")
print("community sizes:", [sizes[i] for i in range(1, len(sizes) + 1)])
print("strongest:", [(n, s[n]) for n in top3])
# checks
assert d.SR.nunique() == 109
assert top3 == ["JOURNAL OF DAIRY SCIENCE", "COMPUTERS AND ELECTRONICS IN AGRICULTURE", "ANIMALS"]

# tables for the repository
nodes = pd.DataFrame(dict(journal=list(G), community=[comm[n] for n in G], strength=[s[n] for n in G],
                          degree=[G.degree(n) for n in G]))
nodes.sort_values(["community", "strength"], ascending=[True, False]).to_csv(
    os.path.join(ROOT, "data", "derived", "journal_network_nodes.csv"), index=False)

# ------------------------------------------------------------------ panel (a) selection
sel = []
for c in (1, 2, 3):
    m = sorted([n for n in G if comm[n] == c and s[n] >= 10], key=lambda n: -s[n])[:10]
    sel += m
H = nx.Graph(); H.add_nodes_from(sel)
H.add_weighted_edges_from(sorted((min(u, v), max(u, v), w) for u, v, w in G.subgraph(sel).edges(data="weight")))
H.remove_edges_from([(u, v) for u, v, w in H.edges(data="weight") if w < 2])
H.remove_nodes_from(list(nx.isolates(H)))

OVR = {"ANIMALS": "Animals", "PLOS ONE": "PLOS ONE", "MIS QUARTERLY": "MIS Quart",
       "SOUTH AFRICAN JOURNAL OF AGRICULTURAL EXTENSION": "S Afr J Agric Ext",
       "REVISTA DE ECONOMIA E SOCIOLOGIA RURAL": "Rev Econ Sociol Rural",
       "ANKARA UNIVERSITESI VETERINER FAKULTESI DERGISI": "Ankara Univ Vet Fak Derg",
       "REVISTA CIENTIFICA FACULTAD DE CIENCIAS VETERINARIAS": "Rev Cient FCV",
       "APPLIED SCIENCES": "Appl Sci", "ANIMALS BASEL": "Animals", "SENSORS": "Sensors", "AGRICULTURE": "Agriculture"}
lab = lambda n: OVR.get(n, short_name(n).replace("-Basel", ""))
COL = {i: COMMUNITY[i - 1] for i in (1, 2, 3)}
def size(x): return 60 if x < 25 else 140 if x < 50 else 260 if x < 100 else 420

fig = plt.figure(figsize=(FIG_WIDTH, 7.75))
outer = fig.add_gridspec(2, 1, height_ratios=[5.15, 2.2], hspace=0.17,
                         left=0.095, right=0.985, top=0.985, bottom=0.078)
top = outer[0].subgridspec(2, 1, height_ratios=[4.6, 0.55], hspace=0.06)
bot = outer[1].subgridspec(1, 2, wspace=0.34)
ax = fig.add_subplot(top[0]); ax.axis("off")
# each community on its own circle (nodes ordered by strength), labels placed radially
CENTRE = {1: np.array([-1.75, 0.5]), 2: np.array([1.75, 0.5]), 3: np.array([0.0, -1.2])}
RADIUS = 0.62
pos, outdir = {}, {}
for c in (1, 2, 3):
    m = sorted([n for n in H if comm[n] == c], key=lambda n: -s[n])
    start = {1: np.pi * 0.25, 2: np.pi * 0.75, 3: np.pi * 1.5}[c]
    for i, n in enumerate(m):
        t = start + 2 * np.pi * i / len(m)
        u = np.array([np.cos(t), np.sin(t)])
        pos[n] = CENTRE[c] + RADIUS * u; outdir[n] = u
ws = [H[u][v]["weight"] for u, v in H.edges()]
nx.draw_networkx_edges(H, pos, ax=ax, width=[0.4 + 0.12 * min(w, 30) for w in ws], edge_color=EDGE_GREY, alpha=0.55)
nl = list(H)
nx.draw_networkx_nodes(H, pos, ax=ax, nodelist=nl, node_size=[size(s[n]) for n in nl],
                       node_color=[COL[comm[n]] for n in nl], edgecolors="black", linewidths=0.5)
fig.canvas.draw(); bb = ax.get_window_extent(); ratio = bb.height / bb.width
ax.set_xlim(-3.45, 3.45); yc = -0.38; ax.set_ylim(yc - 3.45 * ratio, yc + 3.45 * ratio)
for n in nl:
    v = outdir[n]
    r = np.sqrt(size(s[n])) / 2 + 2.5
    ha = "left" if v[0] > 0.3 else "right" if v[0] < -0.3 else "center"
    va = "bottom" if v[1] > 0.3 else "top" if v[1] < -0.3 else "center"
    ax.annotate(lab(n), pos[n], xytext=(v[0] * r, v[1] * r), textcoords="offset points", ha=ha, va=va,
                fontsize=FS_NODE_LABEL, zorder=5, path_effects=HALO)
panel(ax, "a", network=True)
lg = fig.add_subplot(top[1]); lg.axis("off")
h1 = [Patch(facecolor=COL[i], edgecolor="black", lw=0.4, label=str(i)) for i in (1, 2, 3)]
h2 = [Line2D([], [], marker="o", ls="", mfc="#bbbbbb", mec="black", mew=0.5, ms=np.sqrt(size(x)), label=l)
      for x, l in [(10, "10–24"), (30, "25–49"), (60, "50–99"), (200, "≥ 100")]]
h3 = [Line2D([], [], color=EDGE_GREY, lw=0.4 + 0.12 * w, label=str(w)) for w in (2, 10, 30)]
h3[-1].set_label("≥ 30")
for hs, t, x, cs in [(h1, "Community", 0.0, 0.9), (h2, "Strength (citations)", 0.27, 1.3), (h3, "Citations", 0.76, 0.8)]:
    l = lg.legend(handles=hs, title=t, ncol=len(hs), loc="center left", bbox_to_anchor=(x, 0.5),
                  handletextpad=0.5 if t == 'Community' else 0.75, columnspacing=cs, borderaxespad=0)
    l._legend_box.align = "left"; l._legend_box.sep = 9; lg.add_artist(l)
axb = fig.add_subplot(bot[0, 0])
size_panel(axb, list(sizes.values()), "Number of journals"); panel(axb, "b")
yrs = list(range(2017, 2027))
e = d[d.source != d.target]
ecount = e.groupby("year").size(); ep = ecount / ecount.max()
ap = pd.concat([e[["source", "year"]].rename(columns={"source": "j"}), e[["target", "year"]].rename(columns={"target": "j"})])
ncount = ap.groupby("j").year.min().value_counts(); npct = ncount / ncount.max()
axc = fig.add_subplot(bot[0, 1])
series_panel(axc, yrs, [npct.get(y, 0) for y in yrs], [ep.get(y, 0) for y in yrs],
             "New journals (nodes)", "Citation links (edges)")
panel(axc, "c")
print("panel (a):", H.number_of_nodes(), "journals,", H.number_of_edges(), "links")
print("nodes%", {y: round(float(npct.get(y, 0)), 2) for y in yrs})
print("edges%", {y: round(float(ep.get(y, 0)), 2) for y in yrs})
save(fig, 3)
