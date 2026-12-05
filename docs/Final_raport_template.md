# Post-Quantum Cryptography: Lattice-Based Foundations of ML-KEM

<!--
=====================================================================================================
  WORKING NOTES FOR THE TEAM (HTML comments are not shown when the Markdown is rendered)
=====================================================================================================

  Owners (from "Podział Zadań.md", Phase 3)
    1 Introduction ............................ Kacper
    2 Background .............................. Kacper (Figs. 1-3)
    3 intro, 3.1, 3.2 ......................... Martyna
    3.3-3.7 modules ........................... the author of each module
    4 intro, 4.1 + Table 3 .................... Tymon
    4.2-4.6 experiments ....................... the author of each figure
    5 Conclusions ............................. Tymon and Martyna
    References ................................ Tymon
    Final pass against the guidelines ......... Martyna

  Figure numbers in the report (order of appearance) vs. the scripts in viz/
    Fig. 1  key exchange Alice <-> Bob ......... viz/out/fig1_key_exchange.png   (plan item 1)
    Fig. 2  toy LWE example .................... viz/out/lwe_1_without_noise.png, lwe_2_with_noise.png (plan item 7)
    Fig. 3  message encoding on the circle ..... viz/out/message_encoding_768.png, message_attacker_768.png (plan item 4)
    Fig. 4  CBD sampling ....................... viz/out/fig2_cbd.png             (plan item 2)
    Fig. 5  compression error .................. viz/out/fig3_compression.png     (plan item 3)
    Fig. 6  noise during decryption ............ viz/out/noise_1_ingredients_768.png, noise_2_total_768.png (plan item 5)
    Fig. 7  increasing the noise ............... plan item 6 (Tymon)
    Fig. 8  execution times .................... plan item 8 (Tymon)

  Table numbers
    Table 1  ML-KEM parameter sets ............. Section 2.5
    Table 2  software used ..................... Section 3.1
    Table 3  tests and what they check ......... Section 4.1
    Table 4  compression error ................. Section 4.3
    Table 5  decryption error per parameter set  Section 4.4

  Formatting rules (from the lecturer's guidelines, short version)
    - Figure caption BELOW the figure, table caption ABOVE the table; continuous numbering;
      every figure and table is referred to in the text by number ("Fig. 4 shows ...").
    - Figures as PNG or vector (PDF/SVG), never JPEG; figures from other works cite the source.
    - Numbered sections, titles in title case, no full stop or colon at the end (same in captions).
      The abstract has no number.
    - Every section starts with a few sentences of introduction; the end of a section leads to the next.
    - Justified paragraphs; no one-sentence paragraphs and none longer than 1/3 of a page.
    - Expand every abbreviation at its FIRST use in the whole report, then use it consistently.
    - Units with a space ("5 ms", "1184 B") but "50%"; decimal point; numbers below 10 in words.
    - Citation before the full stop with a space: "... as defined in FIPS 203 [1]."
    - One style throughout: "we" (not mixed with the passive voice); en dash for ranges ("--" in LaTeX).
    - At the end: spell check, double spaces, spaces before commas and after opening brackets.
=====================================================================================================
-->

**Authors:** Kacper, Martyna, Tymon <!-- TODO: full names, group, course, date -->

## Abstract

<!-- TODO (Kacper / all, at the end): 150-200 words. Problem (quantum computers break RSA/ECC),
     what we did (ML-KEM from FIPS 203 in Python, bit-for-bit identical to kyber-py for all three
     parameter sets), how we verified it (311 tests, interoperability), and the main findings of the
     experiments (noise is small, compression error is bounded, decryption fails only when the noise
     is scaled up by ... ). -->

## 1 Introduction

<!-- Kacper, 5 pts.
     - Why post-quantum cryptography: Shor's algorithm, "harvest now, decrypt later".
     - Goal of the project: an implementation of ML-KEM that follows FIPS 203 bit for bit.
     - Methodology: Python implementation, verification against kyber-py, visualisations.
     - Structure of the report (one sentence per section). -->

Almost every secure connection on the Internet today starts with a key exchange based on RSA or on elliptic-curve cryptography (ECC). Their security rests on the hardness of factoring large integers and of computing discrete logarithms. Shor's algorithm solves both problems in polynomial time on a sufficiently large quantum computer, so such a machine would break all of these schemes at once. Quantum computers of that size do not exist yet, but the threat is already practical: an adversary can record encrypted traffic today and decrypt it once the hardware becomes available. This "harvest now, decrypt later" attack means that confidential data with a long lifetime has to be protected by quantum-resistant key exchange now, not when the first large quantum computer is announced.

For this reason the National Institute of Standards and Technology (NIST) ran a multi-year standardisation process for post-quantum cryptography (PQC) [6]. Its first result for key exchange is the Module-Lattice-Based Key-Encapsulation Mechanism (ML-KEM), published in August 2024 as Federal Information Processing Standard (FIPS) 203 [1]. ML-KEM is derived from CRYSTALS-Kyber [2], and its security relies on the Module Learning With Errors problem, which is believed to be hard for both classical and quantum computers.

The goal of our project was to implement ML-KEM from scratch in Python, exactly as specified in FIPS 203, for all three parameter sets (ML-KEM-512, ML-KEM-768 and ML-KEM-1024). The implementation had to be correct bit for bit: for the same random inputs it must produce the same keys, ciphertexts and shared secrets as the reference library kyber-py [5]. The second goal was to understand and to show why the scheme works, in particular why decryption is correct even though every ciphertext contains random noise, and why the same noise makes the scheme secure.

We worked in two phases. In the first phase we built a prototype in which polynomials are multiplied with the schoolbook method, and in the second phase we replaced it with the number-theoretic transform (NTT) and reached full conformance with FIPS 203. Every module was verified against kyber-py with unit and conformance tests. On top of the implementation we ran a series of experiments that measure the noise, the compression error, the point at which decryption fails and the running time, and we visualised their results.

The rest of the report is organised as follows. Section 2 introduces key encapsulation, the Learning With Errors problem, the polynomial ring used by ML-KEM and the structure of the scheme. Section 3 describes the software environment and the modules of our implementation. Section 4 presents the tests and the experiments, and Section 5 summarises the results, the limitations and possible future work.

## 2 Background

<!-- Kacper, 10 pts. A few sentences of introduction first. Figures 1-3 belong here. -->

This section introduces the concepts needed to follow the implementation and the experiments. We first explain what a key encapsulation mechanism is and which problem its security relies on. Then we describe the polynomial ring in which ML-KEM computes, the public-key encryption scheme at its core, the transformation that turns it into a secure key encapsulation mechanism, and finally the three standard parameter sets.

### 2.1 Key Encapsulation Mechanisms

<!-- KEM vs public-key encryption; what KeyGen, Encaps and Decaps do. Refer to Fig. 1. -->

A key encapsulation mechanism (KEM) is a public-key scheme whose only purpose is to establish a shared secret key between two parties. It consists of three algorithms. KeyGen produces an encapsulation key `ek`, which is public, and a decapsulation key `dk`, which is kept secret. Encaps takes `ek` and returns a fresh random shared key `K` together with a ciphertext `c` that encapsulates it. Decaps takes `dk` and `c` and returns the same `K`. The shared key is then used by a fast symmetric cipher, for example the Advanced Encryption Standard in Galois/Counter Mode (AES-GCM), to protect the actual data.

The difference from public-key encryption is that the sender does not choose the message: the key `K` is generated inside Encaps. This makes the interface simpler and harder to misuse, and it allows the security proof to treat `K` as uniformly random. Fig. 1 shows one key exchange between Alice and Bob. Only `ek` and `c` are sent over the network, so an eavesdropper sees nothing else. The price of quantum resistance is visible in the sizes: an ML-KEM-768 encapsulation key has 1184 B, while an X25519 public key used in today's elliptic-curve key exchange has only 32 B.

![Fig. 1](../viz/out/fig1_key_exchange.png)

*Fig. 1. Key exchange with ML-KEM between Alice and Bob, with the sizes of the exchanged values for ML-KEM-512, ML-KEM-768 and ML-KEM-1024*

### 2.2 Learning With Errors and Module-LWE

<!-- LWE [3] -> Module-LWE [4]; why the noise makes the problem hard. Fig. 2 (toy LWE, q = 97). -->

The Learning With Errors (LWE) problem was introduced by Regev [3]. Given a uniformly random public matrix `A` and a vector `b = A s + e mod q`, where `s` is a secret vector and `e` is a vector of small random errors, the task is to find `s`. Without the error term the problem is trivial: `b = A s` is an ordinary system of linear equations, which Gaussian elimination solves in polynomial time. The error term changes this completely.

Fig. 2 shows a toy example with four equations, four unknowns and `q = 97`. Without noise (Fig. 2a), Gaussian elimination recovers the secret `(78, 8, 17, 22)` exactly. With errors of only −1, −1, +2 and +1 (Fig. 2b), the same procedure returns `(15, 0, 76, 71)`, which has nothing in common with the secret. Elimination multiplies the equations by inverses modulo `q`, so a small error in `b` turns into a uniformly random error in the result. An attacker who wants to use elimination therefore has to guess the whole error vector. If every error coefficient is zero with probability 6/16, as in ML-KEM, then for 768 unknowns the probability that all of them are zero is `(6/16)^768 ≈ 10^-327`. The best known attacks, based on lattice reduction, are much better than guessing, but their cost still grows exponentially with the dimension.

![Fig. 2a](../viz/out/lwe_1_without_noise.png)
![Fig. 2b](../viz/out/lwe_2_with_noise.png)

*Fig. 2. Toy LWE example with four unknowns modulo 97: (a) without noise, Gaussian elimination recovers the secret; (b) with errors of at most 2, the recovered values are unrelated to the secret*

ML-KEM uses Module-LWE [4], a structured variant of the problem. The entries of `A`, `s` and `e` are not integers but polynomials with 256 coefficients, and `A` is a `k × k` matrix of such polynomials. One polynomial equation corresponds to 256 integer equations with a special structure, so the keys are much shorter than in plain LWE of the same dimension `k · 256`, while the best known attacks do not benefit noticeably from the structure.

### 2.3 The Polynomial Ring and the Number-Theoretic Transform

<!-- R_q = Z_q[X]/(X^256 + 1), q = 3329, n = 256; NTT and why it makes multiplication fast. -->

All computations in ML-KEM take place in the ring `R_q = Z_q[X]/(X^256 + 1)` with the prime `q = 3329`. An element of `R_q` is a polynomial of degree below 256 whose coefficients are integers modulo `q`. Addition is coefficient-wise. Multiplication is the usual product of polynomials followed by the reduction `X^256 = −1`: every coefficient that would belong to `X^(256+i)` is subtracted from the coefficient of `X^i`. Computed directly, this schoolbook multiplication needs `256^2 = 65 536` coefficient products.

The modulus was chosen so that multiplication can be done much faster. Since `q − 1 = 3328 = 13 · 256`, the field `Z_q` contains a primitive 256-th root of unity `ζ = 17`. With its powers the polynomial `X^256 + 1` splits into 128 factors of degree two, `X^2 − ζ^(2 BitRev7(i) + 1)`. The NTT maps a polynomial to its 128 remainders modulo these factors in `O(n log n)` operations, and in this representation a product of two polynomials reduces to 128 independent products of degree-one polynomials. A multiplication therefore costs two forward transforms, one cheap coefficient-wise product and one inverse transform. ML-KEM goes further and samples the matrix `A` directly in the NTT domain and stores `t` and `s` in that domain, so most transforms are never computed at all.

### 2.4 K-PKE and the Fujisaki-Okamoto Transform

<!-- K-PKE KeyGen/Encrypt/Decrypt; message encoding on the circle Z_q (Fig. 3);
     FO transform with implicit rejection. -->

The core of ML-KEM is a public-key encryption scheme called K-PKE. Its key generation samples the public matrix `A` from a 32-byte seed `ρ`, and a secret vector `s` and an error vector `e` with small coefficients from the centred binomial distribution (CBD). The public key is `t = A s + e` together with `ρ`, which is exactly a Module-LWE instance, and the secret key is `s`. To encrypt a 32-byte message `m`, the sender samples new small vectors `y`, `e1` and a small polynomial `e2`, and computes

`u = A^T y + e1`, `v = t^T y + e2 + μ`,

where `μ` encodes every bit of `m` as one coefficient: bit 0 becomes 0 and bit 1 becomes `⌈q/2⌉ = 1665`. Before sending, `u` and `v` are compressed to `du` and `dv` bits per coefficient. The receiver computes `w = v − s^T u`. Substituting `t` and `u`, the large terms `s^T A^T y` cancel and

`w = μ + e^T y − s^T e1 + e2 + (rounding errors of the compression)`,

so `w` is the message plus a small error. Each coefficient is decoded as 0 if it is closer to 0 and as 1 if it is closer to `q/2`. Decoding is correct as long as the total error of a coefficient stays below `q/4 ≈ 832`.

This decoding is easiest to see on a circle, where an element `x` of `Z_q` is drawn at the angle `2πx/q`, so that 0 and `q/2` lie on opposite sides (Fig. 3a). The receiver's coefficients form two narrow clusters around 0 and `q/2`, and all 256 bits are decoded correctly. Fig. 3b shows why an eavesdropper cannot simply round the ciphertext in the same way. For them, the message in `v` is hidden not under a small error but under `t^T y`, which is uniformly distributed over the whole circle. Rounding `v` directly gives 127 correct bits out of 256, and subtracting `s'^T u` for a guessed key `s'` gives 126, both no better than tossing a coin. Only the owner of `s` can cancel the large term, and computing `s` from the public key means solving Module-LWE.

![Fig. 3a](../viz/out/message_encoding_768.png)
![Fig. 3b](../viz/out/message_attacker_768.png)

*Fig. 3. Message bits on the circle Z_q for one ML-KEM-768 encryption: (a) encoding, the received coefficients w and decoding by halves of the circle; (b) the receiver compared with an eavesdropper who rounds v directly or uses a guessed key*

K-PKE alone is secure only against passive attackers. An active attacker could send modified ciphertexts and learn about the secret key from whether decryption succeeds. ML-KEM therefore wraps K-PKE in a variant of the Fujisaki–Okamoto (FO) transform. Encaps chooses a random `m`, derives both the shared key and the encryption randomness from it as `(K, r) = G(m ‖ H(ek))`, and encrypts `m` with `r`. Decaps decrypts `m'`, derives `(K', r')` in the same way and encrypts `m'` again. If the result equals the received ciphertext, it returns `K'`. Otherwise it returns `J(z ‖ c)`, a pseudorandom key computed from a secret value `z` stored in `dk`. This implicit rejection gives the attacker no error message and no observable difference between valid and invalid ciphertexts, which makes ML-KEM secure against chosen-ciphertext attacks.

### 2.5 Parameter Sets

*Table 1. ML-KEM parameter sets defined in FIPS 203 [1]*

| Parameter set | k | η₁ | η₂ | du | dv | ek | dk | c | K |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ML-KEM-512 | 2 | 3 | 2 | 10 | 4 | 800 B | 1632 B | 768 B | 32 B |
| ML-KEM-768 | 3 | 2 | 2 | 10 | 4 | 1184 B | 2400 B | 1088 B | 32 B |
| ML-KEM-1024 | 4 | 2 | 2 | 11 | 5 | 1568 B | 3168 B | 1568 B | 32 B |

Table 1 lists the three parameter sets. The module rank `k` sets the dimension of the underlying Module-LWE problem, `k · 256` = 512, 768 or 1024, and corresponds to NIST security categories one, three and five. The parameters `η1` and `η2` set the width of the noise; ML-KEM-512 uses wider noise in key generation (`η1 = 3`) to compensate for its smaller dimension. The parameters `du` and `dv` set how many bits per coefficient of `u` and `v` are sent, and therefore trade the ciphertext size against the compression error. With this background, Section 3 describes how we implemented each of these components.

## 3 Testbed Setup

This section describes how the implementation was built. At first there is presentation of the software environment and the rules the team followed, then the structure of the repository and the development process. The following subsections describe the individual modules, each written and documented by its author, in the order in which data flows through ML-KEM.

TODO: introduction of the section.

### 3.1 Environment and Tools

The implementation was written in Python and depends on a single third-party library in production code, NumPy, which stores polynomials as integer arrays and allows coefficient-wise operations on whole polynomials and vectors at once. All other libraries were used only for testing, code quality or plotting, as summarised in Table 2.

The implementation was written in Python and depends on a single third-party library in production code, NumPy, which stores polynomials as integer arrays and allows coefficient-wise operations on whole polynomials and vectors at once. All other libraries were used only for testing, code quality or plotting, as summarised in Table 2.

*Table 2. Software used in the project*

| Tool | Version | Purpose |
| --- | --- | --- |
| Python | 3.12 (3.11 or later required) | Implementation language |
| NumPy | 2.x | Polynomial arithmetic on `int64` arrays (the only dependency of `src/`) |
| `hashlib` (standard library) | – | SHA3-256, SHA3-512, SHAKE128 and SHAKE256 |
| pytest | 8 or later | Unit and conformance tests |
| kyber-py | 1.2.0 (pinned) | Reference implementation used as a test oracle [5] |
| Ruff | 0.6 or later | Formatting |
| Matplotlib | 3.8 or later | Figures in Section 4 |

The reference library kyber-py [5] is pinned to an exact version because several tests call its internal functions (for example the per-coefficient compression helpers and the generation of the public matrix), which may change between releases. It is imported only in the `tests/` directory, never in `src/`, so the implementation itself does not rely on it.

The environment is created with a virtual environment and the dependencies listed in `requirements.txt`:

```text
python -m venv .venv
.venv\Scripts\Activate.ps1        (Windows; source .venv/bin/activate on Linux and macOS)
pip install -r requirements.txt
pytest
ruff check
```

The team followed three rules throughout the project. First, production code in `src/` uses only NumPy and the Python standard library. Second, every function that has an equivalent in kyber-py is compared with it in the tests. Third, `ruff check`, `ruff format` and `pytest` are run before every commit, and every change enters the main branch through a pull request.

### 3.2 Repository Structure and Development Process

<!-- Martyna: modules mirror the sections of FIPS 203; two phases (schoolbook prototype -> NTT and
     bit-for-bit conformance); docs/CONTRACT.md (shapes, int64 in [0, q), bit order, ValueError). -->

TODO

### 3.3 Parameters and Hash Functions

<!-- Author of params.py and crypto_primitives.py: constants, MLKEMParams, H, G, J, PRF, XOF. -->

The module `params.py` holds the constants shared by the whole implementation: `N = 256`, `Q = 3329`, the root of unity `ZETA = 17` and `N_INV = 3303`, the inverse of 128 modulo `q` used at the end of the inverse NTT. A parameter set is an immutable data class `MLKEMParams` with the fields `k`, `η1`, `η2`, `du` and `dv`. The sizes of the keys and of the ciphertext are not stored but computed from these fields, `|ek| = 384k + 32`, `|dk| = 768k + 96` and `|c| = 32(du · k + dv)` bytes, so they cannot get out of sync with the parameters. The three standard sets of Table 1 are module-level instances, and the tests compare the computed sizes with the values given in FIPS 203.

The module `crypto_primitives.py` implements the five symmetric functions of FIPS 203, Section 4.1, with the standard `hashlib` module: `H` is SHA3-256, `G` is SHA3-512 split into two 32-byte halves, `J` is SHAKE256 with a 32-byte output, `PRF_η(s, b)` is SHAKE256 of `s ‖ b` with `64η` bytes of output, and `XOF` is SHAKE128. FIPS 203 describes the XOF as an object from which bytes are squeezed incrementally. We implemented it as a single call that returns a given number of bytes, which is equivalent because a longer SHAKE output always starts with the shorter one. One detail required particular care: in key generation `G` is applied to `d ‖ k`, not to `d` alone. This domain separation was added in the final standard and is missing in the original Kyber, so an implementation that follows older descriptions produces different keys.

The same module is used by `sample_ntt` (FIPS 203, Algorithm 7), which expands the seed `ρ` into the entries of the public matrix directly in the NTT domain. The XOF input is `ρ ‖ j ‖ i`, with the column index first. Every three output bytes give two 12-bit candidates, and a candidate is accepted only if it is smaller than `q`, so that the result is uniform modulo `q`. We request 840 bytes at once, which yields 560 candidates of which about 455 are accepted on average, and we double the length in the rare case that fewer than 256 were accepted. The tests compare the whole `k × k` matrix with the one generated by kyber-py, which also detects a swap of the indices `i` and `j`.

### 3.4 Polynomial Arithmetic and the NTT

<!-- Author of polynomial.py: schoolbook multiplication (phase 1), NTT, inverse NTT,
     multiply_ntts, matvec, dot (phase 2). -->

A polynomial is stored as a NumPy array of 256 integers of type `int64` in the range `[0, q)`, a vector as an array of shape `(k, 256)` and a matrix as an array of shape `(k, k, 256)`. Addition and subtraction are coefficient-wise operations followed by reduction modulo `q`. In the first phase of the project we multiplied polynomials with the schoolbook method: the function `schoolbook_mul` accumulates the full product of 511 coefficients and then subtracts its upper half from the lower half, which applies `X^256 = −1`. The accumulation must use 64-bit integers, because a single coefficient of the full product can reach `256 · (q − 1)^2 ≈ 2.8 · 10^9`, which does not fit into a 32-bit integer and would overflow silently. Matrix–vector and dot products were built from this function, which was enough to obtain a complete and correct prototype of K-PKE and ML-KEM.

<!-- TODO (Tymon): phase 2 - ZETAS, GAMMAS, ntt, inv_ntt, base_case_multiply, multiply_ntts,
     ntt_vec, matvec and dot on top of multiply_ntts. -->

In the second phase the schoolbook multiplication was no longer used by K-PKE, but we kept it in the code as an independent oracle: the tests check that `inv_ntt(multiply_ntts(ntt(f), ntt(g)))` equals `schoolbook_mul(f, g)` for random polynomials.

### 3.5 Compression and Byte Encoding

<!-- Martyna, compress.py: Compress/Decompress (FIPS 203, Section 4.2.1), integer arithmetic,
     error bound; ByteEncode/ByteDecode (Algorithms 5 and 6), BitsToBytes/BytesToBits (Algorithms
     3 and 4), reduction mod q for d = 12 and the encapsulation-key check; input validation. -->

TODO

### 3.6 Noise Sampling with the Centred Binomial Distribution

<!-- Martyna, sample_poly_cbd in sampling.py: Algorithm 8, input 64*eta bytes from PRF,
     f = (ones in the first eta bits) - (ones in the next eta bits), mean 0, variance eta/2. -->

TODO

### 3.7 K-PKE and ML-KEM

<!-- Author of pke.py and kem.py: KeyGen, Encrypt, Decrypt; internal and public ML-KEM
     functions; input checks (FIPS 203, Section 7); implicit rejection without branching. -->

TODO

## 4 Experiments

<!-- Tymon: a few sentences of introduction (what is validated and in which order). -->

TODO: introduction of the section.

### 4.1 Unit and Conformance Tests

<!-- Tymon: what the tests cover (bit-for-bit vs kyber-py, interoperability, implicit rejection,
     input checks) and Table 3. Numbers below are from `pytest` on main (311 passed). -->

*Table 3. Test files and what they check*

| Test file | Tests | What is checked |
| --- | --- | --- |
| `tests/test_params.py` | 2 | TODO |
| `tests/test_crypto_primitives.py` | 23 | TODO |
| `tests/test_polynomial.py` | 50 | TODO |
| `tests/test_ntt.py` | 53 | TODO |
| `tests/test_ntt_independent.py` | 25 | TODO |
| `tests/test_sampling.py` | 23 | TODO |
| `tests/test_compression.py` | 102 | TODO |
| `tests/test_pke.py` | 9 | TODO |
| `tests/test_kem.py` | 21 | TODO |
| `tests/test_primitives.py` | 3 | TODO |
| **Total** | **311** | |

TODO

### 4.2 Distribution of the Sampled Noise

<!-- Martyna, Fig. 4 (plan item 2, viz/out/fig2_cbd.png): what we measure, parameters, result,
     conclusion.
     ![Fig. 4](viz/out/fig2_cbd.png)
     *Fig. 4. ...* -->

TODO

### 4.3 Compression Error

<!-- Martyna, Fig. 5 (plan item 3, viz/out/fig3_compression.png) and Table 4.
     ![Fig. 5](viz/out/fig3_compression.png)
     *Fig. 5. ...*
     *Table 4. ...* -->

TODO

### 4.4 Noise During Decryption

<!-- Kacper, Fig. 6 (plan item 5): real coefficients of w = v - s^T u on the circle Z_q and as a
     histogram; all points within the q/4 margin. -->

In this experiment we measure how large the decryption error is and where it comes from. As derived in Section 2.4, the error of a coefficient of `w` is the sum of five terms: the product `e^T y` of the key error and the encryption randomness, the product `−s^T e1` of the secret key and the encryption error, the error `e2`, the rounding error of `v` and the secret key times the rounding error of `u`. To observe these terms separately, the script `viz/kpke_internals.py` repeats K-PKE key generation, encryption and decryption with the internal values exposed. For every run it checks that the encapsulation key, the ciphertext and the decrypted message are identical byte for byte to those produced by `src/pke.py`, and that the five terms add up exactly to `w − μ`. We ran 100 encryptions with random seeds for each parameter set, which gives 25 600 coefficients per set.

Fig. 6a shows the five terms for ML-KEM-768. The two products have a bell shape and reach about ±120, because every coefficient of a product is a sum of `256k` small products. The error `e2` is a single CBD sample and never exceeds 2. The rounding error of `v` is spread uniformly up to `q/2^(dv+1) ≈ 104`, as expected from rounding to four bits. Fig. 6b shows the sum of all five terms against the decoding limit `q/4 = 832`. The largest error we observed was 261, less than a third of the limit, and no message bit was decoded incorrectly.

![Fig. 6a](../viz/out/noise_1_ingredients_768.png)
![Fig. 6b](../viz/out/noise_2_total_768.png)

*Fig. 6. Decryption error of ML-KEM-768 over 100 encryptions: (a) the five error terms separately; (b) their sum against the limit q/4, beyond which a bit is decoded incorrectly*

Table 5 summarises the same measurement for all three parameter sets. ML-KEM-1024 has the smallest total error despite the largest dimension, because it sends `u` and `v` with one more bit per coefficient (`du = 11`, `dv = 5`), which halves the rounding error of `v`. ML-KEM-512 has the largest error because of its wider key noise (`η1 = 3`). In all cases the error stays far below the limit, in line with the decryption failure probabilities of about `2^-139`, `2^-165` and `2^-175` stated in FIPS 203 [1]. When we multiplied all the noise (`s`, `e`, `y`, `e1` and `e2`) by a factor of three, the error exceeded the limit and about 2.5% of the bits were decoded incorrectly. Section 4.5 studies this effect systematically.

*Table 5. Largest absolute value of each error term and of the total decryption error over 25 600 coefficients (100 encryptions)*

| Parameter set | `e^T y` | `−s^T e1` | `e2` | rounding of `v` | `s^T` × rounding of `u` | Total | Std. dev. of total | Wrong bits |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ML-KEM-512 | 124 | 111 | 2 | 104 | 106 | 281 | 79.0 | 0 |
| ML-KEM-768 | 119 | 117 | 2 | 104 | 126 | 261 | 76.7 | 0 |
| ML-KEM-1024 | 126 | 132 | 2 | 52 | 82 | 228 | 57.3 | 0 |

### 4.5 Increasing the Noise Until Decryption Fails

<!-- Tymon, Fig. 7 (plan item 6): scaling e, e1, e2 by 1, 2, 4, 8, ...; circles and the curve
     "noise factor -> % of wrong message bits". -->

TODO

### 4.6 Performance

<!-- Tymon, Fig. 8 (plan item 8): KeyGen / Encaps / Decaps times for the three parameter sets,
     time.perf_counter(), 200 runs. Compare only our variants with each other. -->

TODO

## 5 Conclusions

<!-- Tymon and Martyna, 10 pts.
     - Contribution: a from-scratch ML-KEM in Python, bit-for-bit identical to kyber-py.
     - Was the goal achieved (311 tests, interoperability, results of Section 4).
     - Limitations: not constant time, Python performance, not for production use.
     - Future work: constant-time implementation, ML-DSA, NIST KAT vectors, ACVP. -->

TODO

## References

<!-- Tymon: check every entry, add page numbers / DOIs, keep the numbering used in the text. -->

[1] National Institute of Standards and Technology, "Module-Lattice-Based Key-Encapsulation Mechanism Standard," FIPS 203, Aug. 2024, doi: 10.6028/NIST.FIPS.203.

[2] J. Bos, L. Ducas, E. Kiltz, T. Lepoint, V. Lyubashevsky, J. M. Schanck, P. Schwabe, G. Seiler and D. Stehlé, "CRYSTALS – Kyber: A CCA-Secure Module-Lattice-Based KEM," in Proc. IEEE European Symposium on Security and Privacy (EuroS&P), 2018.

[3] O. Regev, "On Lattices, Learning with Errors, Random Linear Codes, and Cryptography," in Proc. 37th ACM Symposium on Theory of Computing (STOC), 2005.

[4] A. Langlois and D. Stehlé, "Worst-Case to Average-Case Reductions for Module Lattices," Designs, Codes and Cryptography, vol. 75, no. 3, 2015.

[5] G. Pope, "kyber-py: A pure Python implementation of ML-KEM (FIPS 203) and CRYSTALS-Kyber," version 1.2.0. [Online]. Available: https://github.com/GiacomoPope/kyber-py

[6] National Institute of Standards and Technology, "Post-Quantum Cryptography," [Online]. Available: https://csrc.nist.gov/projects/post-quantum-cryptography
