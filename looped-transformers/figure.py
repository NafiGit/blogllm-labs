"""Draw the figure for the post from results.json (written by looped.py)."""
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

r = json.load(open("results.json"))
BG, GOLD, TEAL, TXT, MUTED = "#07080c", "#FFD60A", "#2EC4B6", "#f2f2f2", "#9a9aa5"
plt.rcParams.update({"font.size": 12, "text.color": TXT, "axes.labelcolor": TXT,
                     "xtick.color": MUTED, "ytick.color": MUTED, "axes.edgecolor": MUTED})
fig = plt.figure(figsize=(12.8, 6.0), facecolor=BG)


def box(ax, x, y, w, h, label, color):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.04",
                                fc=BG, ec=color, lw=2))
    ax.text(x + w / 2, y + h / 2, label, ha="center", va="center", fontsize=11, color=TXT)


def arrow(ax, a, b, color=MUTED, style="-|>", rad=0.0):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle=style, mutation_scale=14, color=color, lw=1.6,
                                 connectionstyle=f"arc3,rad={rad}"))

# left: normal stack
ax = fig.add_axes([0.0, 0.0, 0.22, 1.0]); ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
ax.text(0.5, 0.95, "Normal stack", ha="center", fontsize=13, color=TXT, weight="bold")
ax.text(0.5, 0.905, "12 different blocks", ha="center", fontsize=10, color=MUTED)
ys = [0.18, 0.34, 0.50, 0.74]
for i, y in enumerate(ys):
    box(ax, 0.2, y, 0.6, 0.08, f"block {i + 1}" if i < 3 else "block 12", TEAL)
for a, b in [(0.26, 0.34), (0.42, 0.50)]:
    arrow(ax, (0.5, a + 0.01), (0.5, b - 0.01))
ax.text(0.5, 0.645, "...", ha="center", va="center", fontsize=14, color=MUTED)
box(ax, 0.2, 0.04, 0.6, 0.08, "prompt", MUTED)
arrow(ax, (0.5, 0.13), (0.5, 0.17))

# middle: looped
ax = fig.add_axes([0.22, 0.0, 0.24, 1.0]); ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
ax.text(0.5, 0.95, "Looped", ha="center", fontsize=13, color=GOLD, weight="bold")
ax.text(0.5, 0.905, "1 block, run K times", ha="center", fontsize=10, color=MUTED)
box(ax, 0.2, 0.45, 0.6, 0.14, "the same block", GOLD)
ax.text(0.5, 0.33, "+", ha="center", va="center", fontsize=20, color=GOLD)
box(ax, 0.2, 0.04, 0.6, 0.08, "prompt", MUTED)
arrow(ax, (0.5, 0.12), (0.5, 0.30))
arrow(ax, (0.5, 0.36), (0.5, 0.45))
arrow(ax, (0.8, 0.55), (0.56, 0.33), color=GOLD, rad=-0.9)
ax.text(0.96, 0.43, "K times", ha="center", va="center", fontsize=10, color=GOLD, rotation=90)
ax.text(0.04, 0.22, "prompt added\nback every\nloop", ha="left", fontsize=9, color=MUTED)
arrow(ax, (0.5, 0.59), (0.5, 0.75))
box(ax, 0.2, 0.75, 0.6, 0.08, "answer", MUTED)

# right: our curve
ax = fig.add_axes([0.53, 0.30, 0.44, 0.60], facecolor=BG)
ax.plot(r["sweep"], r["curve"], "-o", color=GOLD, lw=2.5, label="looped (1 block), trained with 12 loops")
ax.axhline(r["stack_12"], color=TEAL, ls="--", lw=2, label="normal stack (12 blocks), 1 pass")
ax.axhline(r["one_block"], color=MUTED, ls=":", lw=2, label="1 block, 1 pass")
ax.axvline(12, color=MUTED, lw=0.8, alpha=0.5)
ax.set_xscale("log", base=2); ax.set_xticks(r["sweep"]); ax.set_xticklabels(r["sweep"])
ax.set_yscale("log")
ax.set_xlabel("loops at test time"); ax.set_ylabel("test error (log scale, lower is better)")
ax.set_title("Our small CPU run: in-context linear regression", color=TXT, fontsize=13)
for s in ("top", "right"): ax.spines[s].set_visible(False)
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.16), ncol=2, facecolor=BG, edgecolor=MUTED, labelcolor=TXT, fontsize=10)
fig.savefig("loops.png", dpi=100, facecolor=BG)
print("wrote loops.png")
