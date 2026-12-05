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
.venv\Scripts\Activate.ps1 (Windows; source .venv/bin/activate on Linux and macOS)
pip install -r requirements.txt
pytest
ruff check
```

The team followed three rules throughout the project. First, production code in `src/` uses only NumPy and the Python standard library. Second, every function that has an equivalent in kyber-py is compared with it in the tests. Third, `ruff check`, `ruff format` and `pytest` are run before every commit, and every change enters the main branch through a pull request.

### 3.2 Repository Structure and Development Process

The modules of the repository mirror the sections of FIPS 203 [1], so that every function can be checked against the algorithm it implements:

```text
ml-kem/
├── src/
│   ├── params.py             Constants n = 256, q = 3329 and the three parameter sets (FIPS 203, Section 8)
│   ├── crypto_primitives.py  Hash functions H, G, J, PRF and XOF (Section 4.1)
│   ├── polynomial.py         Arithmetic in R_q and the NTT (Section 4.3)
│   ├── sampling.py           SampleNTT and SamplePolyCBD (Section 4.2.2)
│   ├── compress.py           Compress, Decompress, ByteEncode and ByteDecode (Section 4.2.1)
│   ├── pke.py                K-PKE: KeyGen, Encrypt and Decrypt (Section 5)
│   └── kem.py                ML-KEM: KeyGen, Encaps and Decaps (Sections 6 and 7)
├── tests/                    One test file per module, kyber-py as the oracle
├── viz/                      Scripts that produce the figures of Section 4
├── docs/CONTRACT.md          Shared conventions between modules
└── demo.py                   Step-by-step walkthrough of one key exchange
```

The work was split into two phases. In the first phase each team member implemented one group of modules and the scheme was assembled with ordinary (schoolbook) polynomial multiplication, with the goal that decapsulation recovers the encapsulated key for all three parameter sets. In the second phase the multiplication was replaced by the number-theoretic transform (NTT) and the outputs were made identical, bit for bit, to those of kyber-py for the same input seeds.

The interfaces were fixed in advance in `docs/CONTRACT.md`. The contract states that a polynomial is a NumPy array of shape (256,) with `int64` entries in the range [0, q), that vectors and matrices of polynomials have shapes (k, 256) and (k, k, 256), that bits are ordered least significant first within a byte, and that invalid lengths or parameters raise `ValueError` instead of being silently truncated. These conventions allowed each module to be tested in isolation and then combined without changes.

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

The module `compress.py` converts polynomials between their arithmetic form and the byte strings that form keys and ciphertexts. It implements the four functions of FIPS 203, Section 4.2.1 [1], together with the bit conversions of Algorithms 3 and 4 on which they rely.

**Compression.** A coefficient x ∈ Z_q needs 12 bits. ML-KEM reduces most ciphertext coefficients to d bits with

```latex
\mathrm{Compress}_d(x) = \left\lceil \frac{2^d}{q} \, x \right\rfloor \bmod 2^d,
\qquad
\mathrm{Decompress}_d(y) = \left\lceil \frac{q}{2^d} \, y \right\rfloor
```

for d ∈ {1, 4, 5, 10, 11}. Viewing Z_q as a circle divided into 2^d equal arcs, Compress_d returns the index of the nearest arc and Decompress_d returns its centre. The round trip therefore loses information, but the error is bounded by ⌈q / 2^(d+1)⌋, which is 832, 104, 52, 2 and 1 for the five values of d. Both functions are evaluated with integer arithmetic only: the rounding ⌈a / q⌋ is computed as ⌊(a + ⌊q/2⌋) / q⌋, which is exact because q is odd, and the reduction mod 2^d is a bit mask. Both functions accept a single polynomial or a whole vector of polynomials.

**Byte encoding.** ByteEncode_d (Algorithm 5) writes the d bits of each of the 256 coefficients one after another, least significant bit first, and packs the resulting 256d bits into 32d bytes. ByteDecode_d (Algorithm 6) reverses the process. The implementation extracts all bits at once with NumPy broadcasting, as bit j of coefficient i is ⌊F[i] / 2^j⌋ mod 2. For d = 12, used for keys, ByteDecode reduces every 12-bit value modulo q, as required by FIPS 203. This reduction is what makes the encapsulation-key check of Section 7.2 possible: a key that contains a value of 3329 or more does not survive the round trip ByteEncode_12(ByteDecode_12(ek)) unchanged and is rejected.

**Input validation.** Every function checks its parameter d, the shape of its input, the range of its values and the length of byte strings, and raises `ValueError` otherwise. Without these checks a value that does not fit into d bits would be truncated silently and the error would only appear later as a mismatching shared key.

### 3.6 Noise Sampling with the Centred Binomial Distribution

The function `sample_poly_cbd` in `sampling.py` implements SamplePolyCBD_η (FIPS 203, Algorithm 8) [1], which produces the small noise polynomials s, e, e₁, e₂ and y of K-PKE. Its input is 64η bytes of output of the pseudorandom function PRF_η, that is 512η bits. For every coefficient it takes 2η consecutive bits and returns the number of ones among the first η bits minus the number of ones among the next η bits:

```latex
f_i = \sum_{j=0}^{\eta-1} b_{2i\eta + j} \;-\; \sum_{j=0}^{\eta-1} b_{2i\eta + \eta + j} \pmod q
```

Both sums follow the binomial distribution Bin(η, ½), so every coefficient lies in [−η, η], has mean 0 and variance η/2, and takes the value x with probability C(2η, η + x) / 2^(2η). This centred binomial distribution (CBD) approximates the discrete Gaussian noise of the learning with errors (LWE) problem [3] using only bit counting, without floating-point arithmetic. ML-KEM uses η = 3 for s, e and y in ML-KEM-512 and η = 2 in all other cases.

The implementation reuses `bytes_to_bits` from `compress.py`, reshapes the bits into a 256 × 2η array and sums its two halves row by row. Negative values are returned in canonical form, for example −1 as 3328.

### 3.7 K-PKE and ML-KEM
Together, `src/pke.py` and `src/kem.py` form the top layer of our project, combining the lower-level modules from Sections 3.3–3.6 into a complete key-encapsulation mechanism. 

In `src/pke.py`, we implement the three K-PKE functions from Section 2.4 and FIPS 203 (Algorithms 13–15) [1]. `k_pke_keygen` creates the matrix $\hat{A}$ and secret noise vectors, computes $\hat{t} = \hat{A} \circ \hat{s} + \hat{e}$ in the NTT domain (Section 2.3), and encodes both keys into bytes. `k_pke_encrypt` decodes the public key, adds fresh encryption noise to the message, and compresses the result into a ciphertext `c`. `k_pke_decrypt` decompresses `c`, removes the secret term $\hat{s}^\top \circ \mathrm{NTT}(u)$, and recovers the 32 B message.

In `src/kem.py`, we build the full KEM from Sections 2.1 and 2.4 (Algorithms 16–21) on top of K-PKE [1]. We first define three deterministic `_internal` functions that take fixed seeds for testing. `ml_kem_keygen_internal` calls `k_pke_keygen` and joins `dk_pke`, `ek`, `H(ek)`, and `z` into the decapsulation key `dk`. `ml_kem_encaps_internal` derives the shared key $K$ and randomness $r$ from the message and public-key hash, then encrypts the message.

`ml_kem_decaps_internal` implements the FO transform with implicit rejection (Section 2.4): it unpacks `dk`, decrypts the message, and re-encrypts it to get a candidate ciphertext $c'$. It also computes a fallback key $\bar{K} = J(z \| c)$ on every call. We compare $c$ and $c'$ with `secrets.compare_digest` and return $\bar{K}$ if they differ, so invalid ciphertexts fail silently.

Next, we wrap these helpers in three public functions that add randomness and check all inputs against the sizes in Table 1 (Section 2.5) and FIPS 203 (Section 7) [1]. `ml_kem_keygen` draws fresh 32 B seeds `d` and `z` via `secrets.token_bytes`. `ml_kem_encaps` checks the length of `ek` and ensures every coefficient is below $q$ before drawing a random message. `ml_kem_decaps` checks the lengths of `c` and `dk` and verifies the stored hash $H(ek)$, raising `ValueError` on any error. In Section 4, we verify this implementation with tests and experiments.

## 4 Experiments
In this section, we validate our ML-KEM implementation and study its empirical behavior. First, we check correctness and bit-for-bit conformance against `kyber-py` using our automated test suite (Section 4.1) [5]. Next, we examine the sampled noise, compression error, decryption noise, noise scaling limits, and execution times (Sections 4.2–4.6).

### 4.1 Unit and Conformance Tests

*Table 3. Test files and what they check*

| Test file | Tests | What is checked |
| --- | --- | --- |
| `tests/test_params.py` | 2 | Primitive root, `N_INV`, and parameter-set sizes vs `kyber-py` |
| `tests/test_crypto_primitives.py` | 23 | `H`, `G`, `J`, `PRF`, and `XOF` vs `kyber-py`, domain separation, input checks |
| `tests/test_polynomial.py` | 50 | Ring addition, subtraction, negacyclic schoolbook multiplication, overflow safety |
| `tests/test_ntt.py` | 53 | `ZETAS`/`GAMMAS`, NTT roundtrips, `multiply_ntts`, `dot`, and `matvec` vs `kyber-py` |
| `tests/test_ntt_independent.py` | 25 | Oracle-free mathematical checks of NTT definition, linearity, and multiplication |
| `tests/test_sampling.py` | 23 | `sample_poly_cbd` distribution and `sample_ntt` matrix indexing vs `kyber-py` |
| `tests/test_compression.py` | 102 | Exhaustive `compress`/`decompress` bounds and `byte_encode`/`byte_decode` vs `kyber-py` |
| `tests/test_pke.py` | 9 | K-PKE bit-for-bit parity with `kyber-py`, roundtrip, and determinism (all three variants) |
| `tests/test_kem.py` | 21 | ML-KEM bit-for-bit parity, bidirectional interoperability, implicit rejection, input checks |
| `tests/test_primitives.py` | 3 | Environment smoke checks for NumPy, `hashlib`, and `kyber-py` |
| **Total** | **311** | All 311 tests pass across ML-KEM-512, ML-KEM-768, and ML-KEM-1024 |

Table 3 summarizes our `pytest` suite, where all 311 tests pass across ML-KEM-512, ML-KEM-768, and ML-KEM-1024. We verify every low-level module independently and also check `src/pke.py` and `src/kem.py` against `kyber-py` [5]. On fixed seeds, our internal functions produce `ek`, `dk`, `c`, and `K` that match `kyber-py` bit for bit. We also run bidirectional interoperability tests: keys from our code work with `kyber-py` encapsulation, and keys from `kyber-py` work with our encapsulation.

Because a simple roundtrip test can pass even if the FO transform is broken, we test implicit rejection directly. We flip one bit in a valid ciphertext and confirm that `ml_kem_decaps` returns the exact fallback key $J(z \| c)$, matching `kyber-py` [5]. Finally, we test all input checks from Section 7 of FIPS 203 [1]. Both `ml_kem_encaps` and `ml_kem_decaps` raise `ValueError` on wrong key or ciphertext lengths, on non-canonical coefficients ($\ge 3329$) in `ek`, and on a corrupted hash inside `dk`.

### 4.2 Distribution of the Sampled Noise

This experiment checks that the noise produced by `sample_poly_cbd` follows the distribution specified in FIPS 203 [1]. We sampled 1000 polynomials for each η ∈ {2, 3}, that is 256,000 coefficients each, feeding the function with PRF output exactly as K-PKE does: four random 32-byte seeds σ and the counters N = 0, …, 249. The seed of the random generator is fixed, so the experiment gives the same result on every run.

![Fig. 4](../viz/out/fig2_cbd.png)

*Fig. 4. Relative frequency of the coefficients returned by sample_poly_cbd (bars) and the theoretical centred binomial distribution C(2η, η + x)/4^η (black marks) for η = 2 and η = 3*

Fig. 4 shows that the sampled frequencies agree with the theoretical probabilities for every value: the largest difference is 0.0018, which is consistent with random variation for this sample size. The measured mean is 0.0004 for η = 2 and 0.0045 for η = 3, and the measured variance is 0.999 and 1.503, against the theoretical values 0 and η/2 = 1 and 1.5. No coefficient lies outside [−η, η]. The noise is therefore small, symmetric around zero and distributed as specified, which is the property on which both the correctness of decryption and the hardness of Module-LWE rely. The next experiment adds the second source of error in a ciphertext, the rounding introduced by compression.

### 4.3 Compression Error

This experiment measures the error introduced by compression for every coefficient. We applied Compress_d followed by Decompress_d to all 3329 values x ∈ Z_q for d ∈ {1, 4, 10, 11} and measured the error (x′ − x) mod± q on the circle Z_q.

![Fig. 5](../viz/out/fig3_compression.png)

*Fig. 5. Top: the round trip Decompress_d(Compress_d(x)) for all x ∈ Z_q, with a zoom on d = 10 and d = 11. Bottom: the rounding error for each d, with the bound ⌈q / 2^(d+1)⌋ shown as dashed lines*

The round trip in Fig. 5 is a staircase with 2^d levels around the line y = x. For d = 1 only the two values 0 and 1665 remain, which is how a message bit is decoded. The maximum error is 832, 104, 2 and 1 for d = 1, 4, 10 and 11, exactly the bound given in Table 4, so the bound is tight and never exceeded.

*Table 4. Compression parameters and measured error over all 3329 values of x*

| d | Levels 2^d | Step q / 2^d | Bound ⌈q / 2^(d+1)⌋ | Measured maximum error |
| --- | --- | --- | --- | --- |
| 1 | 2 | 1664.50 | 832 | 832 |
| 4 | 16 | 208.06 | 104 | 104 |
| 10 | 1024 | 3.25 | 2 | 2 |
| 11 | 2048 | 1.63 | 1 | 1 |

Each bit removed doubles the error, which explains the choice of parameters in ML-KEM. The vector u is compressed to du = 10 or 11 bits, because its error is later multiplied by the secret key, while v, whose error is added only once, is compressed to dv = 4 or 5 bits. With these choices the ciphertext of ML-KEM-768 takes 1088 B instead of 1536 B. Compression thus reduces the ciphertext size at the cost of a small and strictly bounded error, which adds to the noise shown in Fig. 4.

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

In Section 4.4, normal decryption noise stayed well inside the $q/4$ margin. Here, we test how much extra noise ML-KEM-512 can tolerate before decryption fails. In `viz/noise_scaling.py`, we multiply the sampled error polynomials $e$, $e_1$, and $e_2$ by an integer scaling factor modulo $q$ while keeping $s$ and $y$ unchanged, then run `k_pke_keygen`, `k_pke_encrypt`, and `k_pke_decrypt`.

![Fig. 7a](viz/out/noise_circles.png)

*Fig. 7a. Decrypted coefficients w on the circle Z_q in ML-KEM-512 for noise factors 1, 4, 8, and 16*

Fig. 7a shows the decrypted coefficients $w$ on the circle $\mathbb{Z}_q$ (Section 2.4) for noise factors 1, 4, 8, and 16. At factors 1 and 4, points for bits 0 and 1 stay far from the decision boundaries at $q/4$ and $3q/4$, so every bit decodes correctly. At factor 8, the clusters nearly touch the boundaries, and at factor 16 many points cross over and appear in black as misdecoded bits.

![Fig. 7b](viz/out/noise_error_curve.png)

*Fig. 7b. Mean decryption bit error rate (BER) in ML-KEM-512 as a function of the noise scaling factor across 30 trials*

To quantify this transition, we measure the mean bit error rate (BER) across 30 trials (256 bits each) for integer factors from 1 to 40. As Fig. 7b shows, the BER stays at 0.00% up to factor 5, meaning standard ML-KEM-512 has a large safety margin against decryption errors. The first errors appear at factor 6 (0.10% BER) and climb steeply to 23.96% at factor 16. Above factor 35, the BER settles near 50% (50.01% at factor 36 and 50.55% at factor 40), where the recovered bits are no better than random guesses.

### 4.6 Performance
In `viz/performance.py`, we measure the execution times of `ml_kem_keygen`, `ml_kem_encaps`, and `ml_kem_decaps` across our three parameter sets. We use `time.perf_counter()` over 200 measured runs after 10 warmup runs and report the mean and standard deviation. Here, we compare only our own variants with each other to see how runtime scales with the security level.

![Fig. 8](viz/out/performance.png)

*Fig. 8. Mean execution times and standard deviations of KeyGen, Encaps, and Decaps across the three ML-KEM variants (200 runs)*

As Fig. 8 shows, execution times grow steadily with the module rank $k$ from ML-KEM-512 to ML-KEM-1024 because the public matrix $\hat{A}$ has $k \times k$ polynomials. Mean KeyGen, Encaps, and Decaps times rise from 4.22 ms, 4.96 ms, and 7.57 ms for ML-KEM-512 to 5.05 ms, 6.19 ms, and 8.81 ms for ML-KEM-768, and reach 7.75 ms, 9.10 ms, and 12.51 ms for ML-KEM-1024. In every variant, Decaps is the slowest operation because the FO transform re-encrypts the recovered message inside decapsulation. In Section 5, we summarize our findings, discuss the limitations of this implementation, and outline future work.

## 5 Conclusions

<!-- Moja propozycja Martyna. Luknij, pozmieniaj, mozesz nawet podmienic na swoja wersje. Zrob  jak uważasz bo wkoncu nasza wspolna czesc -->

In this project, we built a complete ML-KEM implementation in Python and NumPy from scratch, following FIPS 203 [1]. Our code covers all three parameter sets (ML-KEM-512, ML-KEM-768, and ML-KEM-1024) and mirrors the structure of the standard, from hash functions and NTT arithmetic to K-PKE and the FO transform. Every module uses clear, readable code that maps directly to the algorithms in the specification.

We achieved our main goal of bit-for-bit conformance with FIPS 203. All 311 tests in our `pytest` suite pass, confirming exact bit-for-bit parity and bidirectional interoperability with `kyber-py` [5], proper implicit rejection, and full Section 7 input validation. Our experiments in Section 4 also confirmed the expected noise distribution, bounded compression error, a wide safety margin against decryption failure, and predictable runtime scaling across the three variants.

Despite these results, our implementation is strictly educational and is not ready for production use. It does not run in constant time: the Python interpreter, NumPy operations, and the `if`-based key selection in `ml_kem_decaps_internal` can leak timing information. In addition, pure-Python NTT loops are much slower than low-level implementations, and we do not zeroize secret keys in memory.

We see several promising directions for further development of this project. Rewriting the performance-critical routines in C or Rust could bring constant-time execution with branchless key selection and hardware acceleration. Integrating official NIST Known Answer Tests (KAT) from the Automated Cryptographic Validation Protocol (ACVP) test vectors [8] would also add an independent check alongside `kyber-py`. Finally, the same Module-LWE and NTT foundation opens the door to implementing the companion post-quantum signature standard, Module-Lattice-Based Digital Signature Algorithm (ML-DSA, FIPS 204) [7].

## References

[1] National Institute of Standards and Technology, "Module-Lattice-Based Key-Encapsulation Mechanism Standard," FIPS 203, Aug. 2024, doi: 10.6028/NIST.FIPS.203.

[2] J. Bos, L. Ducas, E. Kiltz, T. Lepoint, V. Lyubashevsky, J. M. Schanck, P. Schwabe, G. Seiler and D. Stehlé, "CRYSTALS – Kyber: A CCA-Secure Module-Lattice-Based KEM," in Proc. IEEE European Symposium on Security and Privacy (EuroS&P), pp. 353–367, 2018, doi: 10.1109/EuroSP.2018.00032.

[3] O. Regev, "On Lattices, Learning with Errors, Random Linear Codes, and Cryptography," in Proc. 37th ACM Symposium on Theory of Computing (STOC), pp. 84–93, 2005, doi: 10.1145/1060590.1060603.

[4] A. Langlois and D. Stehlé, "Worst-Case to Average-Case Reductions for Module Lattices," Designs, Codes and Cryptography, vol. 75, no. 3, pp. 565–599, 2015, doi: 10.1007/s10623-014-9938-4.

[5] G. Pope, "kyber-py: A pure Python implementation of ML-KEM (FIPS 203) and CRYSTALS-Kyber," version 1.2.0. [Online]. Available: https://github.com/GiacomoPope/kyber-py

[6] National Institute of Standards and Technology, "Post-Quantum Cryptography." [Online]. Available: https://csrc.nist.gov/projects/post-quantum-cryptography

[7] National Institute of Standards and Technology, "Module-Lattice-Based Digital Signature Standard," FIPS 204, Aug. 2024, doi: 10.6028/NIST.FIPS.204.

[8] National Institute of Standards and Technology, "ACVP-Server: Automated Cryptographic Validation Protocol Test Vectors." [Online]. Available: https://github.com/usnistgov/ACVP-Server
