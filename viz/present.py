"""Live presentation: the stages of demo.py with figures shown at the right moments.

    Part 0  intro and the Alice <-> Bob picture                              (Martyna)
    Part 1  LWE: why the secret key cannot be computed from the public key   (Kacper)
    Part 2  KeyGen / CBD, Encaps, compression / Decaps, result    (Tymon / Martyna / Tymon)
    Part 3  why only the receiver decrypts / live error slider             (Kacper / Tymon)
    Part 4  the attack from demo.py (one flipped bit in the ciphertext)      (Tymon)
    Part 5  live benchmark, performance plot / live tests vs kyber-py  (Tymon / Martyna)
    END     summary                                                           (Kacper)


Usage:
    python viz/present.py              ML-KEM-768
    python viz/present.py 512          ML-KEM-512 (or 1024)
    python viz/present.py --from 3     start at part 3 (for rehearsing)
"""

import argparse
import subprocess
import sys
import time
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

NON_INTERACTIVE = {"agg", "pdf", "pgf", "ps", "svg", "cairo", "template"}
ROOT = Path(__file__).parent.parent
OUT = Path(__file__).parent / "out"
sys.path.insert(0, str(ROOT))

import decryption_noise  # noqa: E402
import lwe_toy  # noqa: E402
import message_encoding  # noqa: E402

import demo  # noqa: E402


def wait(what):
    """Waits for Enter, so the terminal output can be discussed before the figure opens."""
    input(f"\n   [Enter: {what}] ")


def show(make_figure):
    """Opens one figure window and waits until it is closed."""
    wait("show the figure")
    print("   [a figure window opens, close it to continue]")
    fig = make_figure()
    plt.show()
    plt.close(fig)


def show_png(name, who):
    """Opens a ready-made picture from viz/out/, or says that it is missing."""
    path = OUT / name
    if not path.exists():
        print(f"   [missing: viz/out/{name} ({who}), skipping]")
        return
    wait(f"show {name}")
    image = plt.imread(path)
    height, width = image.shape[:2]
    fig = plt.figure(figsize=(10, 10 * height / width))
    fig.add_axes((0, 0, 1, 1)).imshow(image)
    fig.axes[0].axis("off")
    print(f"   [{name} ({who}), close the window to continue]")
    plt.show()
    plt.close(fig)


def say(text):
    for line in text.splitlines():
        print("   " + line)


def part_intro(params):
    demo.stage("ML-KEM (FIPS 203): two people agree on a shared secret key over an open channel")
    print(
        f"   {params.name}: k={params.k}, eta1={params.eta1}, eta2={params.eta2}, "
        f"du={params.du}, dv={params.dv}"
    )
    say(
        "Alice makes a key pair, sends the public key ek to Bob.\n"
        "Bob makes a shared key K and a ciphertext c, sends c to Alice.\n"
        "Alice gets the same K out of c. An eavesdropper sees only ek and c."
    )
    show_png("fig1_key_exchange.png", "Martyna, Fig. 1")


def part_lwe():
    demo.stage("PART 1: why is ML-KEM secure? The LWE problem")
    say(
        "The public key hides the secret key s inside  t = A s + e.\n"
        "A is public and random, e is small random noise. Without e, s could be\n"
        "computed from the public key with school algebra (Gaussian elimination)."
    )
    show(lambda: lwe_toy.fig_system(noisy=False))

    demo.step("The same equations with noise of only 1 or 2")
    show(lambda: lwe_toy.fig_system(noisy=True))

    demo.step("Live: move the slider to add noise to 8 equations")
    show(lwe_toy.fig_noise_slider)

    demo.step("Bigger systems: the attacker needs every noise value to be 0")
    say(
        "ML-KEM-768 has 768 unknowns. Even if each noise value is 0 with chance 6/16,\n"
        "all 768 are 0 with chance about 10^-327. Real attacks are smarter than\n"
        "guessing, but they also get exponentially harder with more unknowns."
    )
    show(lwe_toy.fig_dimension)


def part_key_exchange(params, d, z, m):
    demo.stage("PART 2: the key exchange (ALICE: KeyGen, Alg. 16 -> K-PKE.KeyGen, Alg. 13)")
    demo.show_bytes("d", d)
    demo.show_bytes("z", z)
    ek, dk = demo.ml_kem_keygen_internal(params, d, z)
    print("   Alice sends ek to Bob and keeps dk.")

    demo.step("Where do the small numbers in s and e come from? (CBD sampling)")
    show_png("fig2_cbd.png", "Martyna, Fig. 4")

    demo.stage("BOB: Encaps  (Alg. 17 -> K-PKE.Encrypt, Alg. 14)")
    key_bob, c = demo.ml_kem_encaps_internal(params, ek, m)
    print("   Bob sends c to Alice and keeps K.")

    demo.step("What does compression do to a number? (compress / decompress)")
    show_png("fig3_compression.png", "Martyna, Fig. 5")

    demo.stage("ALICE: Decaps  (Alg. 18 -> K-PKE.Decrypt, Alg. 15, + re-encryption)")
    key_alice = demo.ml_kem_decaps_internal(params, dk, c)

    demo.stage("RESULT")
    demo.show_bytes("K (Bob)", key_bob, n=32)
    demo.show_bytes("K (Alice)", key_alice, n=32)
    print(f"   same shared key: {key_bob == key_alice}")
    return dk, c, key_bob


