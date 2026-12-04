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

TODO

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
