"""Plot 6: Scaling ML-KEM noise (e, e1, e2) until decryption fails.

Generates:
    viz/out/noise_circles.png      Z_q circles for factors 1, 4, 8, 16 (ML-KEM-512)
    viz/out/noise_error_curve.png  Noise factor vs. bit error rate curve (ML-KEM-512)
"""

import sys
from contextlib import contextmanager
from pathlib import Path
from unittest.mock import patch

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "viz"))

# pyrefly: ignore[missing-import]
from circle import plot_on_circle, setup_zq_circle  # noqa: E402

import pke  # noqa: E402
from compress import byte_decode  # noqa: E402
from params import ML_KEM_512, Q  # noqa: E402

OUT_DIR = Path(__file__).resolve().parent / "out"
PARAMS = ML_KEM_512
CIRCLE_FACTORS = [1, 4, 8, 16]
FACTOR_STEP = 2
MAX_FACTOR = 40
TRIALS = 30
SEED = 42


@contextmanager
def _scale_pke_noise(k: int, factor: int):
    """Multiplies error polynomials (calls >= k) sampled inside src/pke.py by factor mod Q."""
    orig_cbd = pke.sample_poly_cbd
    calls = 0

    def wrapped_cbd(eta: int, buf: bytes) -> np.ndarray:
        nonlocal calls
        calls += 1
        poly = orig_cbd(eta, buf)
        return (poly * factor) % Q if calls > k else poly

    with patch.object(pke, "sample_poly_cbd", side_effect=wrapped_cbd):
        yield


def run_with_noise(d: bytes, m: bytes, r: bytes, factor: int) -> tuple[bytes, np.ndarray]:
    """Runs src/pke.py KeyGen -> Encrypt -> Decrypt with scaled e, e1, e2 and returns (m', w)."""
    with _scale_pke_noise(PARAMS.k, factor):
        ek_pke, dk_pke = pke.k_pke_keygen(PARAMS, d)

    with _scale_pke_noise(PARAMS.k, factor):
        c = pke.k_pke_encrypt(PARAMS, ek_pke, m, r)

    w: np.ndarray | None = None
    orig_compress = pke.compress

    def wrapped_compress(d_bits: int, x: np.ndarray) -> np.ndarray:
        nonlocal w
        w = x
        return orig_compress(d_bits, x)

    with patch.object(pke, "compress", side_effect=wrapped_compress):
        m_prime = pke.k_pke_decrypt(PARAMS, dk_pke, c)

    assert w is not None
    return m_prime, w


def plot_noise_circles(out_path: Path) -> None:
    """Draws a 2x2 grid of Z_q circles showing coefficients w as noise increases."""
    rng = np.random.default_rng(SEED)
    d, m, r = rng.bytes(32), rng.bytes(32), rng.bytes(32)
    orig_bits = byte_decode(1, m)

    fig, axes = plt.subplots(2, 2, figsize=(9, 9), subplot_kw={"projection": "polar"})
    for ax, factor in zip(axes.flat, CIRCLE_FACTORS, strict=True):
        m_prime, w = run_with_noise(d, m, r, factor)
        dec_bits = byte_decode(1, m_prime)
        err_mask = dec_bits != orig_bits

        setup_zq_circle(ax)
        ax.set_title(f"Noise ×{factor}", pad=14, fontsize=14)

        ok_0 = (orig_bits == 0) & ~err_mask
        ok_1 = (orig_bits == 1) & ~err_mask
        plot_on_circle(ax, w[ok_0], color="tab:green", label="true bit 0", size=14, alpha=0.65)
        plot_on_circle(ax, w[ok_1], color="tab:red", label="true bit 1", size=14, alpha=0.65)
        if err_mask.any():
            plot_on_circle(
                ax, w[err_mask], color="black", label="misdecoded bit", size=28, alpha=0.95
            )

    by_label = {}
    for ax in axes.flat:
        handles, labels = ax.get_legend_handles_labels()
        by_label.update(dict(zip(labels, handles, strict=True)))

    fig.suptitle(
        f"{PARAMS.name}: Effect of Noise Scaling on Decryption ($w \\in \\mathbb{{Z}}_q$)",
        fontsize=16,
    )
    fig.legend(
        by_label.values(), by_label.keys(), loc="lower center", ncol=3, frameon=False, fontsize=9
    )
    fig.tight_layout(rect=(0, 0.08, 1, 0.94), h_pad=3)
    fig.savefig(out_path, dpi=300)
    plt.close(fig)


def plot_error_curve(out_path: Path) -> None:
    """Measures and plots bit error rate vs. noise scaling factor for ML-KEM-512."""
    rng = np.random.default_rng(SEED)
    seeds = [(rng.bytes(32), rng.bytes(32), rng.bytes(32)) for _ in range(TRIALS)]

    factors, mean_ber = [], []
    print(f"\n{PARAMS.name} noise scaling ({TRIALS} trials x 256 bits per factor):")
    print(f"{'Factor':>8} | {'Bit error rate (%)':>18}")
    print("-" * 30)
    for factor in range(1, MAX_FACTOR + 1, FACTOR_STEP):
        errors = []
        for d, m, r in seeds:
            m_prime, _ = run_with_noise(d, m, r, factor)
            bit_err = np.mean(byte_decode(1, m_prime) != byte_decode(1, m)) * 100.0
            errors.append(bit_err)
        avg = float(np.mean(errors))
        factors.append(factor)
        mean_ber.append(avg)
        print(f"{factor:>8d} | {avg:>17.2f}%")

    fig, ax = plt.subplots(figsize=(7.5, 4.5))
    ax.plot(factors, mean_ber, marker="o", linewidth=2, color="tab:blue")
    ax.set_xlim(0, max(factors))
    ax.set_ylim(-2, 52)
    ax.set_xlabel("Noise scaling factor")
    ax.set_ylabel("Decryption BER (%)")
    ax.set_title(f"{PARAMS.name}: Bit Error Rate vs. Noise Scaling ({TRIALS} trials)")
    ax.grid(True, linestyle=":", alpha=0.6)
    fig.tight_layout()
    fig.savefig(out_path, dpi=300)
    plt.close(fig)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    circles_path = OUT_DIR / "noise_circles.png"
    curve_path = OUT_DIR / "noise_error_curve.png"

    plot_noise_circles(circles_path)
    plot_error_curve(curve_path)
    print(f"\nSaved:\n  {circles_path}\n  {curve_path}")


if __name__ == "__main__":
    main()
