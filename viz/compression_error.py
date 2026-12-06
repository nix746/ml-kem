import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import MaxNLocator

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from compress import compress, decompress  # noqa: E402
from params import Q  # noqa: E402

OUT = ROOT / "viz" / "out" / "fig3_compression.png"

D_VALUES = [1, 4, 5, 10, 11]
COLORS = {1: "tab:blue", 4: "tab:orange", 5: "tab:purple", 10: "tab:green", 11: "tab:red"}
ZOOM = (1000, 1020)

ALL_X = np.arange(Q)


def round_trip(d: int) -> np.ndarray:
    """Decompress_d(Compress_d(x)) for every x in Z_q."""
    return decompress(d, compress(d, ALL_X))


def signed_error(d: int) -> np.ndarray:
    """(x' - x) mod+- q: the error measured on the circle Z_q, in (-q/2, q/2]."""
    diff = (round_trip(d) - ALL_X) % Q
    return np.where(diff > Q // 2, diff - Q, diff)


def error_bound(d: int) -> int:
    """round(q / 2^(d+1)) in integer arithmetic: the largest possible compression error."""
    return (Q + (1 << d)) // (1 << (d + 1))


def without_wraps(y: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """x and y with a gap (NaN) wherever y jumps by more than q/2.

    Near x = q the round trip wraps around to 0 (on the circle Z_q, 3328 is next to 0). Breaking
    the line there avoids drawing a misleading vertical segment across the whole plot.
    """
    jumps = np.flatnonzero(np.abs(np.diff(y)) > Q // 2) + 1
    x_plot = np.insert(ALL_X.astype(float), jumps, np.nan)
    y_plot = np.insert(y.astype(float), jumps, np.nan)
    return x_plot, y_plot


def style(ax: plt.Axes) -> None:
    ax.grid(linestyle=":", color="gray", alpha=0.7)
    ax.set_axisbelow(True)


def draw_round_trip(ax: plt.Axes, d: int) -> None:
    """Staircase for one d; for d = 10 and 11 the steps are too small, so we zoom in."""
    if d < 10:
        ax.plot(ALL_X, ALL_X, linestyle="--", color="black", linewidth=1)
        ax.plot(*without_wraps(round_trip(d)), color=COLORS[d], linewidth=1.5)
        ax.set_xlim(0, Q - 1)
        ax.set_ylim(-120, Q + 50)
        ax.set_xticks([0, 1664, 3328])
        ax.set_yticks([0, 1664, 3328])
        ax.set_title(f"d = {d}: {1 << d} levels", fontsize=10)
    else:
        xs = np.arange(ZOOM[0], ZOOM[1] + 1)
        ax.plot(xs, xs, linestyle="--", color="black", linewidth=1)
        ax.step(xs, round_trip(d)[xs], where="mid", color=COLORS[d], linewidth=1.5)
        ax.set_xlim(*ZOOM)
        ax.set_ylim(ZOOM[0] - 2, ZOOM[1] + 2)
        ax.set_xticks(range(ZOOM[0], ZOOM[1] + 1, 10))
        ax.set_yticks(range(ZOOM[0], ZOOM[1] + 1, 10))
        ax.set_title(f"d = {d}: {1 << d} levels (zoom)", fontsize=10)
    ax.set_xlabel("x")
    style(ax)


def draw_error_histogram(ax: plt.Axes, d: int) -> None:
    error = signed_error(d)
    bound = error_bound(d)
    values, counts = np.unique(error, return_counts=True)
    edges = np.append(values, values[-1] + 1) - 0.5
    ax.stairs(counts, edges, fill=True, color=COLORS[d], alpha=0.85)
    ax.axhline(1 << d, linestyle=":", color="black", linewidth=1)
    ax.text(
        0,
        1.06 * (1 << d),
        f"$2^d$ = {1 << d} (once per level)",
        ha="center",
        va="bottom",
        fontsize=8,
        bbox={"boxstyle": "square,pad=0.15", "facecolor": "white", "edgecolor": "none"},
        zorder=4,
    )
    ax.yaxis.set_major_locator(MaxNLocator(nbins=4, integer=True))
    for sign in (1, -1):
        ax.axvline(sign * bound, linestyle="--", color="black", linewidth=1)
    ax.set_xlim(-1.3 * bound - 0.5, 1.3 * bound + 0.5)
    ax.set_ylim(0, 1.35 * (1 << d))
    if bound <= 2:
        ax.set_xticks(range(-bound, bound + 1))
    else:
        ax.set_xticks([-bound, 0, bound])
    ax.set_title(f"error bound ±{bound}", fontsize=10)
    ax.set_xlabel("error  x' − x  (mod± q)")
    ax.grid(axis="y", linestyle=":", color="gray", alpha=0.7)
    ax.set_axisbelow(True)

    print(
        f"d = {d:>2}: {1 << d:>4} levels, step q/2^d = {Q / (1 << d):8.2f}, "
        f"max |error| = {np.abs(error).max():>3}, bound = {bound:>3}, "
        f"each inner error value occurs {counts[1:-1].min()}–{counts[1:-1].max()} times"
    )


def main() -> None:
    fig, axes = plt.subplots(2, len(D_VALUES), figsize=(14, 6.8), height_ratios=[1.15, 1])

    for col, d in enumerate(D_VALUES):
        draw_round_trip(axes[0, col], d)
        draw_error_histogram(axes[1, col], d)
    axes[0, 0].set_ylabel("Decompress(Compress(x))")
    axes[1, 0].set_ylabel("number of x")

    fig.suptitle("Compression Error for d = 1, 4, 5, 10, 11 (all 3329 values of x)", fontsize=14)
    fig.tight_layout()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT, dpi=200)
    print(f"Saved {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
