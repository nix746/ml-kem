"""Report Fig. 6a and 6b (plan item 5): where the decryption error comes from.

The receiver computes w = v - s^T u. Writing out u and v, the large terms with
the public matrix A cancel, and what is left is the message mu plus five small
error terms (DERIVATION below). They are measured on real encryptions.

Three figures:
    fig_ingredients(params)   the five error terms side by side
    fig_total(params)         their sum against the limit q/4 = 832
    fig_noise_slider(params)  live: multiply the errors e, e1, e2 by a factor and
                              watch the error grow until bits are decoded wrong

Usage:
    python viz/decryption_noise.py              saves PNGs (ML-KEM-768) to viz/out/
    python viz/decryption_noise.py 512 --show   opens the figures (with the live slider)
"""

import sys
from functools import cache
from pathlib import Path

import kpke_internals
import matplotlib.pyplot as plt
import numpy as np
from circle import Q, plot_on_circle, setup_zq_circle
from matplotlib.widgets import Slider

from params import ML_KEM_512, ML_KEM_768, ML_KEM_1024

VARIANTS = {"512": ML_KEM_512, "768": ML_KEM_768, "1024": ML_KEM_1024}
RUNS = 100
SLIDER_MESSAGES = 8
SLIDER_MAX = 40
OUT = Path(__file__).parent / "out"

LABELS = {
    "e^T y": "key noise e  x  encryption noise y",
    "-s^T e1": "secret key s  x  encryption noise e1",
    "e2": "encryption noise e2",
    "rounding of v": "rounding: v sent with dv bits",
    "-s^T (rounding of u)": "secret key s  x  rounding of u",
}

DERIVATION = """\
Key generation:  t = A s + e
Encryption:      u = A^T y + e1
                 v = t^T y + e2 + mu
Decryption:      w = v - s^T u
                   = (s^T A^T y + e^T y + e2 + mu) - (s^T A^T y + s^T e1)
                   = mu + e^T y - s^T e1 + e2        the big parts with A cancel
                     + rounding errors (u and v are sent with only du and dv bits)"""


@cache
def collect(name, runs=RUNS):
    """The five error terms from `runs` encryptions, each as one long array."""
    params = VARIANTS[name]
    rng = np.random.default_rng(0)
    parts = {key: [] for key in LABELS}
    for _ in range(runs):
        r = kpke_internals.run(params, rng.bytes(32), rng.bytes(32), rng.bytes(32))
        for key in LABELS:
            parts[key].append(r["parts"][key])
    return {key: np.concatenate(values) for key, values in parts.items()}


def short_name(params):
    return params.name.removeprefix("ML-KEM-")


def fig_ingredients(params):
    """The five error terms as horizontal violins on one axis."""
    parts = collect(short_name(params))
    keys = list(LABELS)[::-1]  # first term at the top

    fig, ax = plt.subplots(figsize=(12, 6.5))
    violins = ax.violinplot(
        [parts[k] for k in keys], orientation="horizontal", showextrema=False, widths=0.85
    )
    for body in violins["bodies"]:
        body.set_facecolor("tab:blue")
        body.set_alpha(0.6)
    for i, key in enumerate(keys, start=1):
        largest = int(np.abs(parts[key]).max())
        ax.plot([-largest, largest], [i, i], color="black", linewidth=1)
        ax.text(150, i, f"up to ±{largest}", va="center", fontsize=11)
    ax.set_yticks(range(1, len(keys) + 1), [f"{LABELS[k]}\n({k})" for k in keys])
    ax.set_xlim(-150, 200)
    ax.axvline(0, color="gray", linewidth=0.5)
    ax.set_xlabel("size of the error term")
    ax.set_title(
        f"{params.name}: five small error sources inside w = mu + error\n"
        f"(measured on {RUNS} encryptions, {len(parts['e2'])} numbers each)",
        fontsize=14,
    )
    fig.tight_layout()
    return fig


