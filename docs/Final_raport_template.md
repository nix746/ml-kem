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

  Figure numbers in the report (order of appearance) vs. the files in viz/out/
    Fig. 1       key exchange Alice <-> Bob .... fig1_key_exchange.png                       (Martyna)
    Fig. 2a, 2b  toy LWE example ............... lwe_1_without_noise.png, lwe_2_with_noise.png (Kacper)
    Fig. 3a, 3b  message encoding on Z_q ....... message_encoding_768.png, message_attacker_768.png (Kacper)
    Fig. 4       CBD sampling .................. fig2_cbd.png                                 (Martyna)
    Fig. 5       compression error ............. fig3_compression.png                         (Martyna)
    Fig. 6a, 6b  noise during decryption ....... noise_1_ingredients_768.png, noise_2_total_768.png (Kacper)
    Fig. 7a, 7b  increasing the noise .......... noise_circles.png, noise_error_curve.png     (Tymon)
    Fig. 8       execution times ............... performance.png                              (Tymon)

  Table numbers
    Table 1  ML-KEM parameter sets ............. Section 2.5
    Table 2  software used ..................... Section 3.1
    Table 3  tests and what they check ......... Section 4.1
    Table 4  compression error ................. Section 4.3
    Table 5  decryption error per parameter set  Section 4.4

  Team conventions (agreed for this report)
    - American English (standardize, organize, behavior, centered, summarize) and the serial comma.
    - All mathematics in LaTeX: inline $...$, displayed $$...$$. Vectors and matrices in bold as in
      FIPS 203 ($\mathbf{A}$, $\mathbf{s}$, $\mathbf{e}_1$), keys in sans-serif ($\mathsf{ek}$, $\mathsf{dk}$).
      Code (files, functions, variables) stays in backticks. Library names (kyber-py, NumPy) in plain text.
    - Every image has its own caption below it: Fig. 2a, Fig. 2b, ...; the text refers to them the same way.
    - Image paths relative to docs/: ../viz/out/<file>.png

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

**Authors:** Tymon Woźniak, Martyna Peukert, Kacper Ślęzak <!-- TODO: group, course, date -->

## Abstract

Large quantum computers would break the key exchanges based on RSA and elliptic curves that protect today's Internet traffic. NIST has therefore standardized ML-KEM (FIPS 203), a key encapsulation mechanism whose security rests on the Module Learning With Errors problem. In this project, we implemented ML-KEM from scratch in Python and NumPy for all three parameter sets, ML-KEM-512, ML-KEM-768, and ML-KEM-1024, first with schoolbook polynomial multiplication and then with the number-theoretic transform. A suite of 311 tests shows that our keys, ciphertexts, and shared secrets are identical bit for bit to those of the reference library kyber-py, that the two implementations interoperate in both directions, and that implicit rejection and the input checks of FIPS 203 work as specified. Our experiments confirm that the sampled noise follows the centered binomial distribution and that the compression error never exceeds its theoretical bound. The decryption error stayed at most 281, far below the limit of 832 at which a message bit is decoded incorrectly, and decryption started to fail only when the errors were scaled up six times. One operation takes 4 to 13 ms, and the implementation is educational, not constant-time.

## 1 Introduction

Almost every secure connection on the Internet today starts with a key exchange based on Rivest–Shamir–Adleman (RSA) or on elliptic-curve cryptography (ECC). Their security rests on the hardness of factoring large integers and of computing discrete logarithms. Shor's algorithm solves both problems in polynomial time on a sufficiently large quantum computer [9], so such a machine would break all of these schemes at once. Quantum computers of that size do not exist yet, but the threat is already practical: an adversary can record encrypted traffic today and decrypt it once the hardware becomes available. This "harvest now, decrypt later" attack means that confidential data with a long lifetime has to be protected by quantum-resistant key exchange now, not when the first large quantum computer is announced.

For this reason, the National Institute of Standards and Technology (NIST) ran a multi-year standardization process for post-quantum cryptography (PQC) [6]. Its first result for key exchange is the Module-Lattice-Based Key-Encapsulation Mechanism (ML-KEM), published in August 2024 as Federal Information Processing Standard (FIPS) 203 [1]. ML-KEM is derived from CRYSTALS-Kyber [2], and its security relies on the Module Learning With Errors problem, which is believed to be hard for both classical and quantum computers.

The goal of our project was to implement ML-KEM from scratch in Python, exactly as specified in FIPS 203, for all three parameter sets (ML-KEM-512, ML-KEM-768, and ML-KEM-1024). The implementation had to be correct bit for bit: for the same random inputs, it must produce the same keys, ciphertexts, and shared secrets as the reference library kyber-py [5]. The second goal was to understand and to show why the scheme works, in particular why decryption is correct even though every ciphertext contains random noise, and why the same noise makes the scheme secure.

We worked in two phases. In the first phase, we built a prototype in which polynomials are multiplied with the schoolbook method, and in the second phase, we replaced it with the number-theoretic transform (NTT) and reached full conformance with FIPS 203. We verified every module against kyber-py with unit and conformance tests. On top of the implementation, we ran a series of experiments that measure the noise, the compression error, the point at which decryption fails, and the running time, and we visualized their results.

The rest of the report is organized as follows. Section 2 introduces key encapsulation, the Learning With Errors problem, the polynomial ring used by ML-KEM, and the structure of the scheme. Section 3 describes the software environment and the modules of our implementation. Section 4 presents the tests and the experiments, and Section 5 summarizes the results, the limitations, and possible future work.

## 2 Background

This section introduces the concepts needed to follow the implementation and the experiments. We first explain what a key encapsulation mechanism is and which problem its security relies on. Then we describe the polynomial ring in which ML-KEM computes, the public-key encryption scheme at its core, the transformation that turns it into a secure key encapsulation mechanism, and finally the three standard parameter sets.

### 2.1 Key Encapsulation Mechanisms

A key encapsulation mechanism (KEM) is a public-key scheme whose only purpose is to establish a shared secret key between two parties. It consists of three algorithms. KeyGen produces an encapsulation key $\mathsf{ek}$, which is public, and a decapsulation key $\mathsf{dk}$, which is kept secret. Encaps takes $\mathsf{ek}$ and returns a fresh random shared key $K$ together with a ciphertext $c$ that encapsulates it. Decaps takes $\mathsf{dk}$ and $c$ and returns the same $K$. The shared key is then used by a fast symmetric cipher, for example the Advanced Encryption Standard in Galois/Counter Mode (AES-GCM), to protect the actual data.

