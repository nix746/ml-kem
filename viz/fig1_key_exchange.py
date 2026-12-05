import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import to_rgb
from matplotlib.patches import FancyBboxPatch

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from params import ML_KEM_512, ML_KEM_768, ML_KEM_1024

OUT = ROOT / "viz" / "out" / "fig1_key_exchange.png"

VARIANTS = [ML_KEM_512, ML_KEM_768, ML_KEM_1024]
SHARED_KEY_SIZE = 32  # bytes, the same for every variant (FIPS 203)

COLOR_KEYGEN = "tab:blue"
COLOR_ENCAPS = "tab:orange"
COLOR_DECAPS = "tab:green"

ALICE_X, BOB_X = 0.22, 0.78
BOX_W, BOX_H = 0.26, 0.085


def sizes(attribute: str) -> str:
    """'800 / 1184 / 1568 B' for the given MLKEMParams attribute."""
    return " / ".join(str(getattr(p, attribute)) for p in VARIANTS) + " B"


def tint(color: str, strength: float = 0.18) -> tuple[float, float, float]:
    """An opaque light version of `color` (mixed with white), so lines behind it stay hidden."""
    return tuple(1 - strength * (1 - c) for c in to_rgb(color))


def box(ax: plt.Axes, x: float, y: float, title: str, detail: str, color: str) -> None:
    """A rounded box centred at (x, y) with an operation name and what it outputs."""
    ax.add_patch(
        FancyBboxPatch(
            (x - BOX_W / 2, y - BOX_H / 2),
            BOX_W,
            BOX_H,
            boxstyle="round,pad=0.008,rounding_size=0.015",
            facecolor=tint(color),
            edgecolor=color,
            linewidth=1.5,
            zorder=2,
        )
    )
    ax.text(x, y + 0.015, title, ha="center", va="center", fontsize=12, fontweight="bold", zorder=3)
    ax.text(x, y - 0.022, detail, ha="center", va="center", fontsize=9.5, zorder=3)


def message(ax: plt.Axes, y: float, left_to_right: bool, label: str, size: str) -> None:
    """A horizontal arrow between the parties with the message name above and its size below."""
    start, end = (ALICE_X, BOB_X) if left_to_right else (BOB_X, ALICE_X)
    ax.annotate(
        "",
        xy=(end, y),
        xytext=(start, y),
        arrowprops={"arrowstyle": "-|>", "color": "black", "linewidth": 1.5, "mutation_scale": 18},
    )
    mid = (ALICE_X + BOB_X) / 2
    ax.text(mid, y + 0.022, label, ha="center", va="bottom", fontsize=11)
    ax.text(mid, y - 0.022, size, ha="center", va="top", fontsize=10, color="dimgray")


def main() -> None:
    fig, ax = plt.subplots(figsize=(9, 7))
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    for x, name in ((ALICE_X, "Alice"), (BOB_X, "Bob")):
        ax.text(x, 0.93, name, ha="center", va="center", fontsize=14, fontweight="bold")
        ax.plot([x, x], [0.89, 0.14], linestyle=":", color="gray", linewidth=1, zorder=0)

    # 1. Alice generates a key pair; dk never leaves her
    box(ax, ALICE_X, 0.80, "KeyGen()", "outputs ek and dk", COLOR_KEYGEN)
    ax.text(
        ALICE_X,
        0.735,
        f"dk stays secret: {sizes('dk_size')}",
        ha="center",
        va="top",
        fontsize=9,
        color="dimgray",
        style="italic",
        bbox={"boxstyle": "square,pad=0.15", "facecolor": "white", "edgecolor": "none"},
        zorder=3,
    )

    # 2. ek goes to Bob
    message(ax, 0.64, True, "ek  (public encapsulation key)", sizes("ek_size"))

    # 3. Bob encapsulates
    box(ax, BOB_X, 0.52, "Encaps(ek)", "outputs K and c", COLOR_ENCAPS)

    # 4. c goes back to Alice
    message(ax, 0.40, False, "c  (ciphertext)", sizes("ct_size"))

    # 5. Alice decapsulates
    box(ax, ALICE_X, 0.28, "Decaps(dk, c)", "outputs K", COLOR_DECAPS)

    # 6. Both now hold the same shared secret
    for x in (ALICE_X, BOB_X):
        ax.text(
            x,
            0.10,
            f"K  ({SHARED_KEY_SIZE} B)",
            ha="center",
            va="center",
            fontsize=12,
            fontweight="bold",
            bbox={"boxstyle": "round,pad=0.4", "facecolor": "white", "edgecolor": "black"},
        )
    ax.text(
        0.5,
        0.10,
        "=  same shared secret  =",
        ha="center",
        va="center",
        fontsize=10,
        color="dimgray",
    )

    ax.set_title("ML-KEM Key Exchange: Alice ↔ Bob", fontsize=14)
    ax.text(
        0.5,
        0.015,
        "Sizes in bytes for ML-KEM-512 / ML-KEM-768 / ML-KEM-1024",
        ha="center",
        va="bottom",
        fontsize=9,
        color="dimgray",
    )

    fig.tight_layout()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT, dpi=200)
    print(f"Saved {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()