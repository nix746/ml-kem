"""Report Fig. 3a and 3b (plan item 4): the journey of one message through K-PKE, on real numbers.

1. Encode: each of the 256 message bits becomes a number mod q,
   bit 0 -> 0 and bit 1 -> 1665 (about q/2), as far apart as possible.
2. Encrypt, send, decrypt: the receiver gets w = mu + small error, so the
   points move a little away from 0 and q/2.
3. Decode: each value is rounded to the nearer of 0 and q/2. Every value in
   the green half gives 0, every value in the red half gives 1, so an error
   smaller than q/4 = 832 can never flip a bit.

Usage:
    python viz/message_encoding.py          ML-KEM-768
    python viz/message_encoding.py 512      ML-KEM-512 (or 1024)
"""

import sys
from pathlib import Path

import kpke_internals
import matplotlib.pyplot as plt
import numpy as np
from circle import Q, plot_on_circle, setup_zq_circle

from compress import compress
from params import ML_KEM_512, ML_KEM_768, ML_KEM_1024
from sampling import sample_poly_cbd

VARIANTS = {"512": ML_KEM_512, "768": ML_KEM_768, "1024": ML_KEM_1024}
SHOWN = 8
OUT = Path(__file__).parent / "out"


def first(values):
    """The first SHOWN values as text."""
    return "  ".join(f"{int(x)}" for x in values[:SHOWN]) + "  ..."


def fig_journey(params):
    """Three circles: encode, receive, decode."""
    name = params.name.removeprefix("ML-KEM-")
    rng = np.random.default_rng(0)
    r = kpke_internals.run(params, rng.bytes(32), rng.bytes(32), rng.bytes(32))
    bits, mu, w, bits_out = r["bits"], r["mu"], r["w"], r["bits_out"]
    correct = int(np.sum(bits == bits_out))

    fig, axes = plt.subplots(1, 3, figsize=(16, 7.5), subplot_kw={"projection": "polar"})
    fig.subplots_adjust(bottom=0.3, top=0.85, wspace=0.35)
    fig.suptitle(
        f"How a message travels through ML-KEM-{name} (q = {Q}, 256 bits per message)",
        fontsize=15,
    )

    ax = axes[0]
    setup_zq_circle(ax, "1. Encode each bit as a number mod q", shade=False)
    plot_on_circle(ax, mu[bits == 0], color="tab:green", size=150, alpha=1, label="bit 0 -> 0")
    plot_on_circle(ax, mu[bits == 1], color="tab:red", size=150, alpha=1, label="bit 1 -> 1665")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.08), ncol=2)

    ax = axes[1]
    setup_zq_circle(ax, "2. Receiver gets w = mu + small error", shade=False)
    plot_on_circle(ax, w, color="tab:gray", label="w (receiver does not know the bits)")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.08))

    ax = axes[2]
    setup_zq_circle(ax, "3. Decode: nearer to 0 or to q/2?")
    plot_on_circle(ax, w[bits_out == 0], color="tab:green")
    plot_on_circle(ax, w[bits_out == 1], color="tab:red")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.08), ncol=2)

    captions = [
        f"message bits m:\n{first(bits)}\n\nencoded mu:\n{first(mu)}\n\n"
        "0 and q/2 are opposite each other,\nas far apart as possible",
        f"received w:\n{first(w)}\n\n"
        "the error comes from the noise that\nhides the secret key (see the next figure)",
        f"decoded bits m':\n{first(bits_out)}\n\n{correct} / 256 bits correct\n\n"
        f"an error below q/4 = {Q // 4} cannot\nmove a point into the wrong half",
    ]
    for ax, text in zip(axes, captions, strict=True):
        box = ax.get_position()
        fig.text(
            box.x0 + box.width / 2,
            0.02,
            text,
            ha="center",
            va="bottom",
            family="monospace",
            fontsize=10,
        )
    return fig


