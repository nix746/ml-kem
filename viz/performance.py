"""Plot 8: Runtime benchmark of ML-KEM KeyGen, Encaps, and Decaps across variants.

Generates:
    viz/out/performance.png  Grouped bar chart comparing ML-KEM-512, 768, and 1024
"""

import sys
import time
from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from kem import ml_kem_decaps, ml_kem_encaps, ml_kem_keygen  # noqa: E402
from params import ML_KEM_512, ML_KEM_768, ML_KEM_1024, MLKEMParams  # noqa: E402

OUT_DIR = Path(__file__).resolve().parent / "out"
VARIANTS = [ML_KEM_512, ML_KEM_768, ML_KEM_1024]
OPS = ["KeyGen", "Encaps", "Decaps"]
RUNS = 200
WARMUP = 10


def benchmark_variant(params: MLKEMParams) -> dict[str, tuple[float, float]]:
    """Measures mean and std execution time (ms) for KeyGen, Encaps, and Decaps."""
    for _ in range(WARMUP):
        ek, dk = ml_kem_keygen(params)
        _, c = ml_kem_encaps(params, ek)
        ml_kem_decaps(params, dk, c)

    times: dict[str, list[float]] = {op: [] for op in OPS}
    for _ in range(RUNS):
        t0 = time.perf_counter()
        ek, dk = ml_kem_keygen(params)
        t1 = time.perf_counter()
        k_enc, c = ml_kem_encaps(params, ek)
        t2 = time.perf_counter()
        k_dec = ml_kem_decaps(params, dk, c)
        t3 = time.perf_counter()

        assert k_dec == k_enc
        times["KeyGen"].append((t1 - t0) * 1000.0)
        times["Encaps"].append((t2 - t1) * 1000.0)
        times["Decaps"].append((t3 - t2) * 1000.0)

    return {op: (float(np.mean(v)), float(np.std(v))) for op, v in times.items()}


def plot_performance(results: dict[str, dict[str, tuple[float, float]]], out_path: Path) -> None:
    """Draws a grouped bar chart comparing KeyGen, Encaps, and Decaps across variants."""
    x = np.arange(len(VARIANTS))
    width = 0.25

    fig, ax = plt.subplots(figsize=(8, 4.8))
    for i, op in enumerate(OPS):
        means = [results[v.name][op][0] for v in VARIANTS]
        stds = [results[v.name][op][1] for v in VARIANTS]
        ax.bar(
            x + (i - 1) * width,
            means,
            width,
            yerr=stds,
            capsize=3,
            error_kw={"alpha": 0.6},
            label=op,
        )

    ax.set_ylim(bottom=0)

    ax.set_xticks(x)
    ax.set_xticklabels([v.name for v in VARIANTS])
    ax.set_ylabel("Execution time (ms)")
    ax.set_title(f"Execution Times Comparison ({RUNS} runs)")
    ax.grid(axis="y", linestyle=":", alpha=0.6)
    ax.legend()
    fig.tight_layout()
    fig.savefig(out_path, dpi=300)
    plt.close(fig)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    results = {}

    print(f"\nML-KEM benchmark ({RUNS} runs, {WARMUP} warmup):")
    print(f"{'Variant':<12} | {'KeyGen (ms)':>15} | {'Encaps (ms)':>15} | {'Decaps (ms)':>15}")
    print("-" * 66)
    for params in VARIANTS:
        res = benchmark_variant(params)
        results[params.name] = res
        cols = " | ".join(f"{res[op][0]:6.2f} ± {res[op][1]:5.2f}" for op in OPS)
        print(f"{params.name:<12} | {cols}")

    out_path = OUT_DIR / "performance.png"
    plot_performance(results, out_path)
    print(f"\nSaved:\n  {out_path}")


if __name__ == "__main__":
    main()
