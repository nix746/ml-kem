"""Draws elements of Z_q as points on a circle
Usage:
    import matplotlib.pyplot as plt
    from circle import plot_on_circle, setup_zq_circle

    fig, ax = plt.subplots(subplot_kw={"projection": "polar"})
    setup_zq_circle(ax)
    plot_on_circle(ax, values, color="tab:blue", label="w")
"""

import numpy as np

Q = 3329


def setup_zq_circle(ax, title="", shade=True):
    """Prepares a polar axis: ticks at 0, q/4, q/2, 3q/4 and (if shade) the bit 0 / bit 1 halves."""
    if shade:
        ax.bar(0, 1.2, width=np.pi, color="tab:green", alpha=0.12, label="decoded as 0")
        ax.bar(np.pi, 1.2, width=np.pi, color="tab:red", alpha=0.12, label="decoded as 1")
    ax.set_xticks([0, np.pi / 2, np.pi, 3 * np.pi / 2])
    ax.set_xticklabels(["0", "q/4", "q/2", "3q/4"])
    ax.set_yticks([])
    ax.set_ylim(0, 1.2)
    ax.set_title(title)


def plot_on_circle(ax, values, color="tab:blue", label=None, size=12, alpha=0.6):
    """Draws values mod Q as points on the unit circle."""
    theta = 2 * np.pi * (np.asarray(values) % Q) / Q
    radius = np.ones_like(theta, dtype=float)
    ax.scatter(theta, radius, s=size, color=color, alpha=alpha, label=label)