def fig_attacker(params):
    """Why the attacker cannot simply round: receiver vs two attacker attempts.

    The ciphertext part v = mu + t^T y + e2 hides mu under t^T y, a large number
    that looks uniformly random mod q. Only s^T u is close enough to t^T y to
    remove it (they differ by small noise), and computing s^T u needs s.
    """
    rng = np.random.default_rng(0)
    r = kpke_internals.run(params, rng.bytes(32), rng.bytes(32), rng.bytes(32))
    bits, w, v, u = r["bits"], r["w"], r["v_recv"], r["u_recv"]
    eta = r["eta1"]
    guess = np.array([sample_poly_cbd(eta, rng.bytes(64 * eta)) for _ in range(params.k)])
    w_guess = (v - kpke_internals.times(guess, u)) % Q

    attempts = [
        (
            "Receiver: w = v - s^T u\n(knows the secret key s)",
            w,
            "s^T u is almost exactly t^T y,\nso subtracting it removes the\n"
            "big random part. What is left:\nmu + small error",
        ),
        (
            "Attacker: rounds v directly\n(without the key)",
            v,
            "v = mu + t^T y + e2\nt^T y is a big random number\n"
            "(anywhere from 0 to 3328), so each\n"
            f"point lands in a random place\n(v is sent with dv = {params.dv} bits: only "
            f"{2**params.dv}\npositions, points lie on top of each other)",
        ),
        (
            "Attacker: guesses a key s'\nand computes v - s'^T u",
            w_guess,
            "a wrong key subtracts the wrong\nnumber: still random. Finding\n"
            "the right s from the public key\nmeans solving LWE",
        ),
    ]

    fig, axes = plt.subplots(1, 3, figsize=(16, 8), subplot_kw={"projection": "polar"})
    fig.subplots_adjust(bottom=0.3, top=0.8, wspace=0.35)
    fig.suptitle(
        f"{params.name}: why only the receiver can decode\n"
        "Rounding to 0 or q/2 works only after the big random part t^T y is removed",
        fontsize=15,
    )
    for ax, (title, values, text) in zip(axes, attempts, strict=True):
        correct = int(np.sum(compress(1, values) == bits))
        setup_zq_circle(ax, title)
        plot_on_circle(ax, values[bits == 0], color="tab:green", label="real bit 0")
        plot_on_circle(ax, values[bits == 1], color="tab:red", label="real bit 1")
        ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.08), ncol=2, fontsize=9)
        verdict = "all correct" if correct == len(bits) else "a coin flip would do as well"
        box = ax.get_position()
        fig.text(
            box.x0 + box.width / 2,
            0.02,
            f"{text}\n\n{correct} / {len(bits)} bits correct\n({verdict})",
            ha="center",
            va="bottom",
            family="monospace",
            fontsize=10,
        )
    return fig


def draw_cancellation(ax, largest):
    """Blocks: what v and s^T u are made of, and what is left after subtracting."""
    big, small, msg = 5.0, 0.9, 1.3
    rows = [
        (
            3,
            r"$v$  (sent by Bob, public)",
            [
                (msg, r"$\mu$", "message", "tab:blue"),
                (big, r"$\mathbf{s}^T\mathbf{A}^T\mathbf{y}$", "big, looks random", "tab:gray"),
                (small, r"$\mathbf{e}^T\mathbf{y}$", "small", "tab:orange"),
                (small, r"$e_2$", "small", "tab:orange"),
            ],
        ),
        (
            2,
            r"$\mathbf{s}^T\mathbf{u}$  (needs the secret $\mathbf{s}$)",
            [
                (msg, "", "", None),
                (big, r"$\mathbf{s}^T\mathbf{A}^T\mathbf{y}$", "the same big part", "tab:gray"),
                (small, r"$\mathbf{s}^T\mathbf{e}_1$", "small", "tab:orange"),
            ],
        ),
        (
            0.6,
            r"$w = v - \mathbf{s}^T\mathbf{u}$",
            [
                (msg, r"$\mu$", "message", "tab:blue"),
                (2 * small, "error", f"at most {largest}", "tab:orange"),
            ],
        ),
    ]
    for y, label, blocks in rows:
        ax.text(-0.2, y, label, ha="right", va="center", fontsize=13)
        x = 0
        for width, name, note, color in blocks:
            if color:
                ax.add_patch(
                    plt.Rectangle((x, y - 0.35), width, 0.7, color=color, alpha=0.35, ec="black")
                )
                ax.text(x + width / 2, y + 0.08, name, ha="center", va="center", fontsize=13)
                ax.text(x + width / 2, y - 0.2, note, ha="center", va="center", fontsize=8)
            x += width + 0.1
    left, right = msg + 0.1, msg + 0.1 + big
    for y in (3, 2):
        ax.plot([left, right], [y - 0.35, y + 0.35], color="black", lw=2)
    ax.text((left + right) / 2, 1.45, "subtract: the big parts cancel", ha="center", fontsize=11)
    ax.annotate(
        "",
        xy=(msg / 2 + 1.2, 1.0),
        xytext=(msg / 2 + 1.2, 1.6),
        arrowprops={"arrowstyle": "->", "lw": 1.5},
    )
    ax.text(
        3.2,
        -0.6,
        f"error < q/4 = {Q // 4}, so rounding gives back every bit\n"
        r"attacker: has $v$ and $\mathbf{u}$, but not $\mathbf{s}$, so the big part stays in $v$",
        ha="center",
        va="center",
        fontsize=11,
        bbox={"boxstyle": "round", "fc": "lightyellow", "ec": "gray"},
    )
    ax.set_xlim(-4.5, 8.5)
    ax.set_ylim(-1.2, 3.6)
    ax.axis("off")