The difference from public-key encryption is that the sender does not choose the message: the key $K$ is generated inside Encaps. This makes the interface simpler and harder to misuse, and it allows the security proof to treat $K$ as uniformly random. Fig. 1 shows one key exchange between Alice and Bob. Only $\mathsf{ek}$ and $c$ are sent over the network, so an eavesdropper sees nothing else. The price of quantum resistance is visible in the sizes: an ML-KEM-768 encapsulation key has 1184 B, while an X25519 public key used in today's elliptic-curve key exchange has only 32 B [12].

![Fig. 1](../viz/out/fig1_key_exchange.png)

*Fig. 1. Key exchange with ML-KEM between Alice and Bob, with the sizes of the exchanged values for ML-KEM-512, ML-KEM-768, and ML-KEM-1024*

### 2.2 Learning With Errors and Module-LWE

The Learning With Errors (LWE) problem was introduced by Regev [3]. Given a uniformly random public matrix $\mathbf{A}$ and a vector $\mathbf{b} = \mathbf{A}\mathbf{s} + \mathbf{e} \bmod q$, where $\mathbf{s}$ is a secret vector and $\mathbf{e}$ is a vector of small random errors, the task is to find $\mathbf{s}$. Without the error term, the problem is trivial: $\mathbf{b} = \mathbf{A}\mathbf{s}$ is an ordinary system of linear equations, which Gaussian elimination solves in polynomial time. The error term changes this completely.

Fig. 2a and Fig. 2b show a toy example with four equations, four unknowns, and $q = 97$. Without noise (Fig. 2a), Gaussian elimination recovers the secret $(78, 8, 17, 22)$ exactly. With errors of only $-1$, $-1$, $+2$, and $+1$ (Fig. 2b), the same procedure returns $(15, 0, 76, 71)$, which has nothing in common with the secret. Elimination multiplies the equations by inverses modulo $q$, so a small error in $\mathbf{b}$ turns into a uniformly random error in the result.

![Fig. 2a](../viz/out/lwe_1_without_noise.png)

*Fig. 2a. Toy LWE example with four unknowns modulo 97 without noise, where Gaussian elimination recovers the secret*

![Fig. 2b](../viz/out/lwe_2_with_noise.png)

*Fig. 2b. The same LWE example with errors of at most 2, where the values recovered by Gaussian elimination are unrelated to the secret*

An attacker who wants to use elimination therefore has to guess the whole error vector. If every error coefficient is zero with probability $6/16$, as in ML-KEM, then for 768 unknowns the probability that all of them are zero is $(6/16)^{768} \approx 10^{-327}$. The best known attacks, based on lattice reduction, are much better than guessing, but their cost still grows exponentially with the dimension.

ML-KEM uses Module-LWE [4], a structured variant of the problem. The entries of $\mathbf{A}$, $\mathbf{s}$, and $\mathbf{e}$ are not integers but polynomials with 256 coefficients, and $\mathbf{A}$ is a $k \times k$ matrix of such polynomials. One polynomial equation corresponds to 256 integer equations with a special structure, so the keys are much shorter than in plain LWE of the same dimension $256k$, while the best known attacks do not benefit noticeably from the structure.

### 2.3 The Polynomial Ring and the Number-Theoretic Transform

All computations in ML-KEM take place in the ring $R_q = \mathbb{Z}_q[X]/(X^{256} + 1)$ with the prime $q = 3329$. An element of $R_q$ is a polynomial of degree below 256 whose coefficients are integers modulo $q$. Addition is coefficient-wise. Multiplication is the usual product of polynomials followed by the reduction $X^{256} = -1$: every coefficient that would belong to $X^{256+i}$ is subtracted from the coefficient of $X^i$. Computed directly, this schoolbook multiplication needs $256^2 = 65{,}536$ coefficient products.

The designers of ML-KEM chose the modulus so that multiplication can be done much faster. Since $q - 1 = 3328 = 13 \cdot 256$, the field $\mathbb{Z}_q$ contains a primitive 256th root of unity $\zeta = 17$. With its powers, the polynomial $X^{256} + 1$ splits into 128 factors of degree two, $X^2 - \zeta^{2\,\mathrm{BitRev}_7(i) + 1}$. The NTT maps a polynomial to its 128 remainders modulo these factors in $O(n \log n)$ operations, and in this representation a product of two polynomials reduces to 128 independent products of degree-one polynomials. A multiplication therefore costs two forward transforms, one cheap coefficient-wise product, and one inverse transform. ML-KEM goes further: it samples the matrix $\mathbf{A}$ directly in the NTT domain and stores $\mathbf{t}$ and $\mathbf{s}$ in that domain, so most transforms are never computed at all.

### 2.4 K-PKE and the Fujisaki–Okamoto Transform

The core of ML-KEM is a public-key encryption scheme called K-PKE. Its key generation samples the public matrix $\mathbf{A}$ from a 32-byte seed $\rho$, and a secret vector $\mathbf{s}$ and an error vector $\mathbf{e}$ with small coefficients from the centered binomial distribution (CBD). The public key is $\mathbf{t} = \mathbf{A}\mathbf{s} + \mathbf{e}$ together with $\rho$, which is exactly a Module-LWE instance, and the secret key is $\mathbf{s}$. To encrypt a 32-byte message $m$, the sender samples new small vectors $\mathbf{y}$ and $\mathbf{e}_1$ and a small polynomial $e_2$, and computes

$$\mathbf{u} = \mathbf{A}^\top \mathbf{y} + \mathbf{e}_1, \qquad v = \mathbf{t}^\top \mathbf{y} + e_2 + \mu,$$

where $\mu$ encodes every bit of $m$ as one coefficient: bit 0 becomes 0 and bit 1 becomes $\lceil q/2 \rceil = 1665$. Before sending, $\mathbf{u}$ and $v$ are compressed to $d_u$ and $d_v$ bits per coefficient. The receiver computes $w = v - \mathbf{s}^\top \mathbf{u}$. Substituting $\mathbf{t}$ and $\mathbf{u}$, the large terms $\mathbf{s}^\top \mathbf{A}^\top \mathbf{y}$ cancel and

$$w = \mu + \mathbf{e}^\top \mathbf{y} - \mathbf{s}^\top \mathbf{e}_1 + e_2 + \text{(rounding errors of the compression)},$$

