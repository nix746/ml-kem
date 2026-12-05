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
    Fig. 2  message encoding on the circle ..... plan item 4 (Kacper)
    Fig. 3  toy LWE example .................... plan item 7 (Kacper)
    Fig. 4  CBD sampling ....................... viz/out/fig2_cbd.png             (plan item 2)
    Fig. 5  compression error .................. viz/out/fig3_compression.png     (plan item 3)
    Fig. 6  noise during decryption ............ plan item 5 (Kacper)
    Fig. 7  increasing the noise ............... plan item 6 (Tymon)
    Fig. 8  execution times .................... plan item 8 (Tymon)

  Table numbers
    Table 1  ML-KEM parameter sets ............. Section 2.5
    Table 2  software used ..................... Section 3.1
    Table 3  tests and what they check ......... Section 4.1
    Table 4  compression error ................. Section 4.3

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

TODO

## 2 Background

<!-- Kacper, 10 pts. A few sentences of introduction first. Figures 1-3 belong here. -->

TODO: introduction of the section.

### 2.1 Key Encapsulation Mechanisms

<!-- KEM vs public-key encryption; what KeyGen, Encaps and Decaps do. Refer to Fig. 1. -->

<!-- ![Fig. 1](viz/out/fig1_key_exchange.png)
     *Fig. 1. ...* -->

TODO

### 2.2 Learning With Errors and Module-LWE

<!-- LWE [3] -> Module-LWE [4]; why the noise makes the problem hard. Fig. 3 (toy LWE, q = 97). -->

TODO

<!-- ![Fig. 3](viz/out/...png)
     *Fig. 3. ...* -->

### 2.3 The Polynomial Ring and the Number-Theoretic Transform

<!-- R_q = Z_q[X]/(X^256 + 1), q = 3329, n = 256; NTT and why it makes multiplication fast. -->

TODO

### 2.4 K-PKE and the Fujisaki-Okamoto Transform

<!-- K-PKE KeyGen/Encrypt/Decrypt; message encoding on the circle Z_q (Fig. 2);
     FO transform with implicit rejection. -->

TODO

<!-- ![Fig. 2](viz/out/...png)
     *Fig. 2. ...* -->

### 2.5 Parameter Sets

*Table 1. ML-KEM parameter sets defined in FIPS 203 [1]*

| Parameter set | k | η₁ | η₂ | du | dv | ek | dk | c | K |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ML-KEM-512 | 2 | 3 | 2 | 10 | 4 | 800 B | 1632 B | 768 B | 32 B |
| ML-KEM-768 | 3 | 2 | 2 | 10 | 4 | 1184 B | 2400 B | 1088 B | 32 B |
| ML-KEM-1024 | 4 | 2 | 2 | 11 | 5 | 1568 B | 3168 B | 1568 B | 32 B |

TODO: one or two sentences referring to Table 1 and leading to Section 3.

## 3 Testbed Setup

<!-- Martyna: a few sentences of introduction (what the section describes and how it is organised). -->

TODO: introduction of the section.

### 3.1 Environment and Tools

<!-- Martyna: Python, NumPy, hashlib, pytest, Ruff, kyber-py==1.2.0 (pinned, only in tests/),
     Matplotlib; virtual environment and requirements.txt; team rules (NumPy only in src/,
     kyber-py as the oracle, ruff + pytest before every commit). Table 2 here. -->

*Table 2. Software used in the project*

| Tool | Version | Purpose |
| --- | --- | --- |
| TODO | | |

TODO

### 3.2 Repository Structure and Development Process

<!-- Martyna: modules mirror the sections of FIPS 203; two phases (schoolbook prototype -> NTT and
     bit-for-bit conformance); docs/CONTRACT.md (shapes, int64 in [0, q), bit order, ValueError). -->

TODO

### 3.3 Parameters and Hash Functions

<!-- Author of params.py and crypto_primitives.py: constants, MLKEMParams, H, G, J, PRF, XOF. -->

TODO

### 3.4 Polynomial Arithmetic and the NTT

<!-- Author of polynomial.py: schoolbook multiplication (phase 1), NTT, inverse NTT,
     multiply_ntts, matvec, dot (phase 2). -->

TODO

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
Together, `src/pke.py` and `src/kem.py` form the top layer of our project, combining the lower-level modules from Sections 3.3–3.6 into a complete key-encapsulation mechanism. 

In `src/pke.py`, we implement the three K-PKE functions from Section 2.4 and FIPS 203 (Algorithms 13–15) [1]. `k_pke_keygen` creates the matrix $\hat{A}$ and secret noise vectors, computes $\hat{t} = \hat{A} \circ \hat{s} + \hat{e}$ in the NTT domain (Section 2.3), and encodes both keys into bytes. `k_pke_encrypt` decodes the public key, adds fresh encryption noise to the message, and compresses the result into a ciphertext `c`. `k_pke_decrypt` decompresses `c`, removes the secret term $\hat{s}^\top \circ \mathrm{NTT}(u)$, and recovers the 32 B message.

In `src/kem.py`, we build the full KEM from Sections 2.1 and 2.4 (Algorithms 16–21) on top of K-PKE [1]. We first define three deterministic `_internal` functions that take fixed seeds for testing. `ml_kem_keygen_internal` calls `k_pke_keygen` and joins `dk_pke`, `ek`, `H(ek)`, and `z` into the decapsulation key `dk`. `ml_kem_encaps_internal` derives the shared key $K$ and randomness $r$ from the message and public-key hash, then encrypts the message.

`ml_kem_decaps_internal` implements the FO transform with implicit rejection (Section 2.4): it unpacks `dk`, decrypts the message, and re-encrypts it to get a candidate ciphertext $c'$. It also computes a fallback key $\bar{K} = J(z \| c)$ on every call. We compare $c$ and $c'$ with `secrets.compare_digest` and return $\bar{K}$ if they differ, so invalid ciphertexts fail silently.

Next, we wrap these helpers in three public functions that add randomness and check all inputs against the sizes in Table 1 (Section 2.5) and FIPS 203 (Section 7) [1]. `ml_kem_keygen` draws fresh 32 B seeds `d` and `z` via `secrets.token_bytes`. `ml_kem_encaps` checks the length of `ek` and ensures every coefficient is below $q$ before drawing a random message. `ml_kem_decaps` checks the lengths of `c` and `dk` and verifies the stored hash $H(ek)$, raising `ValueError` on any error. In Section 4, we verify this implementation with tests and experiments.

## 4 Experiments

<!-- Tymon: a few sentences of introduction (what is validated and in which order). -->

In this section, we validate our ML-KEM implementation and study its empirical behavior. First, we check correctness and bit-for-bit conformance against `kyber-py` using our automated test suite (Section 4.1) [5]. Next, we examine the sampled noise, compression error, decryption noise, noise scaling limits, and execution times (Sections 4.2–4.6).

### 4.1 Unit and Conformance Tests

<!-- Tymon: what the tests cover (bit-for-bit vs kyber-py, interoperability, implicit rejection,
     input checks) and Table 3. Numbers below are from `pytest` on main (311 passed). -->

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

TODO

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