def fig_why_receiver(params):
    """One figure for the talk: why the receiver decodes and the attacker does not.

    Left: v and s^T u as blocks. Right: the receiver's w and the attacker's v on the circle.
    """
    from decryption_noise import collect

    name = params.name.removeprefix("ML-KEM-")
    largest = int(np.abs(sum(collect(name).values())).max())
    rng = np.random.default_rng(0)
    r = kpke_internals.run(params, rng.bytes(32), rng.bytes(32), rng.bytes(32))
    bits, w, v, u = r["bits"], r["w"], r["v_recv"], r["u_recv"]
    eta = r["eta1"]
    guess = np.array([sample_poly_cbd(eta, rng.bytes(64 * eta)) for _ in range(params.k)])
    w_guess = (v - kpke_internals.times(guess, u)) % Q
    guessed = int(np.sum(compress(1, w_guess) == bits))

    fig = plt.figure(figsize=(18, 7.5))
    fig.suptitle(
        f"{params.name}: bit 0 -> 0, bit 1 -> q/2 = {Q // 2 + 1}. "
        "Why only the receiver can round back to the bits",
        fontsize=15,
    )
    draw_cancellation(fig.add_axes([0.0, 0.08, 0.5, 0.8]), largest)
    circles = [
        (0.52, "Receiver rounds w", w),
        (0.77, "Attacker rounds v", v),
    ]
    for x, title, values in circles:
        ax = fig.add_axes([x, 0.22, 0.2, 0.6], projection="polar")
        correct = int(np.sum(compress(1, values) == bits))
        setup_zq_circle(ax, f"{title}\n{correct} / {len(bits)} bits correct")
        # big green under small red, so both are visible where they land on the same spot
        plot_on_circle(ax, values[bits == 0], color="tab:green", size=60, label="real bit 0")
        plot_on_circle(ax, values[bits == 1], color="tab:red", size=12, alpha=1, label="real bit 1")
        ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.06), ncol=2, fontsize=9)
    fig.text(
        0.77,
        0.04,
        f"v is sent with dv = {params.dv} bits, so it has only {2**params.dv} positions.\n"
        f"A coin flip gets about 128 bits right, a guessed key s' gets {guessed}",
        ha="center",
        fontsize=10,
    )
    return fig


def main():
    name = sys.argv[1] if len(sys.argv) > 1 else "768"
    OUT.mkdir(exist_ok=True)
    figures = {"message_encoding": fig_journey, "message_attacker": fig_attacker}
    for file_name, make in figures.items():
        path = OUT / f"{file_name}_{name}.png"
        make(VARIANTS[name]).savefig(path, dpi=200, bbox_inches="tight")
        print(f"saved {path}")


if __name__ == "__main__":
    main()
