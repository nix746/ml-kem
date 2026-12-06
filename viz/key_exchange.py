import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import to_rgb
from matplotlib.patches import FancyBboxPatch, Rectangle

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from params import ML_KEM_512, ML_KEM_768, ML_KEM_1024  # noqa: E402

OUT = ROOT / "viz" / "out" / "fig1_key_exchange.png"

VARIANTS = [ML_KEM_512, ML_KEM_768, ML_KEM_1024]
SHARED_KEY_SIZE = 32  # bytes, the same for every variant (FIPS 203)


COLOR_KEYGEN = "tab:blue"
COLOR_ENCAPS = "tab:orange"
COLOR_DECAPS = "tab:green"
INK = "#222222"
MUTED = "#666666"
SECRET = "#b03030"
CHANNEL = "#eeeeee"

ALICE_X, BOB_X = 0.20, 0.80
CHANNEL_LEFT, CHANNEL_RIGHT = 0.36, 0.64
OP_W, OP_H = 0.24, 0.075


def tint(color: str, strength: float = 0.15) -> tuple[float, float, float]:
    """An opaque light version of `color` (mixed with white)."""
    return tuple(1 - strength * (1 - c) for c in to_rgb(color))


def rounded_box(ax, x, y, w, h, face, edge, lw=1.4, z=2):
    ax.add_patch(
        FancyBboxPatch(
            (x - w / 2, y - h / 2),
            w,
            h,
            boxstyle="round,pad=0,rounding_size=0.012",
            facecolor=face,
            edgecolor=edge,
            linewidth=lw,
            zorder=z,
        )
    )


def step_badge(ax, x, y, number):
    """A small numbered circle that gives the order of the steps."""
    ax.add_patch(plt.Circle((x, y), 0.017, facecolor=INK, edgecolor="none", zorder=4))
    ax.text(
        x,
        y,
        str(number),
        ha="center",
        va="center",
        fontsize=9,
        color="white",
        fontweight="bold",
        zorder=5,
    )


def operation(ax, x, y, number, name, output, color):
    """A party's local computation: coloured box, step number, name and outputs."""
    rounded_box(ax, x, y, OP_W, OP_H, tint(color), color)
    step_badge(ax, x - OP_W / 2, y + OP_H / 2, number)
    ax.text(
        x,
        y + 0.014,
        name,
        ha="center",
        va="center",
        fontsize=12,
        fontweight="bold",
        color=INK,
        zorder=3,
    )
    ax.text(x, y - 0.018, output, ha="center", va="center", fontsize=9.5, color=MUTED, zorder=3)


def message(ax, y, number, left_to_right, name, description):
    """An arrow across the public channel with the message name above and its meaning below."""
    start, end = (ALICE_X + OP_W / 2, BOB_X - OP_W / 2)
    if not left_to_right:
        start, end = end, start
    ax.annotate(
        "",
        xy=(end, y),
        xytext=(start, y),
        arrowprops={"arrowstyle": "-|>", "color": INK, "linewidth": 1.6, "mutation_scale": 16},
        zorder=3,
    )
    mid = (ALICE_X + BOB_X) / 2
    ax.text(
        mid,
        y + 0.018,
        name,
        ha="center",
        va="bottom",
        fontsize=12,
        fontweight="bold",
        color=INK,
        zorder=3,
    )
    ax.text(mid, y - 0.016, description, ha="center", va="top", fontsize=9, color=MUTED, zorder=3)
    step_badge(ax, start + (0.03 if left_to_right else -0.03), y + 0.03, number)


def secret_note(ax, x, y, text):
    """Text in the secret colour, marking data that stays with its owner."""
    ax.text(
        x,
        y,
        text,
        ha="center",
        va="center",
        fontsize=9.5,
        color=SECRET,
        fontweight="bold",
        bbox={"boxstyle": "square,pad=0.2", "facecolor": "white", "edgecolor": "none"},
        zorder=3,
    )