def draw_total(ax, total, title):
    """Histogram of the total error with the regions where a bit is decoded wrong."""
    ax.hist(total, bins=np.arange(-Q // 2, Q // 2 + 1, 20), color="tab:purple")
    ax.axvspan(-Q // 2, -Q // 4, color="tab:red", alpha=0.15)
    ax.axvspan(Q // 4, Q // 2, color="tab:red", alpha=0.15)
    ax.axvline(-Q // 4, color="tab:red", linestyle="--")
    ax.axvline(Q // 4, color="tab:red", linestyle="--")
    ax.text(
        -Q * 3 // 8,
        ax.get_ylim()[1] * 0.9,
        "bit decoded\nwrong",
        ha="center",
        va="top",
        color="tab:red",
        fontsize=11,
    )
    ax.text(
        Q * 3 // 8,
        ax.get_ylim()[1] * 0.9,
        "bit decoded\nwrong",
        ha="center",
        va="top",
        color="tab:red",
        fontsize=11,
    )
    ax.set_xlim(-Q // 2, Q // 2)
    ax.set_xticks(
        [-Q // 2, -Q // 4, 0, Q // 4, Q // 2], ["-q/2", "-q/4 = -832", "0", "q/4 = 832", "q/2"]
    )
    ax.set_xlabel("total error = w - mu")
    ax.set_ylabel("how many numbers")
    ax.set_title(title, fontsize=13)


def fig_total(params):
    """The sum of the five terms against the limit."""
    total = sum(collect(short_name(params)).values())
    largest = int(np.abs(total).max())
    fig, ax = plt.subplots(figsize=(12, 5.5))
    draw_total(
        ax,
        total,
        f"{params.name}: all five together. Largest error {largest}, "
        f"limit {Q // 4}: no bit was ever decoded wrong",
    )
    fig.tight_layout()
    return fig


def fig_noise_slider(params):
    """Live: the slider multiplies the errors e, e1, e2 (s and y stay as they are)."""
    rng = np.random.default_rng(0)
    seeds = [(rng.bytes(32), rng.bytes(32), rng.bytes(32)) for _ in range(SLIDER_MESSAGES)]

    @cache
    def results(factor):
        runs = [kpke_internals.run(params, d, m, r, noise_scale=factor) for d, m, r in seeds]
        return (
            np.concatenate([x["bits"] for x in runs]),
            np.concatenate([x["w"] for x in runs]),
            np.concatenate([x["bits_out"] for x in runs]),
            np.concatenate([kpke_internals.centred(x["w"] - x["mu"]) for x in runs]),
        )

    fig = plt.figure(figsize=(15, 7.5))
    ax_circle = fig.add_axes([0.03, 0.2, 0.3, 0.62], projection="polar")
    ax_hist = fig.add_axes([0.42, 0.2, 0.55, 0.62])
    slider = Slider(
        fig.add_axes([0.25, 0.06, 0.5, 0.04]), "errors x", 1, SLIDER_MAX, valinit=1, valstep=1
    )

    def draw(factor):
        bits, w, bits_out, error = results(float(factor))
        wrong = bits != bits_out
        ax_circle.clear()
        setup_zq_circle(ax_circle, "w on the circle (black x = decoded wrong)")
        plot_on_circle(ax_circle, w[~wrong & (bits == 0)], color="tab:green")
        plot_on_circle(ax_circle, w[~wrong & (bits == 1)], color="tab:red")
        theta = 2 * np.pi * w[wrong] / Q
        ax_circle.scatter(theta, np.ones_like(theta, dtype=float), marker="x", s=25, color="black")
        ax_hist.clear()
        draw_total(
            ax_hist,
            error,
            f"largest error {int(np.abs(error).max())}, "
            f"typical error ±{error.std():.0f}, wrong bits: {int(wrong.sum())} of "
            f"{len(bits)}",
        )
        color = "tab:green" if not wrong.any() else "tab:red"
        label = "real ML-KEM" if factor == 1 else "not ML-KEM any more"
        fig.suptitle(
            f"{params.name}: errors e, e1, e2 multiplied by {factor:g} ({label})",
            fontsize=15,
            color=color,
        )
        fig.canvas.draw_idle()

    slider.on_changed(draw)
    draw(1)
    fig.slider = slider  # keep a reference, otherwise the slider stops reacting
    return fig


def all_figures(params):
    name = short_name(params)
    return {
        f"noise_1_ingredients_{name}": fig_ingredients(params),
        f"noise_2_total_{name}": fig_total(params),
        f"noise_3_slider_{name}": fig_noise_slider(params),
    }


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    params = VARIANTS[args[0] if args else "768"]
    figures = all_figures(params)
    if "--show" in sys.argv:
        plt.show()
        return
    OUT.mkdir(exist_ok=True)
    for name, fig in figures.items():
        fig.savefig(OUT / f"{name}.png", dpi=150, bbox_inches="tight")
        print(f"saved {OUT / name}.png")


if __name__ == "__main__":
    main()