so $w$ is the message plus a small error. Each coefficient is decoded as 0 if it is closer to 0 and as 1 if it is closer to $q/2$. Decoding is correct as long as the total error of a coefficient stays below $q/4 \approx 832$.

This decoding is easiest to see on a circle, where an element $x$ of $\mathbb{Z}_q$ is drawn at the angle $2\pi x/q$, so that 0 and $q/2$ lie on opposite sides. Fig. 3a follows one ML-KEM-768 encryption: the encoded bits, the received coefficients of $w$, which form two narrow clusters around 0 and $q/2$, and the decoding by halves of the circle, in which all 256 bits are correct.

![Fig. 3a](../viz/out/message_encoding_768.png)

*Fig. 3a. Message bits of one ML-KEM-768 encryption on the circle $\mathbb{Z}_q$: encoding, the received coefficients $w$, and decoding by halves of the circle*

Fig. 3b shows why an eavesdropper cannot simply round the ciphertext in the same way. For them, the message in $v$ is hidden not under a small error but under $\mathbf{t}^\top \mathbf{y}$, which is uniformly distributed over the whole circle. Rounding $v$ directly gives 127 correct bits out of 256, and subtracting $\mathbf{s}'^\top \mathbf{u}$ for a guessed key $\mathbf{s}'$ gives 126, both no better than tossing a coin. Only the owner of $\mathbf{s}$ can cancel the large term, and computing $\mathbf{s}$ from the public key means solving Module-LWE.

![Fig. 3b](../viz/out/message_attacker_768.png)

*Fig. 3b. The receiver compared with an eavesdropper who rounds $v$ directly or subtracts $\mathbf{s}'^\top \mathbf{u}$ for a guessed key $\mathbf{s}'$, for the same ML-KEM-768 ciphertext*

K-PKE alone is secure only against passive attackers. An active attacker could send modified ciphertexts and learn about the secret key from whether decryption succeeds. ML-KEM therefore wraps K-PKE in a variant of the Fujisaki–Okamoto (FO) transform [10], [11]. Encaps chooses a random $m$, derives both the shared key and the encryption randomness from it as $(K, r) = G(m \,\|\, H(\mathsf{ek}))$, and encrypts $m$ with $r$. Decaps decrypts $m'$, derives $(K', r')$ in the same way, and encrypts $m'$ again. If the result equals the received ciphertext, it returns $K'$. Otherwise, it returns $J(z \,\|\, c)$, a pseudorandom key computed from a secret value $z$ stored in $\mathsf{dk}$. This implicit rejection gives the attacker no error message and no observable difference between valid and invalid ciphertexts, which makes ML-KEM secure against chosen-ciphertext attacks.

### 2.5 Parameter Sets

*Table 1. ML-KEM parameter sets defined in FIPS 203 [1]*

| Parameter set | $k$ | $\eta_1$ | $\eta_2$ | $d_u$ | $d_v$ | $\mathsf{ek}$ | $\mathsf{dk}$ | $c$ | $K$ |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ML-KEM-512 | 2 | 3 | 2 | 10 | 4 | 800 B | 1632 B | 768 B | 32 B |
| ML-KEM-768 | 3 | 2 | 2 | 10 | 4 | 1184 B | 2400 B | 1088 B | 32 B |
| ML-KEM-1024 | 4 | 2 | 2 | 11 | 5 | 1568 B | 3168 B | 1568 B | 32 B |

Table 1 lists the three parameter sets. The module rank $k$ sets the dimension of the underlying Module-LWE problem, $256k = 512$, 768, or 1024, and corresponds to NIST security categories one, three, and five. The parameters $\eta_1$ and $\eta_2$ set the width of the noise; ML-KEM-512 uses wider noise in key generation ($\eta_1 = 3$) to compensate for its smaller dimension. The parameters $d_u$ and $d_v$ set how many bits per coefficient of $\mathbf{u}$ and $v$ are sent, and therefore trade the ciphertext size against the compression error. With this background, Section 3 describes how we implemented each of these components.

## 3 Testbed Setup

This section describes how we built the implementation. We first present the software environment and the rules the team followed, and then the structure of the repository and the development process. The following subsections describe the individual modules, each written and documented by its author, in the order in which data flows through ML-KEM.

### 3.1 Environment and Tools

We wrote the implementation in Python. Its production code depends on a single third-party library, NumPy, which stores polynomials as integer arrays and allows coefficient-wise operations on whole polynomials and vectors at once. We used all other libraries only for testing, code quality, or plotting, as summarized in Table 2.

*Table 2. Software used in the project*

| Tool | Version | Purpose |
| --- | --- | --- |
| Python | 3.12 (3.11 or later required) | Implementation language |
| NumPy | 2.x | Polynomial arithmetic on `int64` arrays (the only dependency of `src/`) |
| `hashlib` (standard library) | – | Secure Hash Algorithm 3 (SHA-3) functions: SHA3-256, SHA3-512, SHAKE128, and SHAKE256 |
| pytest | 8 or later | Unit and conformance tests |
| kyber-py | 1.2.0 (pinned) | Reference implementation used as a test oracle [5] |
| Ruff | 0.6 or later | Linting and formatting |
| Matplotlib | 3.8 or later | Figures in Sections 2 and 4 |

We pinned the reference library kyber-py [5] to an exact version because several tests call its internal functions (for example, the per-coefficient compression helpers and the generation of the public matrix), which may change between releases. It is imported only in the `tests/` directory, never in `src/`, so the implementation itself does not rely on it.

To set up the environment, we create a virtual environment, install the dependencies listed in `requirements.txt`, and run the tests and the linter, as shown in Listing 1.

```text
python -m venv .venv
.venv\Scripts\Activate.ps1 (Windows; source .venv/bin/activate on Linux and macOS)
pip install -r requirements.txt
pytest
ruff check
```

*Listing 1. Commands that set up the environment and run the tests*

We followed three rules throughout the project. First, production code in `src/` uses only NumPy and the Python standard library. Second, every function that has an equivalent in kyber-py is compared with it in the tests. Third, we run `ruff check`, `ruff format`, and `pytest` before every commit, and every change enters the main branch through a pull request.

### 3.2 Repository Structure and Development Process