def draw_diagram(ax):
    ax.set_xlim(0, 1)
    ax.set_ylim(0.03, 0.975)
    ax.axis("off")

    ax.add_patch(
        Rectangle(
            (CHANNEL_LEFT, 0.04),
            CHANNEL_RIGHT - CHANNEL_LEFT,
            0.84,
            facecolor=CHANNEL,
            edgecolor="none",
            zorder=0,
        )
    )
    ax.text(
        0.5,
        0.855,
        "public channel\n(seen by an eavesdropper)",
        ha="center",
        va="center",
        fontsize=9,
        color=MUTED,
        style="italic",
    )

    # Parties: header boxes and lifelines (time flows downwards).
    for x, name in ((ALICE_X, "Alice"), (BOB_X, "Bob")):
        rounded_box(ax, x, 0.935, 0.16, 0.06, INK, INK, z=3)
        ax.text(
            x,
            0.935,
            name,
            ha="center",
            va="center",
            fontsize=13,
            fontweight="bold",
            color="white",
            zorder=4,
        )
        ax.plot([x, x], [0.905, 0.06], color="#bbbbbb", linewidth=1.2, zorder=1)

    operation(ax, ALICE_X, 0.78, 1, "KeyGen()", "→ ek, dk", COLOR_KEYGEN)
    secret_note(ax, ALICE_X, 0.715, "dk kept secret")

    message(ax, 0.62, 2, True, "ek", "encapsulation key (public)")

    operation(ax, BOB_X, 0.48, 3, "Encaps(ek)", "→ K, c", COLOR_ENCAPS)
    secret_note(ax, BOB_X, 0.415, "K kept secret")

    message(ax, 0.33, 4, False, "c", "ciphertext (public)")

    operation(ax, ALICE_X, 0.19, 5, "Decaps(dk, c)", "→ K", COLOR_DECAPS)

    # Result: the same shared secret on both sides.
    for x in (ALICE_X, BOB_X):
        rounded_box(ax, x, 0.075, 0.13, 0.05, "white", SECRET, lw=1.6, z=3)
        ax.text(
            x,
            0.075,
            "K",
            ha="center",
            va="center",
            fontsize=13,
            fontweight="bold",
            color=SECRET,
            zorder=4,
        )
    ax.annotate(
        "",
        xy=(BOB_X - 0.075, 0.075),
        xytext=(ALICE_X + 0.075, 0.075),
        arrowprops={"arrowstyle": "<->", "color": SECRET, "linewidth": 1.2, "linestyle": "--"},
        zorder=2,
    )
    ax.text(
        0.5,
        0.093,
        "identical shared secret",
        ha="center",
        va="bottom",
        fontsize=9.5,
        color=SECRET,
        zorder=3,
    )


def draw_size_table(ax):
    ax.axis("off")
    rows = [
        ("ek", "encapsulation key", "public", [p.ek_size for p in VARIANTS]),
        ("dk", "decapsulation key", "secret", [p.dk_size for p in VARIANTS]),
        ("c", "ciphertext", "public", [p.ct_size for p in VARIANTS]),
        ("K", "shared secret", "secret", [SHARED_KEY_SIZE] * len(VARIANTS)),
    ]
    header = ["", "", "", *[p.name for p in VARIANTS]]
    cells = [[short, long, kind, *(f"{v} B" for v in values)] for short, long, kind, values in rows]
    table = ax.table(
        cellText=cells,
        colLabels=header,
        loc="center",
        cellLoc="center",
        colWidths=[0.07, 0.24, 0.1, 0.19, 0.19, 0.19],
    )
    table.auto_set_font_size(False)
    table.set_fontsize(10)
    table.scale(1, 1.45)
    for (row, col), cell in table.get_celld().items():
        cell.set_edgecolor("#cccccc")
        cell.set_linewidth(0.8)
        if row == 0:
            cell.set_facecolor("#f2f2f2")
            cell.get_text().set_fontweight("bold")
            if col < 3:
                cell.set_edgecolor("white")
                cell.set_facecolor("white")
        elif col == 0:
            cell.get_text().set_fontweight("bold")
        elif col == 2:
            kind = cell.get_text().get_text()
            cell.get_text().set_color(SECRET if kind == "secret" else MUTED)
            cell.get_text().set_style("italic")
        if col == 1 and row > 0:
            cell.get_text().set_horizontalalignment("left")
            cell.PAD = 0.04


def main() -> None:
    fig = plt.figure(figsize=(9, 9.2))
    grid = fig.add_gridspec(2, 1, height_ratios=[4.2, 1])
    draw_diagram(fig.add_subplot(grid[0]))
    draw_size_table(fig.add_subplot(grid[1]))
    fig.suptitle("ML-KEM Key Exchange Between Alice and Bob", fontsize=14, y=0.985)
    fig.subplots_adjust(left=0.03, right=0.97, top=0.95, bottom=0.02, hspace=0.04)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT, dpi=200)
    print(f"Saved {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
