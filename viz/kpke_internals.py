"""K-PKE (src/pke.py) rewritten so that every intermediate value is kept.

src/pke.py only returns bytes, so the noise terms s, e, y, e1, e2 and the
value w computed during decryption are not visible from outside. This module
repeats the same steps with the same seeds and returns all of them. It then
checks that ek, c and the decrypted message are byte-for-byte the same as in
src/pke.py, so the figures show exactly what our implementation does.
"""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from compress import byte_decode, byte_encode, compress, decompress  # noqa: E402
from crypto_primitives import g_hash, prf  # noqa: E402
from params import Q  # noqa: E402
from pke import k_pke_decrypt, k_pke_encrypt, k_pke_keygen  # noqa: E402
from polynomial import dot, inv_ntt, inv_ntt_vec, matvec, ntt_vec, transpose  # noqa: E402
from sampling import sample_ntt, sample_poly_cbd  # noqa: E402


def centred(x):
    """Maps values mod Q to (-Q/2, Q/2], so that small negative numbers look small."""
    return (np.asarray(x) + Q // 2) % Q - Q // 2


def times(a, b):
    """Polynomial product a^T b of two vectors of polynomials (k, 256), result mod Q."""
    return inv_ntt(dot(ntt_vec(a % Q), ntt_vec(b % Q)))


def scaled(x, factor):
    """Small noise x (mod Q) multiplied by factor and rounded. factor = 1 leaves it unchanged."""
    return np.rint(centred(x) * factor).astype(np.int64) % Q


def run(params, d, m, r, noise_scale=1):
    """One K-PKE key generation, encryption and decryption. Returns all intermediate values.

    noise_scale multiplies the errors e, e1 and e2 (s and y stay as they are, the
    same as in viz/noise_scaling.py). This is not ML-KEM any more, it only shows
    what happens with bigger errors. The checks against src/pke.py are done only
    for noise_scale = 1.
    """
    k, eta1, eta2 = params.k, params.eta1, params.eta2

    def noise(eta, seed, counter, factor=1):
        return scaled(sample_poly_cbd(eta, prf(eta, seed, counter)), factor)

    # key generation (Algorithm 13)
    rho, sigma = g_hash(d + bytes([k]))
    a_hat = np.array([[sample_ntt(rho, i, j) for j in range(k)] for i in range(k)])
    s = np.array([noise(eta1, sigma, i) for i in range(k)])
    e = np.array([noise(eta1, sigma, k + i, noise_scale) for i in range(k)])
    s_hat = ntt_vec(s)
    t_hat = (matvec(a_hat, s_hat) + ntt_vec(e)) % Q

    # encryption (Algorithm 14)
    y = np.array([noise(eta1, r, i) for i in range(k)])
    e1 = np.array([noise(eta2, r, k + i, noise_scale) for i in range(k)])
    e2 = noise(eta2, r, 2 * k, noise_scale)
    y_hat = ntt_vec(y)
    bits = byte_decode(1, m)
    mu = decompress(1, bits)
    u = (inv_ntt_vec(matvec(transpose(a_hat), y_hat)) + e1) % Q
    v = (inv_ntt(dot(t_hat, y_hat)) + e2 + mu) % Q

    # what is sent: u and v compressed to du and dv bits per coefficient
    u_sent = np.array([compress(params.du, u[i]) for i in range(k)])
    v_sent = compress(params.dv, v)

    # decryption (Algorithm 15)
    u_recv = np.array([decompress(params.du, u_sent[i]) for i in range(k)])
    v_recv = decompress(params.dv, v_sent)
    w = (v_recv - inv_ntt(dot(s_hat, ntt_vec(u_recv)))) % Q
    bits_out = compress(1, w)

    # the error w - mu split into its parts (see wyjasnienia/09-wizualizacje.md)
    parts = {
        "e^T y": centred(times(e, y)),
        "-s^T e1": centred(-times(s, e1)),
        "e2": centred(e2),
        "rounding of v": centred(v_recv - v),
        "-s^T (rounding of u)": centred(-times(s, u_recv - u)),
    }

    assert np.array_equal(centred(sum(parts.values())), centred(w - mu))
    result = {
        "bits": bits,
        "mu": mu,
        "w": w,
        "bits_out": bits_out,
        "parts": parts,
        "u_recv": u_recv,
        "v_recv": v_recv,
        "eta1": eta1,
    }
    if noise_scale != 1:
        return result

    # the same as src/pke.py, byte for byte
    ek, dk = k_pke_keygen(params, d)
    c = k_pke_encrypt(params, ek, m, r)
    assert ek == b"".join(byte_encode(12, t_hat[i]) for i in range(k)) + rho
    assert c == b"".join(byte_encode(params.du, u_sent[i]) for i in range(k)) + byte_encode(
        params.dv, v_sent
    )
    assert k_pke_decrypt(params, dk, c) == byte_encode(1, bits_out)
    return result
