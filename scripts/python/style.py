"""Shared figure style for Figures 1-6.

Every figure script imports this module, so typeface, type sizes, colours,
panel letters and export settings are defined in one place only.
Figures are drawn at the full text width of the journal template (17 cm).
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patheffects as pe

# ---------------------------------------------------------------- geometry
FIG_WIDTH = 6.69          # inches (17 cm)

# ------------------------------------------------------------ type sizes (pt)
FS_BASE = 8.0             # default text
FS_PANEL_TITLE = 9.0      # short title above panels (b), (c)
FS_AXIS_LABEL = 8.5       # axis labels
FS_TICK = 7.5             # tick labels
FS_LEGEND = 7.5           # legend entries
FS_LEGEND_TITLE = 8.0     # legend titles
FS_NODE_LABEL = 7.0       # node / bubble labels
FS_ANNOT = 7.0            # value labels and other annotations
FS_PANEL_LETTER = 10.0    # (a), (b), (c)

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Liberation Sans", "Arial", "Helvetica"],
    "font.size": FS_BASE,
    "axes.titlesize": FS_PANEL_TITLE,
    "axes.titleweight": "normal",
    "axes.labelsize": FS_AXIS_LABEL,
    "xtick.labelsize": FS_TICK,
    "ytick.labelsize": FS_TICK,
    "legend.fontsize": FS_LEGEND,
    "legend.title_fontsize": FS_LEGEND_TITLE,
    "legend.frameon": False,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.linewidth": 0.8,
    "lines.linewidth": 1.2,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "savefig.facecolor": "white",
    "savefig.transparent": False,
    "pdf.fonttype": 42,   # embed TrueType: text stays editable/searchable
    "svg.fonttype": "none",
})

# ------------------------------------------------------------------ colours
# Okabe & Ito (2008) colour-blind-safe palette, used in every figure.
OKABE_ITO = {
    "blue": "#0072B2", "orange": "#E69F00", "green": "#009E73",
    "purple": "#CC79A7", "skyblue": "#56B4E9", "vermillion": "#D55E00",
    "yellow": "#F0E442", "black": "#000000",
}
# Community colours (community 1, 2, 3, ... ranked by size), same in Figs 2-4.
COMMUNITY = [OKABE_ITO[k] for k in ("blue", "orange", "green", "purple", "skyblue")]
SERIES_NODES = OKABE_ITO["blue"]       # panel (c): new nodes
SERIES_EDGES = OKABE_ITO["vermillion"]  # panel (c): new edges
NEUTRAL = "#555555"                     # panel (b) lines
EDGE_GREY = "#9a9a9a"                   # network edges
BUBBLE = OKABE_ITO["skyblue"]           # Figs 5-6 bubbles
GUIDE = "#9a9a9a"                       # dashed mean lines, leader lines

HALO = [pe.withStroke(linewidth=2.2, foreground="white")]

# ------------------------------------------------------------ panel letters
PANEL_OFFSET_AXES = (-34, 8)   # points, from the top-left corner of a plot area
PANEL_OFFSET_NET = (0, -2)     # points, for network panels without axes


def panel(ax, letter, network=False):
    """Bold panel letter, same style and relative position in every figure."""
    off = PANEL_OFFSET_NET if network else PANEL_OFFSET_AXES
    ax.annotate(f"({letter})", xy=(0, 1), xycoords="axes fraction",
                xytext=off, textcoords="offset points",
                fontsize=FS_PANEL_LETTER, fontweight="bold",
                ha="left", va="bottom" if not network else "top",
                annotation_clip=False)


def pct_axis(ax):
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda y, _: "{:.0%}".format(y)))


def series_panel(ax, years, nodes, edges, node_label, edge_label):
    """Panel (c) of Figs 2-4: new nodes and edges as % of annual maximum."""
    ax.plot(years, nodes, marker="o", ms=3.5, color=SERIES_NODES, label=node_label)
    ax.plot(years, edges, marker="s", ms=3.2, color=SERIES_EDGES, label=edge_label)
    pct_axis(ax)
    ax.set_xticks(years)
    ax.set_xticklabels(years, rotation=45, ha="right")
    ax.set_xlabel("Year")
    ax.set_ylabel("% of annual maximum")
    ax.set_ylim(-0.03, 1.3)
    ax.set_yticks([0, .2, .4, .6, .8, 1])
    ax.set_title("Nodes and edges over time")
    ax.legend(loc="upper left", ncol=1, borderaxespad=0.1, handlelength=1.8)


def size_panel(ax, sizes, ylabel, title="Communities by size"):
    """Panel (b) of Figs 2-4: community sizes, ranked."""
    s = sorted(sizes)
    ax.plot(range(len(s)), s, marker="o", ms=3.5, color=NEUTRAL)
    ax.set_xticks(range(len(s)))
    ax.set_xticklabels([str(i) for i in range(len(s), 0, -1)])
    ax.set_xlabel("Community (ranked by size)")
    ax.set_ylabel(ylabel)
    ax.yaxis.set_major_locator(plt.MaxNLocator(integer=True))
    ax.set_title(title)


OUT_DIR = os.environ.get("FIG_OUT", os.path.join(os.path.dirname(__file__), "..", "..", "figures"))


def save(fig, n):
    """Write Figure_n.png (600 dpi, RGB, white background) and Figure_n.pdf (vector)."""
    os.makedirs(OUT_DIR, exist_ok=True)
    png = os.path.join(OUT_DIR, f"Figure_{n}.png")
    fig.savefig(png, dpi=600, facecolor="white")
    fig.savefig(os.path.join(OUT_DIR, f"Figure_{n}.pdf"), facecolor="white")
    # matplotlib writes RGBA PNGs; flatten to RGB on white
    from PIL import Image
    im = Image.open(png)
    if im.mode != "RGB":
        bg = Image.new("RGB", im.size, "white")
        bg.paste(im, mask=im.split()[-1] if im.mode == "RGBA" else None)
        bg.save(png, dpi=(600, 600))