def part_decryption(params):
    demo.stage("PART 3: why does decryption give back the right message, and only to Alice?")
    say(
        "Each of the 256 message bits is turned into a number mod q: bit 0 -> 0, bit 1 -> q/2.\n"
        "v hides it under s^T A^T y, a big number that looks random. Alice computes s^T u,\n"
        "which has the same big part, and subtracts it: only mu and a small error are left.\n"
        "The attacker has v and u, but without s cannot compute s^T u."
    )
    print("   (computing 100 encryptions...)")
    show(lambda: message_encoding.fig_why_receiver(params))

    demo.step("Live: make the errors e, e1, e2 bigger and watch decryption start to fail")
    say(
        "More noise would make LWE even harder, but decryption would break.\n"
        "ML-KEM's parameters are the balance between the two. (ML-KEM-512)"
    )
    show(lambda: decryption_noise.fig_noise_slider(demo.VARIANTS["512"]))


def part_attack(params, dk, c, key_bob):
    demo.stage("PART 4: flip one bit of the ciphertext and give it to Alice")
    bad_c = bytes([c[0] ^ 1]) + c[1:]
    demo.show_bytes("c (modified)", bad_c)
    key_bad = demo.ml_kem_decaps_internal(params, dk, bad_c)
    print(f"   Alice's key == Bob's key ? {key_bad == key_bob}")
    print("   (no error message: the attacker learns nothing from the answer)")


def benchmark(runs=20):
    """Times KeyGen, Encaps and Decaps for the three variants and prints medians in ms."""
    header = f"{'variant':<12} {'KeyGen':>8} {'Encaps':>8} {'Decaps':>8}"
    print(f"\n   {header}   (median of {runs}, ms)")
    for params in demo.VARIANTS.values():
        times = {"KeyGen": [], "Encaps": [], "Decaps": []}
        for _ in range(runs):
            t0 = time.perf_counter()
            ek, dk = demo.kem.ml_kem_keygen(params)
            t1 = time.perf_counter()
            key, c = demo.kem.ml_kem_encaps(params, ek)
            t2 = time.perf_counter()
            assert demo.kem.ml_kem_decaps(params, dk, c) == key
            t3 = time.perf_counter()
            times["KeyGen"].append(t1 - t0)
            times["Encaps"].append(t2 - t1)
            times["Decaps"].append(t3 - t2)
        cols = " ".join(f"{1000 * np.median(v):8.2f}" for v in times.values())
        print(f"   {params.name:<12} {cols}")


def part_validation():
    demo.stage(
        "PART 5: how much performance impact from the variants? "
        "Live benchmark in the terminal, precomputed in the visualization"
    )
    benchmark()
    show_png("performance.png", "Tymon, Fig. 8")

    demo.stage("Does it really match FIPS 203? Live: all tests, against kyber-py")
    say(
        "The tests compare our ek, dk, c and K bit for bit with the reference library\n"
        "kyber-py, run both directions of interop, and check implicit rejection and\n"
        "input validation, for all three variants."
    )
    sys.stdout.flush()
    subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider"], cwd=ROOT)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("variant", nargs="?", default="768", choices=demo.VARIANTS)
    parser.add_argument("--from", dest="start", type=int, default=0, help="first part (0-5)")
    parser.add_argument("--no-windows", action="store_true", help="run without figure windows")
    args = parser.parse_args()

    if not args.no_windows and plt.get_backend().lower() in NON_INTERACTIVE:
        sys.exit(
            f"matplotlib cannot open figure windows here (backend: {plt.get_backend()}).\n"
            "Run it with Windows Python from PowerShell:  python viz/present.py\n"
            "or, in WSL, install Tk once:  sudo apt install python3-tk\n"
            "(--no-windows runs it anyway, without the figures)"
        )

    params = demo.VARIANTS[args.variant]
    demo.PAUSE = True
    d, z, m = bytes(range(32)), bytes(range(32, 64)), bytes(range(64, 96))

    if args.start <= 0:
        part_intro(params)
    if args.start <= 1:
        part_lwe()
    if args.start <= 2:
        dk, c, key_bob = part_key_exchange(params, d, z, m)
    else:
        # part 4 needs dk and c: make them silently with src/kem.py
        ek, dk = demo.kem.ml_kem_keygen_internal(params, d, z)
        key_bob, c = demo.kem.ml_kem_encaps_internal(params, ek, m)
    if args.start <= 3:
        part_decryption(params)
    if args.start <= 4:
        part_attack(params, dk, c, key_bob)
    part_validation()
    demo.stage("END")


if __name__ == "__main__":
    main()
