"""Report Fig. 2a and 2b (plan item 7): the LWE problem on a small example, q = 97.

An attacker knows a matrix A and b = A s + e (mod q) and wants the secret s.
Without the noise e it is an ordinary system of linear equations, solved by
Gaussian elimination. With noise of only 1 or 2 per equation the same method
gives a completely wrong answer.

Four figures:
    fig_system(noisy=False)  A s = b drawn as coloured blocks, solved correctly
    fig_system(noisy=True)   the same with noise, the answer is wrong
    fig_noise_slider()       live: move the slider to add more noise
    fig_dimension()          how the attacker's chance falls with more unknowns

Usage:
    python viz/lwe_toy.py           saves PNGs to viz/out/
    python viz/lwe_toy.py --show    opens the figures (with the live slider)
"""

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Rectangle
from matplotlib.widgets import Slider

Q_TOY = 97
OUT = Path(__file__).parent / "out"

COLOR_PUBLIC = "#cfe3f5"
COLOR_SECRET = "#ffe08a"
COLOR_ZERO = "#eeeeee"
COLOR_NOISE = "#f4b6b6"
COLOR_RESULT = "#cdebc5"
COLOR_OK = "#8fd18f"
COLOR_WRONG = "#ee8f8f"


def solve_mod_q(a, b):
    """Solves a x = b mod Q_TOY by Gaussian elimination. Returns None if a is not invertible."""
    n = len(b)
    m = np.concatenate([a, b.reshape(-1, 1)], axis=1) % Q_TOY
    for col in range(n):
        pivot = next((r for r in range(col, n) if m[r, col] != 0), None)
        if pivot is None:
            return None
        m[[col, pivot]] = m[[pivot, col]]
        m[col] = m[col] * pow(int(m[col, col]), -1, Q_TOY) % Q_TOY
        for r in range(n):
            if r != col:
                m[r] = (m[r] - m[r, col] * m[col]) % Q_TOY
    return m[:, n]


def example(n, seed):
    """Random secret s and an invertible matrix A (n x n)."""
    rng = np.random.default_rng(seed)
    s = rng.integers(0, Q_TOY, n)
    a = rng.integers(0, Q_TOY, (n, n))
    while solve_mod_q(a, np.zeros(n, dtype=int)) is None:
        a = rng.integers(0, Q_TOY, (n, n))
    return a, s, rng


def draw_block(ax, x, y, texts, colors, title=None):
    """Draws a grid of coloured cells; cell (i, j) has its corner at (x + j, y - i)."""
    for i, row in enumerate(texts):
        for j, text in enumerate(row):
            ax.add_patch(
                Rectangle(
                    (x + j, y - i), 1, 1, facecolor=colors[i][j], edgecolor="white", linewidth=3
                )
            )
            ax.text(x + j + 0.5, y - i + 0.5, text, ha="center", va="center", fontsize=14)
    if title:
        ax.text(x + len(texts[0]) / 2, y + 1.3, title, ha="center", va="bottom", fontsize=12)


def column(values, color):
    return [[str(v)] for v in values], [[color] for _ in values]


def fig_system(noisy):
    """A s + e = b as coloured blocks, then what Gaussian elimination gives."""
    n = 4
    a, s, rng = example(n, seed=3)
    e = rng.choice([-2, -1, 1, 2], n) if noisy else np.zeros(n, dtype=int)
    b = (a @ s + e) % Q_TOY
    found = solve_mod_q(a, b)

    fig, ax = plt.subplots(figsize=(13, 7.5))
    ax.set_aspect("equal")
    ax.axis("off")
    title = "With small noise" if noisy else "Without noise"
    fig.suptitle(f"{title}: 4 equations, 4 unknowns, all numbers mod {Q_TOY}", fontsize=16)

    top = 3
    draw_block(
        ax,
        0,
        top,
        [[str(v) for v in row] for row in a],
        [[COLOR_PUBLIC] * n for _ in range(n)],
        "A\n(public)",
    )
    ax.text(4.6, top - 1.0, "·", fontsize=30, ha="center", va="center")
    draw_block(ax, 5.2, top, [["?"]] * n, [[COLOR_SECRET]] * n, "s\n(secret)")
    ax.text(6.8, top - 1.0, "+", fontsize=24, ha="center", va="center")
    noise_texts = [[f"{v:+d}" if v else "0"] for v in e]
    noise_colors = [[COLOR_NOISE if v else COLOR_ZERO] for v in e]
    draw_block(ax, 7.4, top, noise_texts, noise_colors, "e\n(noise, secret)")
    ax.text(9.0, top - 1.0, "=", fontsize=24, ha="center", va="center")
    draw_block(ax, 9.6, top, *column(b, COLOR_PUBLIC), "b\n(public)")

    ok = np.array_equal(found, s)
    y = -2.6
    ax.text(-0.3, y + 0.5, "attacker solves A s = b:", ha="right", va="center", fontsize=13)
    draw_block(
        ax,
        0,
        y,
        [[str(v) for v in found]],
        [[COLOR_OK if f == t else COLOR_WRONG for f, t in zip(found, s, strict=True)]],
    )
    ax.text(-0.3, y - 0.7, "real secret s:", ha="right", va="center", fontsize=13)
    draw_block(ax, 0, y - 1.2, [[str(v) for v in s]], [[COLOR_SECRET] * n])
    verdict = "found the secret" if ok else "wrong answer: noise of ±1, ±2 ruins everything"
    ax.text(
        4.6,
        y - 0.1,
        verdict,
        fontsize=14,
        va="center",
        weight="bold",
        color="tab:green" if ok else "tab:red",
    )

    ax.set_xlim(-5, 11)
    ax.set_ylim(-4.2, 5)
    return fig


