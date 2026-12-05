
import sys
from math import comb
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # render to a file, no window needed
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from crypto_primitives import prf  # noqa: E402
from params import Q  # noqa: E402
from sampling import sample_poly_cbd  # noqa: E402

OUT = ROOT / "viz" / "out" / "fig2_cbd.png"

SEED = 2026  # fixed seed: the figure is identical on every run
NUM_SIGMAS = 4  # independent 32-byte seeds sigma
NUM_COUNTERS = 250  # PRF counters N = 0 .. 249 per seed -> 4 * 250 = 1000 polynomials
ETAS = [2, 3]

# Colours: matplotlib defaults, matching the other figures of the report.
BAR = "tab:blue"
THEORY = "black"


def centered(f: np.ndarray) -> np.ndarray:
    """Maps values from [0, Q) to the signed range (-Q/2, Q/2]: e.g. 3328 -> -1."""
    return np.where(f > Q // 2, f - Q, f)


def sample_coefficients(eta: int, rng: np.random.Generator) -> np.ndarray:
    """All coefficients of NUM_SIGMAS * NUM_COUNTERS polynomials sampled as in K-PKE."""
    polys = []
    for _ in range(NUM_SIGMAS):
        sigma = rng.bytes(32)
        for counter in range(NUM_COUNTERS):
            polys.append(sample_poly_cbd(eta, prf(eta, sigma, counter)))
    return centered(np.concatenate(polys))


def theory(eta: int) -> tuple[np.ndarray, np.ndarray]:
    """Values -eta..eta and their exact probabilities C(2 eta, eta + x) / 4^eta."""
    values = np.arange(-eta, eta + 1)
    probs = np.array([comb(2 * eta, eta + x) for x in values]) / 4**eta
    return values, probs


def draw_panel(ax: plt.Axes, eta: int, samples: np.ndarray) -> None:
    values, probs = theory(eta)
    counts = np.array([np.sum(samples == v) for v in values])
    freq = counts / samples.size

    ax.bar(values, freq, width=0.6, color=BAR, label="Sampled (sample_poly_cbd)", zorder=2)
    ax.scatter(
        values,
        probs,
        marker="_",
        s=900,
        linewidths=2,
        color=THEORY,
        label="Theory C(2η, η+x) / 4^η",
        zorder=3,
    )

    ax.set_title(f"η = {eta}", fontsize=12)
    ax.set_xticks(values)
    ax.set_xlabel("Coefficient value")
    ax.set_ylim(0, 0.42)
    ax.grid(axis="y", linestyle=":", color="gray", alpha=0.7, zorder=0)
    ax.set_axisbelow(True)

    # Summary for the report.
    print(
        f"\neta = {eta}: {samples.size} coefficients, mean {samples.mean():+.5f}, "
        f"variance {samples.var():.5f} (theory {eta / 2})"
    )
    print(f"{'value':>6} {'sampled':>9} {'theory':>9}")
    for v, f, p in zip(values, freq, probs, strict=True):
        print(f"{v:>6} {f:>9.5f} {p:>9.5f}")


def main() -> None:
    rng = np.random.default_rng(SEED)
    fig, axes = plt.subplots(1, len(ETAS), figsize=(10, 4.6), sharey=True)
    for ax, eta in zip(axes, ETAS, strict=True):
        draw_panel(ax, eta, sample_coefficients(eta, rng))
    axes[0].set_ylabel("Relative frequency")
    handles, labels = axes[0].get_legend_handles_labels()
    axes[1].legend(handles[::-1], labels[::-1], loc="upper right", fontsize=9)
    fig.suptitle(
        f"CBD Noise Distribution ({NUM_SIGMAS * NUM_COUNTERS} polynomials per η)", fontsize=14
    )
    fig.tight_layout()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT, dpi=200)
    print(f"\nSaved {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()