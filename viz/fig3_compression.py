import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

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


def draw_round_trip(ax: plt.Axes) -> None:
    ax.plot(ALL_X, ALL_X, linestyle="--", color="black", linewidth=1, label="y = x (no loss)")
    for d in D_VALUES:
        ax.plot(*without_wraps(round_trip(d)), color=COLORS[d], linewidth=1.5, label=f"d = {d}")
    ax.set_xlim(0, Q - 1)
    ax.set_ylim(-120, Q + 50)  # a little room below 0, so the levels at y = 0 stay visible
    ax.set_xlabel("x (original coefficient)")
    ax.set_ylabel("Decompress(Compress(x))")
    ax.set_title("Round trip through compression")
    ax.legend(loc="upper left", fontsize=9)
    style(ax)

    # Inset: d = 10 and d = 11 are too fine to see at full scale.
    inset = ax.inset_axes([0.62, 0.14, 0.35, 0.32])
    xs = np.arange(ZOOM[0], ZOOM[1] + 1)
    inset.plot(xs, xs, linestyle="--", color="black", linewidth=1)
    for d in (10, 11):
        inset.step(xs, round_trip(d)[xs], where="mid", color=COLORS[d], linewidth=1.5)
    inset.set_xlim(*ZOOM)
    inset.set_ylim(ZOOM[0] - 2, ZOOM[1] + 2)
    inset.set_title(f"zoom: x = {ZOOM[0]}–{ZOOM[1]}", fontsize=8)
    inset.set_xticks(range(ZOOM[0], ZOOM[1] + 1, 5))
    inset.set_yticks(range(ZOOM[0], ZOOM[1] + 1, 5))
    inset.tick_params(labelsize=7)
    style(inset)
    ax.indicate_inset_zoom(inset, edgecolor="gray")


def draw_error(ax: plt.Axes, d: int) -> None:
    error = signed_error(d)
    bound = error_bound(d)
    # Points, not a line: for d = 10 and 11 the error jumps between a few integers at every x,
    # and a connecting line would fill the panel.
    ax.plot(ALL_X, error, linestyle="none", marker=".", markersize=1.5, color=COLORS[d])
    for sign in (1, -1):
        ax.axhline(sign * bound, linestyle="--", color="black", linewidth=1, zorder=3)
    ax.set_xlim(0, Q - 1)
    ax.set_ylim(-1.35 * bound, 1.35 * bound)
    ax.set_title(f"d = {d}\nmax |error| {np.abs(error).max()}, bound ±{bound}", fontsize=10)
    ax.set_xlabel("x")
    style(ax)

    print(
        f"d = {d:>2}: {1 << d:>4} levels, step q/2^d = {Q / (1 << d):8.2f}, "
        f"max |error| = {np.abs(error).max():>3}, bound = {bound:>3}"
    )


def main() -> None:
    fig = plt.figure(figsize=(13, 8.5))
    grid = fig.add_gridspec(2, len(D_VALUES), height_ratios=[1.6, 1])

    draw_round_trip(fig.add_subplot(grid[0, :]))
    for col, d in enumerate(D_VALUES):
        ax = fig.add_subplot(grid[1, col])
        draw_error(ax, d)
        if col == 0:
            ax.set_ylabel("error  x' − x  (mod± q)")

    fig.suptitle("Compression Error for d = 1, 4, 5, 10, 11 (all 3329 values of x)", fontsize=14)
    fig.tight_layout()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT, dpi=200)
    print(f"Saved {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