def fig_noise_slider():
    """Live: 8 unknowns; the slider sets how big the noise may be."""
    n = 8
    a, s, rng = example(n, seed=5)
    direction = rng.uniform(-1, 1, n)  # same random pattern, only its size changes

    fig, ax = plt.subplots(figsize=(12, 6.5))
    fig.subplots_adjust(bottom=0.25, top=0.82)
    slider_ax = fig.add_axes([0.2, 0.08, 0.6, 0.04])
    slider = Slider(slider_ax, "noise up to ±", 0, 10, valinit=0, valstep=1)
    x = np.arange(1, n + 1)

    def draw(level):
        e = np.rint(direction * level).astype(int)
        found = solve_mod_q(a, (a @ s + e) % Q_TOY)
        correct = int(np.sum(found == s))
        ax.clear()
        ax.bar(
            x - 0.2, s, width=0.4, color=COLOR_SECRET, edgecolor="goldenrod", label="real secret"
        )
        colors = [COLOR_OK if f == t else COLOR_WRONG for f, t in zip(found, s, strict=True)]
        ax.bar(
            x + 0.2,
            found,
            width=0.4,
            color=colors,
            edgecolor="gray",
            label="what the attacker computes",
        )
        ax.set_xticks(x, [f"s{i}" for i in x])
        ax.set_ylim(0, Q_TOY + 15)
        ax.set_ylabel(f"value (mod {Q_TOY})")
        ax.legend(loc="upper right", ncol=2)
        noise = "  ".join(f"{v:+d}" if v else "0" for v in e)
        ax.set_title(
            f"noise e = ( {noise} )\n{correct} of {n} secret numbers recovered",
            fontsize=13,
            color="tab:green" if correct == n else "tab:red",
        )
        fig.canvas.draw_idle()

    fig.suptitle("Gaussian elimination on 8 equations: move the slider to add noise", fontsize=15)
    slider.on_changed(draw)
    draw(0)
    fig.slider = slider  # keep a reference, otherwise the slider stops reacting
    return fig


def fig_dimension(trials=2000):
    """The attacker's chance when noise is -2..2: all n noise values must happen to be 0."""
    dims = np.arange(1, 9)
    chance = (1 / 5) ** dims
    rng = np.random.default_rng(0)
    measured = []
    for n in dims[:4]:
        hits = 0
        for _ in range(trials):
            a, s, _ = example(n, seed=int(rng.integers(1 << 30)))
            e = rng.integers(-2, 3, n)
            hits += np.array_equal(solve_mod_q(a, (a @ s + e) % Q_TOY), s)
        measured.append(hits / trials)

    fig, ax = plt.subplots(figsize=(11, 6.5))
    ax.bar(dims, chance, color="tab:red", alpha=0.7, label="chance: (1/5)^n")
    ax.plot(dims[:4], measured, "ko", label=f"measured ({trials} attacks each)")
    for n, c in zip(dims, chance, strict=True):
        ax.text(n, c * 1.4, f"1 in {5**n:,}", ha="center", fontsize=10)
    ax.set_yscale("log")
    ax.set_ylim(chance[-1] / 3, 1)
    ax.set_xticks(dims)
    ax.set_xlabel("number of unknowns n")
    ax.set_ylabel("chance that the attacker finds s (log scale)")
    ax.set_title(
        "Each extra unknown makes the attack 5 times less likely\n"
        "(it works only if every noise value happens to be 0)",
        fontsize=14,
    )
    ax.legend(loc="upper right")
    return fig


def all_figures():
    return {
        "lwe_1_without_noise": fig_system(noisy=False),
        "lwe_2_with_noise": fig_system(noisy=True),
        "lwe_3_slider": fig_noise_slider(),
        "lwe_4_dimension": fig_dimension(),
    }


def main():
    figures = all_figures()
    if "--show" in sys.argv:
        plt.show()
        return
    OUT.mkdir(exist_ok=True)
    for name, fig in figures.items():
        fig.savefig(OUT / f"{name}.png", dpi=150, bbox_inches="tight")
        print(f"saved {OUT / name}.png")


if __name__ == "__main__":
    main()