The source code, the tests, and the scripts for all figures are publicly available at https://github.com/nix746/ml-kem. Listing 2 shows the structure of the repository. Its modules mirror the sections of FIPS 203 [1], so that every function can be checked against the algorithm it implements.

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
├── viz/                      Scripts that produce the figures of Sections 2 and 4
├── docs/CONTRACT.md          Shared conventions between modules
└── demo.py                   Step-by-step walkthrough of one key exchange
```

*Listing 2. Structure of the repository*

Every figure in this report is produced by one script in `viz/` and saved to `viz/out/`. The scripts use fixed seeds wherever they need random input, so running a script again reproduces its figure exactly; only the timings in Section 4.6 vary from run to run.

We split the work into two phases. In the first phase, each team member implemented one group of modules, and we assembled the scheme with ordinary (schoolbook) polynomial multiplication, with the goal that decapsulation recovers the encapsulated key for all three parameter sets. In the second phase, we replaced the multiplication with the NTT and made the outputs identical, bit for bit, to those of kyber-py for the same input seeds.

We fixed the interfaces in advance in `docs/CONTRACT.md`. The contract states that a polynomial is a NumPy array of shape (256,) with `int64` entries in the range [0, q), that vectors and matrices of polynomials have shapes (k, 256) and (k, k, 256), that bits are ordered least significant first within a byte, and that invalid lengths or parameters raise `ValueError` instead of being silently truncated. These conventions allowed each module to be tested in isolation and then combined without changes.

### 3.3 Parameters and Hash Functions

The module `params.py` holds the constants shared by the whole implementation: `N = 256`, `Q = 3329`, the root of unity `ZETA = 17`, and `N_INV = 3303`, the inverse of 128 modulo $q$ used at the end of the inverse NTT. A parameter set is an immutable data class `MLKEMParams` with the fields $k$, $\eta_1$, $\eta_2$, $d_u$, and $d_v$. The sizes of the keys and of the ciphertext are not stored but computed from these fields, $|\mathsf{ek}| = 384k + 32$, $|\mathsf{dk}| = 768k + 96$, and $|c| = 32(d_u k + d_v)$ bytes, so they cannot get out of sync with the parameters. The three standard sets of Table 1 are module-level instances, and the tests compare the computed sizes with the values given in FIPS 203.

The module `crypto_primitives.py` implements the five symmetric functions of FIPS 203, Section 4.1, with the standard `hashlib` module: $H$ is SHA3-256, $G$ is SHA3-512 split into two 32-byte halves, $J$ is SHAKE256 with a 32-byte output, the pseudorandom function (PRF) $\mathrm{PRF}_\eta(s, b)$ is SHAKE256 of $s \,\|\, b$ with $64\eta$ bytes of output, and the extendable-output function (XOF) is SHAKE128. FIPS 203 describes the XOF as an object from which bytes are squeezed incrementally. We implemented it as a single call that returns a given number of bytes, which is equivalent because a longer SHAKE output always starts with the shorter one. One detail required particular care: in key generation, $G$ is applied to $d \,\|\, k$, not to $d$ alone. This domain separation was added in the final standard and is missing in the original Kyber, so an implementation that follows older descriptions produces different keys.

The same module is used by `sample_ntt` (FIPS 203, Algorithm 7), which expands the seed $\rho$ into the entries of the public matrix directly in the NTT domain. The XOF input is $\rho \,\|\, j \,\|\, i$, with the column index first. Every three output bytes give two 12-bit candidates, and a candidate is accepted only if it is smaller than $q$, so that the result is uniform modulo $q$. We request 840 bytes at once, which yields 560 candidates of which about 455 are accepted on average, and we double the length in the rare case that fewer than 256 were accepted. The tests compare the whole $k \times k$ matrix with the one generated by kyber-py, which also detects a swap of the indices $i$ and $j$.

### 3.4 Polynomial Arithmetic and the NTT

We store a polynomial as a NumPy array of 256 integers of type `int64` in the range $[0, q)$, a vector as an array of shape $(k, 256)$, and a matrix as an array of shape $(k, k, 256)$. Addition and subtraction are coefficient-wise operations followed by reduction modulo $q$. In the first phase of the project, we multiplied polynomials with the schoolbook method: the function `schoolbook_mul` accumulates the full product of 511 coefficients and then subtracts its upper half from the lower half, which applies $X^{256} = -1$. The accumulation must use 64-bit integers, because a single coefficient of the full product can reach $256 \cdot (q - 1)^2 \approx 2.8 \cdot 10^9$, which does not fit into a 32-bit integer and would overflow silently. Matrix–vector and dot products were built from this function, which was enough to obtain a complete and correct prototype of K-PKE and ML-KEM.

In the second phase, we implemented the NTT exactly as in FIPS 203, Algorithms 9–12 [1]. The constants are computed once when the module is loaded: `ZETAS[i]` $= \zeta^{\mathrm{BitRev}_7(i)} \bmod q$ for the butterflies and `GAMMAS[i]` $= \zeta^{2\,\mathrm{BitRev}_7(i)+1} \bmod q$ for the products, with $\zeta = 17$. The function `ntt` runs seven layers of butterflies with lengths $\ell = 128, 64, \ldots, 2$, each of which replaces a pair $(f_j, f_{j+\ell})$ with $(f_j + \zeta f_{j+\ell},\; f_j - \zeta f_{j+\ell})$. Its result is not a list of 256 evaluations but 128 polynomials of degree one, the remainders of $f$ modulo $X^2 - \gamma_i$. The function `inv_ntt` runs the same layers in reverse order with the inverse butterflies and finally multiplies every coefficient by $128^{-1} \bmod q = 3303$.

In the NTT domain, `multiply_ntts` multiplies the 128 pairs independently with `base_case_multiply`, which computes $(a_0 + a_1 X)(b_0 + b_1 X) \bmod (X^2 - \gamma_i) = (a_0 b_0 + a_1 b_1 \gamma_i) + (a_0 b_1 + a_1 b_0) X$. On top of it, `dot` adds up the products of two vectors of polynomials, `matvec` applies `dot` to every row of $\hat{\mathbf{A}}$, `transpose` swaps the indices of the matrix for the product $\hat{\mathbf{A}}^\top \hat{\mathbf{y}}$ in encryption, and `ntt_vec` and `inv_ntt_vec` transform whole vectors. K-PKE calls only these functions, so a product of two polynomials costs at most three transforms of $7 \cdot 128 = 896$ butterflies each and 128 small products, instead of 65,536 coefficient products.

After this change, K-PKE no longer used the schoolbook multiplication, but we kept it in the code as an independent oracle: the tests check that `inv_ntt(multiply_ntts(ntt(f), ntt(g)))` equals `schoolbook_mul(f, g)` for random polynomials. This gives a check of the NTT that does not depend on kyber-py.

### 3.5 Compression and Byte Encoding

The module `compress.py` converts polynomials between their arithmetic form and the byte strings that form keys and ciphertexts. It implements the four functions of FIPS 203, Section 4.2.1 [1], together with the bit conversions of Algorithms 3 and 4 on which they rely.

**Compression.** A coefficient $x \in \mathbb{Z}_q$ needs 12 bits. ML-KEM reduces most ciphertext coefficients to $d$ bits with

$$
\mathrm{Compress}_d(x) = \left\lceil \frac{2^d}{q} \, x \right\rfloor \bmod 2^d,
\qquad
\mathrm{Decompress}_d(y) = \left\lceil \frac{q}{2^d} \, y \right\rfloor
$$

for $d \in \{1, 4, 5, 10, 11\}$. Viewing $\mathbb{Z}_q$ as a circle divided into $2^d$ equal arcs, $\mathrm{Compress}_d$ returns the index of the nearest arc and $\mathrm{Decompress}_d$ returns its center. The round trip therefore loses information, but the error is bounded by $\lceil q / 2^{d+1} \rfloor$, which is 832, 104, 52, 2, and 1 for the five values of $d$. Both functions are evaluated with integer arithmetic only: the rounding $\lceil a / q \rfloor$ is computed as $\lfloor (a + \lfloor q/2 \rfloor) / q \rfloor$, which is exact because $q$ is odd, and the reduction modulo $2^d$ is a bit mask. Both functions accept a single polynomial or a whole vector of polynomials.

**Byte encoding.** $\mathrm{ByteEncode}_d$ (Algorithm 5) writes the $d$ bits of each of the 256 coefficients one after another, least significant bit first, and packs the resulting $256d$ bits into $32d$ bytes. $\mathrm{ByteDecode}_d$ (Algorithm 6) reverses the process. The implementation extracts all bits at once with NumPy broadcasting, as bit $j$ of coefficient $i$ is $\lfloor F[i] / 2^j \rfloor \bmod 2$. For $d = 12$, used for keys, $\mathrm{ByteDecode}_{12}$ reduces every 12-bit value modulo $q$, as required by FIPS 203. This reduction is what makes the encapsulation-key check of Section 7.2 possible: a key that contains a value of 3329 or more does not survive the round trip $\mathrm{ByteEncode}_{12}(\mathrm{ByteDecode}_{12}(\mathsf{ek}))$ unchanged and is rejected.

**Input validation.** Every function checks its parameter $d$, the shape of its input, the range of its values, and the length of byte strings, and raises `ValueError` otherwise. Without these checks, a value that does not fit into $d$ bits would be truncated silently, and the error would only appear later as a mismatching shared key.

### 3.6 Noise Sampling with the Centered Binomial Distribution

The function `sample_poly_cbd` in `sampling.py` implements $\mathrm{SamplePolyCBD}_\eta$ (FIPS 203, Algorithm 8) [1], which produces the small noise polynomials $\mathbf{s}$, $\mathbf{e}$, $\mathbf{e}_1$, $e_2$, and $\mathbf{y}$ of K-PKE. Its input is $64\eta$ bytes of output of the pseudorandom function $\mathrm{PRF}_\eta$, that is, $512\eta$ bits. For every coefficient, it takes $2\eta$ consecutive bits and returns the number of ones among the first $\eta$ bits minus the number of ones among the next $\eta$ bits:

$$
f_i = \sum_{j=0}^{\eta-1} b_{2i\eta + j} \;-\; \sum_{j=0}^{\eta-1} b_{2i\eta + \eta + j} \pmod q
$$

Both sums follow the binomial distribution $\mathrm{Bin}(\eta, \tfrac{1}{2})$, so every coefficient lies in $[-\eta, \eta]$, has mean 0 and variance $\eta/2$, and takes the value $x$ with probability $\binom{2\eta}{\eta + x} / 2^{2\eta}$. This centered binomial distribution (CBD) approximates the discrete Gaussian noise of the learning with errors (LWE) problem [3] using only bit counting, without floating-point arithmetic. ML-KEM uses $\eta = 3$ for $\mathbf{s}$, $\mathbf{e}$, and $\mathbf{y}$ in ML-KEM-512 and $\eta = 2$ in all other cases.

The implementation reuses `bytes_to_bits` from `compress.py`, reshapes the bits into a $256 \times 2\eta$ array, and sums its two halves row by row. Negative values are returned in canonical form, for example, $-1$ as 3328.

### 3.7 K-PKE and ML-KEM

Together, `src/pke.py` and `src/kem.py` form the top layer of our project, combining the lower-level modules from Sections 3.3–3.6 into a complete key encapsulation mechanism. In `src/pke.py`, we implement the three K-PKE functions from Section 2.4 and FIPS 203 (Algorithms 13–15) [1]. `k_pke_keygen` creates the matrix $\hat{\mathbf{A}}$ and the secret noise vectors, computes $\hat{\mathbf{t}} = \hat{\mathbf{A}} \circ \hat{\mathbf{s}} + \hat{\mathbf{e}}$ in the NTT domain (Section 2.3), and encodes both keys into bytes. `k_pke_encrypt` decodes the public key, adds fresh encryption noise to the message, and compresses the result into a ciphertext $c$. `k_pke_decrypt` decompresses $c$, removes the secret term $\hat{\mathbf{s}}^\top \circ \mathrm{NTT}(\mathbf{u})$, and recovers the 32 B message.

In `src/kem.py`, we build the full KEM from Sections 2.1 and 2.4 (Algorithms 16–21) on top of K-PKE [1]. We first define three deterministic `_internal` functions that take fixed seeds for testing. `ml_kem_keygen_internal` calls `k_pke_keygen` and joins $\mathsf{dk}_{\mathrm{PKE}}$, $\mathsf{ek}$, $H(\mathsf{ek})$, and $z$ into the decapsulation key $\mathsf{dk}$. `ml_kem_encaps_internal` derives the shared key $K$ and the randomness $r$ from the message and the public-key hash, and then encrypts the message.

`ml_kem_decaps_internal` implements the FO transform with implicit rejection (Section 2.4): it unpacks $\mathsf{dk}$, decrypts the message, and re-encrypts it to get a candidate ciphertext $c'$. It also computes a fallback key $\bar{K} = J(z \,\|\, c)$ on every call. We compare $c$ and $c'$ with `secrets.compare_digest` and return $\bar{K}$ if they differ, so invalid ciphertexts fail silently.

Next, we wrap these helpers in three public functions that add randomness and check all inputs against the sizes in Table 1 (Section 2.5) and FIPS 203 (Section 7) [1]. `ml_kem_keygen` draws fresh 32 B seeds $d$ and $z$ via `secrets.token_bytes`. `ml_kem_encaps` checks the length of $\mathsf{ek}$ and ensures that every coefficient is below $q$ before drawing a random message. `ml_kem_decaps` checks the lengths of $c$ and $\mathsf{dk}$ and verifies the stored hash $H(\mathsf{ek})$, raising `ValueError` on any error. In Section 4, we verify this implementation with tests and experiments.

## 4 Experiments

In this section, we validate our ML-KEM implementation and study its empirical behavior. First, we check correctness and bit-for-bit conformance against kyber-py using our automated test suite (Section 4.1) [5]. Next, we examine the sampled noise, the compression error, the decryption noise, the noise scaling limits, and the execution times (Sections 4.2–4.6).

### 4.1 Unit and Conformance Tests

*Table 3. Test files and what they check*

| Test file | Tests | What is checked |
| --- | --- | --- |
| `tests/test_params.py` | 2 | Primitive root, `N_INV`, and parameter-set sizes vs. kyber-py |
| `tests/test_crypto_primitives.py` | 23 | $H$, $G$, $J$, $\mathrm{PRF}$, and $\mathrm{XOF}$ vs. kyber-py, domain separation, input checks |
| `tests/test_polynomial.py` | 50 | Ring addition, subtraction, negacyclic schoolbook multiplication, overflow safety |
| `tests/test_ntt.py` | 53 | `ZETAS`/`GAMMAS`, NTT round trips, `multiply_ntts`, `dot`, and `matvec` vs. kyber-py |
| `tests/test_ntt_independent.py` | 25 | Oracle-free mathematical checks of the NTT definition, linearity, and multiplication |
| `tests/test_sampling.py` | 23 | `sample_poly_cbd` distribution and `sample_ntt` matrix indexing vs. kyber-py |
| `tests/test_compression.py` | 102 | Exhaustive `compress`/`decompress` bounds and `byte_encode`/`byte_decode` vs. kyber-py |
| `tests/test_pke.py` | 9 | K-PKE bit-for-bit parity with kyber-py, round trip, and determinism (all three variants) |
| `tests/test_kem.py` | 21 | ML-KEM bit-for-bit parity, bidirectional interoperability, implicit rejection, input checks |
| `tests/test_primitives.py` | 3 | Environment smoke checks for NumPy, `hashlib`, and kyber-py |
| **Total** | **311** | All 311 tests pass across ML-KEM-512, ML-KEM-768, and ML-KEM-1024 |

Table 3 summarizes our pytest suite, in which all 311 tests pass across ML-KEM-512, ML-KEM-768, and ML-KEM-1024. We verify every low-level module independently and also check `src/pke.py` and `src/kem.py` against kyber-py [5]. On fixed seeds, our internal functions produce $\mathsf{ek}$, $\mathsf{dk}$, $c$, and $K$ that match kyber-py bit for bit. We also run bidirectional interoperability tests: keys from our code work with kyber-py encapsulation, and keys from kyber-py work with our encapsulation.

Because a simple round-trip test can pass even if the FO transform is broken, we test implicit rejection directly. We flip one bit in a valid ciphertext and confirm that `ml_kem_decaps` returns the exact fallback key $J(z \,\|\, c)$, matching kyber-py [5]. Finally, we test all input checks from Section 7 of FIPS 203 [1]. Both `ml_kem_encaps` and `ml_kem_decaps` raise `ValueError` on wrong key or ciphertext lengths, on non-canonical coefficients ($\ge 3329$) in $\mathsf{ek}$, and on a corrupted hash inside $\mathsf{dk}$.

### 4.2 Distribution of the Sampled Noise

This experiment checks that the noise produced by `sample_poly_cbd` follows the distribution specified in FIPS 203 [1]. We sampled 1000 polynomials for each $\eta \in \{2, 3\}$, that is, 256,000 coefficients each, feeding the function with PRF output exactly as K-PKE does: four random 32-byte seeds $\sigma$ and the counters $N = 0, \ldots, 249$. The seed of the random generator is fixed, so the experiment gives the same result on every run.

![Fig. 4](../viz/out/fig2_cbd.png)

*Fig. 4. Relative frequency of the coefficients returned by `sample_poly_cbd` (bars) and the theoretical centered binomial distribution $\binom{2\eta}{\eta + x}/4^\eta$ (black marks) for $\eta = 2$ and $\eta = 3$*

Fig. 4 shows that the sampled frequencies agree with the theoretical probabilities for every value: the largest difference is 0.0018, which is consistent with random variation for this sample size. The measured mean is 0.0004 for $\eta = 2$ and 0.0045 for $\eta = 3$, and the measured variance is 0.999 and 1.503, against the theoretical values 0 and $\eta/2 = 1$ and $1.5$. No coefficient lies outside $[-\eta, \eta]$. The noise is therefore small, symmetric around zero, and distributed as specified, which is the property on which both the correctness of decryption and the hardness of Module-LWE rely. The next experiment adds the second source of error in a ciphertext, the rounding introduced by compression.

### 4.3 Compression Error

This experiment measures the error introduced by compression for every coefficient. We applied $\mathrm{Compress}_d$ followed by $\mathrm{Decompress}_d$ to all 3329 values $x \in \mathbb{Z}_q$ for $d \in \{1, 4, 5, 10, 11\}$ and measured the error $(x' - x) \bmod^{\pm} q$ on the circle $\mathbb{Z}_q$.

![Fig. 5](../viz/out/fig3_compression.png)

*Fig. 5. Top: the round trip $\mathrm{Decompress}_d(\mathrm{Compress}_d(x))$ for all $x \in \mathbb{Z}_q$, with a zoom on $d = 10$ and $d = 11$. Bottom: the rounding error for each $d$, with the bound $\lceil q / 2^{d+1} \rfloor$ shown as dashed lines*

The round trip in Fig. 5 is a staircase with $2^d$ levels around the line $y = x$. For $d = 1$, only the two values 0 and 1665 remain, which is how a message bit is decoded. The maximum error is 832, 104, 52, 2, and 1 for $d = 1$, 4, 5, 10, and 11, exactly the bound given in Table 4, so the bound is tight and never exceeded.

*Table 4. Compression parameters and measured error over all 3329 values of $x$*

| $d$ | Levels $2^d$ | Step $q / 2^d$ | Bound $\lceil q / 2^{d+1} \rfloor$ | Measured maximum error |
| --- | --- | --- | --- | --- |
| 1 | 2 | 1664.50 | 832 | 832 |
| 4 | 16 | 208.06 | 104 | 104 |
| 5 | 32 | 104.03 | 52 | 52 |
| 10 | 1024 | 3.25 | 2 | 2 |
| 11 | 2048 | 1.63 | 1 | 1 |

Each bit removed doubles the error, which explains the choice of parameters in ML-KEM. The vector $\mathbf{u}$ is compressed to $d_u = 10$ or 11 bits, because its error is later multiplied by the secret key, while $v$, whose error is added only once, is compressed to $d_v = 4$ or 5 bits. With these choices, the ciphertext of ML-KEM-768 takes 1088 B instead of 1536 B. Compression thus reduces the ciphertext size at the cost of a small and strictly bounded error, which adds to the noise shown in Fig. 4.

### 4.4 Noise During Decryption

In this experiment, we measure how large the decryption error is and where it comes from. As derived in Section 2.4, the error of a coefficient of $w$ is the sum of five terms: the product $\mathbf{e}^\top \mathbf{y}$ of the key error and the encryption randomness, the product $-\mathbf{s}^\top \mathbf{e}_1$ of the secret key and the encryption error, the error $e_2$, the rounding error of $v$, and the secret key times the rounding error of $\mathbf{u}$. To observe these terms separately, the script `viz/kpke_internals.py` repeats K-PKE key generation, encryption, and decryption with the internal values exposed. For every run, it checks that the encapsulation key, the ciphertext, and the decrypted message are identical byte for byte to those produced by `src/pke.py`, and that the five terms add up exactly to $w - \mu$. We ran 100 encryptions with random seeds for each parameter set, which gives 25,600 coefficients per set.

Fig. 6a shows the five terms for ML-KEM-768. The two products have a bell shape and reach about $\pm 120$, because every coefficient of a product is a sum of $256k$ small products. The error $e_2$ is a single CBD sample and never exceeds 2. The rounding error of $v$ is spread uniformly up to $q/2^{d_v+1} \approx 104$, as expected from rounding to four bits.

![Fig. 6a](../viz/out/noise_1_ingredients_768.png)

*Fig. 6a. The five terms of the decryption error of ML-KEM-768, measured separately over 100 encryptions*

Fig. 6b shows the sum of all five terms against the decoding limit $q/4 = 832$. The largest error we observed was 261, less than a third of the limit, and no message bit was decoded incorrectly. This margin is what allows the receiver to round $w$ safely, as described in Section 2.4.

![Fig. 6b](../viz/out/noise_2_total_768.png)

*Fig. 6b. Total decryption error of ML-KEM-768 over 100 encryptions against the limit $q/4$, beyond which a bit is decoded incorrectly*

Table 5 summarizes the same measurement for all three parameter sets. ML-KEM-1024 has the smallest total error despite the largest dimension, because it sends $\mathbf{u}$ and $v$ with one more bit per coefficient ($d_u = 11$, $d_v = 5$), which halves the rounding error of $v$. ML-KEM-512 has the largest error because of its wider key noise ($\eta_1 = 3$). In all cases, the error stays far below the limit, in line with the decryption failure probabilities of about $2^{-139}$, $2^{-165}$, and $2^{-175}$ stated in FIPS 203 [1]. Section 4.5 examines how much larger the errors would have to be for decryption to fail.

*Table 5. Largest absolute value of each error term and of the total decryption error over 25,600 coefficients (100 encryptions)*

| Parameter set | $\mathbf{e}^\top \mathbf{y}$ | $-\mathbf{s}^\top \mathbf{e}_1$ | $e_2$ | Rounding of $v$ | $\mathbf{s}^\top \times$ rounding of $\mathbf{u}$ | Total | Std. dev. of total | Wrong bits |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ML-KEM-512 | 124 | 111 | 2 | 104 | 106 | 281 | 79.0 | 0 |
| ML-KEM-768 | 119 | 117 | 2 | 104 | 126 | 261 | 76.7 | 0 |
| ML-KEM-1024 | 126 | 132 | 2 | 52 | 82 | 228 | 57.3 | 0 |

### 4.5 Increasing the Noise Until Decryption Fails

In Section 4.4, normal decryption noise stayed well inside the $q/4$ margin. Here, we test how much extra noise ML-KEM-512 can tolerate before decryption fails. In `viz/noise_scaling.py`, we multiply the sampled error polynomials $\mathbf{e}$, $\mathbf{e}_1$, and $e_2$ by an integer scaling factor modulo $q$ while keeping $\mathbf{s}$ and $\mathbf{y}$ unchanged, and then run `k_pke_keygen`, `k_pke_encrypt`, and `k_pke_decrypt`.

Fig. 7a shows the decrypted coefficients $w$ on the circle $\mathbb{Z}_q$ (Section 2.4) for noise factors 1, 4, 8, and 16. At factors 1 and 4, points for bits 0 and 1 stay far from the decision boundaries at $q/4$ and $3q/4$, so every bit decodes correctly. At factor 8, the clusters nearly touch the boundaries, and at factor 16 many points cross over and appear in black as misdecoded bits.

![Fig. 7a](../viz/out/noise_circles.png)

*Fig. 7a. Decrypted coefficients $w$ on the circle $\mathbb{Z}_q$ in ML-KEM-512 for noise factors 1, 4, 8, and 16*

To quantify this transition, we measure the mean bit error rate (BER) across 30 trials (256 bits each) for integer factors from 1 to 40. As Fig. 7b shows, the BER stays at 0.00% up to factor 5, which means that standard ML-KEM-512 has a large safety margin against decryption errors. The first errors appear at factor 6 (0.10% BER) and climb steeply to 23.96% at factor 16. Above factor 35, the BER settles near 50% (50.01% at factor 36 and 50.55% at factor 40), where the recovered bits are no better than random guesses.

![Fig. 7b](../viz/out/noise_error_curve.png)

*Fig. 7b. Mean decryption bit error rate in ML-KEM-512 as a function of the noise scaling factor across 30 trials*

### 4.6 Performance

In `viz/performance.py`, we measure the execution times of `ml_kem_keygen`, `ml_kem_encaps`, and `ml_kem_decaps` across our three parameter sets. We use `time.perf_counter()` over 200 measured runs after 10 warm-up runs and report the mean and the standard deviation. Here, we compare only our own variants with each other to see how the running time scales with the security level.

![Fig. 8](../viz/out/performance.png)

*Fig. 8. Mean execution times and standard deviations of KeyGen, Encaps, and Decaps across the three ML-KEM variants (200 runs)*

As Fig. 8 shows, execution times grow steadily with the module rank $k$ from ML-KEM-512 to ML-KEM-1024, because the public matrix $\hat{\mathbf{A}}$ has $k \times k$ polynomials. Mean KeyGen, Encaps, and Decaps times rise from 4.22 ms, 4.96 ms, and 7.57 ms for ML-KEM-512 to 5.05 ms, 6.19 ms, and 8.81 ms for ML-KEM-768, and reach 7.75 ms, 9.10 ms, and 12.51 ms for ML-KEM-1024. In every variant, Decaps is the slowest operation, because the FO transform re-encrypts the recovered message inside decapsulation. The standard deviations are large compared with the means, since a pure-Python implementation is sensitive to timing noise from the operating system and the interpreter, so the individual values should be read as indicative rather than exact. In Section 5, we summarize our findings, discuss the limitations of this implementation, and outline future work.

## 5 Conclusions

<!-- Tymon's proposal for Martyna to review and edit (joint section). -->

In this project, we built a complete ML-KEM implementation in Python and NumPy from scratch, following FIPS 203 [1]. Our code covers all three parameter sets (ML-KEM-512, ML-KEM-768, and ML-KEM-1024) and mirrors the structure of the standard, from hash functions and NTT arithmetic to K-PKE and the FO transform. Alongside the code, we prepared a series of figures and diagrams that walk through the whole concept step by step, from the key exchange itself and the role of noise in Module-LWE to the decoding of the message and the sources of error, so that the scheme can be understood and not only executed.

We achieved our main goal of bit-for-bit conformance with FIPS 203. All 311 tests in our pytest suite pass, confirming exact bit-for-bit parity and bidirectional interoperability with kyber-py [5], correct implicit rejection, and full Section 7 input validation. Our experiments in Section 4 also confirmed the expected noise distribution, a bounded compression error, a wide safety margin against decryption failure, and predictable runtime scaling across the three variants.

Despite these results, our implementation is strictly educational and is not ready for production use. It does not run in constant time: the Python interpreter, NumPy operations, and the `if`-based key selection in `ml_kem_decaps_internal` can leak timing information. In addition, pure-Python NTT loops are much slower than low-level implementations, and we do not zeroize secret keys in memory.

We see several promising directions for further development of this project. Rewriting the performance-critical routines in C or Rust could bring constant-time execution with branchless key selection and hardware acceleration. Integrating the official NIST Known Answer Tests (KAT) from the Automated Cryptographic Validation Protocol (ACVP) test vectors [8] would also add an independent check alongside kyber-py. Finally, the same Module-LWE and NTT foundation opens the door to implementing the companion post-quantum signature standard, the Module-Lattice-Based Digital Signature Algorithm (ML-DSA, FIPS 204) [7].

## References

[1] National Institute of Standards and Technology, "Module-Lattice-Based Key-Encapsulation Mechanism Standard," FIPS 203, Aug. 2024, doi: 10.6028/NIST.FIPS.203.

[2] J. Bos, L. Ducas, E. Kiltz, T. Lepoint, V. Lyubashevsky, J. M. Schanck, P. Schwabe, G. Seiler, and D. Stehlé, "CRYSTALS – Kyber: A CCA-Secure Module-Lattice-Based KEM," in Proc. IEEE European Symposium on Security and Privacy (EuroS&P), pp. 353–367, 2018, doi: 10.1109/EuroSP.2018.00032.

[3] O. Regev, "On Lattices, Learning with Errors, Random Linear Codes, and Cryptography," in Proc. 37th ACM Symposium on Theory of Computing (STOC), pp. 84–93, 2005, doi: 10.1145/1060590.1060603.

[4] A. Langlois and D. Stehlé, "Worst-Case to Average-Case Reductions for Module Lattices," Designs, Codes and Cryptography, vol. 75, no. 3, pp. 565–599, 2015, doi: 10.1007/s10623-014-9938-4.

[5] G. Pope, "kyber-py: A pure Python implementation of ML-KEM (FIPS 203) and CRYSTALS-Kyber," version 1.2.0. [Online]. Available: https://github.com/GiacomoPope/kyber-py

[6] National Institute of Standards and Technology, "Post-Quantum Cryptography." [Online]. Available: https://csrc.nist.gov/projects/post-quantum-cryptography

[7] National Institute of Standards and Technology, "Module-Lattice-Based Digital Signature Standard," FIPS 204, Aug. 2024, doi: 10.6028/NIST.FIPS.204.

[8] National Institute of Standards and Technology, "ACVP-Server: Automated Cryptographic Validation Protocol Test Vectors." [Online]. Available: https://github.com/usnistgov/ACVP-Server

[9] P. W. Shor, "Polynomial-Time Algorithms for Prime Factorization and Discrete Logarithms on a Quantum Computer," SIAM Journal on Computing, vol. 26, no. 5, pp. 1484–1509, 1997, doi: 10.1137/S0097539795293172.

[10] E. Fujisaki and T. Okamoto, "Secure Integration of Asymmetric and Symmetric Encryption Schemes," in Advances in Cryptology – CRYPTO '99, Lecture Notes in Computer Science, vol. 1666, Springer, 1999, pp. 537–554, doi: 10.1007/3-540-48405-1_34.

[11] D. Hofheinz, K. Hövelmanns, and E. Kiltz, "A Modular Analysis of the Fujisaki-Okamoto Transformation," in Theory of Cryptography – TCC 2017, Lecture Notes in Computer Science, vol. 10677, Springer, 2017, pp. 341–371, doi: 10.1007/978-3-319-70500-2_12.

[12] A. Langley, M. Hamburg, and S. Turner, "Elliptic Curves for Security," RFC 7748, Internet Engineering Task Force, Jan. 2016, doi: 10.17487/RFC7748.
