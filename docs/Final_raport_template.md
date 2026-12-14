# Post-Quantum Cryptography: Lattice-Based Foundations of ML-KEM
**Authors:** Tymon Woźniak, Martyna Peukert, Kacper Ślęzak

**Group:** 9

**Course:** Secure Communications Systems

**Department:** Institude of Telecommunications and Cybersecurity

**Faculty:** The Faculty of Computer Science, Electronics and Telecommunications

**Date:** 9.12.2026

## Abstract

Large quantum computers can break the RSA and elliptic-curve key exchanges that protect today's Internet traffic. NIST has standardized ML-KEM (FIPS 203), a key encapsulation mechanism based on the Module Learning With Errors problem. We implemented ML-KEM from scratch in Python using NumPy for all three parameter sets, first with schoolbook polynomial multiplication and then with the number-theoretic transform. In 311 tests, our keys, ciphertexts, and shared secrets match the reference library kyber-py bit for bit, and implicit rejection and the input checks work as specified. Our experiments confirm the expected noise distribution and the bound on the compression error. The decryption error stayed at most 281, far below the limit of 832, and decryption started to fail only when the errors were scaled up six times. The implementation is educational and not constant-time, hence it is not secure from timing side-channel attacks.

## 1 Introduction

Most secure connections on the Internet start with a key exchange based on Rivest–Shamir–Adleman (RSA) or elliptic curves. Shor's algorithm breaks both in polynomial time on a large enough quantum computer [1]. Such computers do not exist yet, but an adversary can record encrypted traffic today and decrypt it later, so long-lived secrets need quantum-resistant key exchange now.

For this reason, the National Institute of Standards and Technology (NIST) ran a standardization process for post-quantum cryptography [2]. Its first key exchange standard is the Module-Lattice-Based Key-Encapsulation Mechanism (ML-KEM), published in August 2024 as Federal Information Processing Standard (FIPS) 203 [3]. ML-KEM is derived from CRYSTALS-Kyber [4], and its security rests on the Module Learning With Errors problem, which is believed to be hard even for quantum computers. CrypTool-Online provides an educational presentation of Kyber (ML-KEM) together with an open-source JavaScript implementation [5].

Our project had two goals. The first one was to implement ML-KEM from scratch in Python for all three parameter sets, so that for the same random inputs it produces exactly the same keys, ciphertexts, and shared secrets as the reference library kyber-py [6]. The second goal was educational: to show why decryption is correct even though every ciphertext contains random noise, and why the same noise keeps the scheme secure.

We first built a prototype with schoolbook polynomial multiplication and then replaced it with the number-theoretic transform (NTT). We tested every module against kyber-py and ran experiments on the noise, the compression error, decryption failures, and the running time. Section 2 introduces the background, Section 3 describes our implementation, Section 4 presents the tests and experiments, and Section 5 concludes the report. A statement on the use of AI tools follows the conclusions.

## 2 Background

This section introduces the concepts needed to follow the rest of the report. We cover key encapsulation, the Learning With Errors problem, the polynomial ring of ML-KEM, the encryption scheme at its core, and the three parameter sets.

### 2.1 Key Encapsulation Mechanisms

A key encapsulation mechanism (KEM) establishes a shared secret key between two parties. KeyGen produces a public encapsulation key $\mathsf{ek}$ and a secret decapsulation key $\mathsf{dk}$. Encaps takes $\mathsf{ek}$ and returns a fresh random key $K$ and a ciphertext $c$, and Decaps recovers the same $K$ from $c$ with $\mathsf{dk}$. Unlike in public-key encryption, the sender does not choose the message, because $K$ is generated inside Encaps, which makes the interface harder to misuse. The key $K$ is then used by a fast symmetric cipher to protect the actual data.

Fig. 1 shows one key exchange between Alice and Bob. Only $\mathsf{ek}$ and $c$ travel over the network. The price of quantum resistance is their size: an ML-KEM-768 encapsulation key has 1184 B, while an X25519 public key used today has only 32 B [7].

![Fig. 1](../viz/out/fig1_key_exchange.png)

*Fig. 1. Key exchange with ML-KEM between Alice and Bob, with the sizes of the exchanged values for ML-KEM-512, ML-KEM-768, and ML-KEM-1024*

### 2.2 Learning With Errors and Module-LWE

The Learning With Errors (LWE) problem was introduced by Regev [8]. Given a random public matrix $\mathbf{A}$ and $\mathbf{b} = \mathbf{A}\mathbf{s} + \mathbf{e} \bmod q$, where $\mathbf{s}$ is secret and $\mathbf{e}$ is a vector of small random errors, the task is to find $\mathbf{s}$. Without $\mathbf{e}$, Gaussian elimination solves the system in polynomial time.

Fig. 2a and Fig. 2b show a toy example with four unknowns and $q = 97$. Without noise, elimination recovers the secret $(78, 8, 17, 22)$ (Fig. 2a). With errors of only $-1$, $-1$, $+2$, and $+1$, it returns $(15, 0, 76, 71)$ (Fig. 2b), because elimination multiplies by inverses modulo $q$ and turns a small error into a random one.

![Fig. 2a](../viz/out/lwe_1_without_noise.png)

*Fig. 2a. Toy LWE example with four unknowns modulo 97 without noise, where Gaussian elimination recovers the secret*

![Fig. 2b](../viz/out/lwe_2_with_noise.png)

*Fig. 2b. The same LWE example with errors of at most 2, where the values recovered by Gaussian elimination are unrelated to the secret*

An attacker using elimination would have to guess the whole error vector. If each error coefficient is zero with probability $6/16$, as in ML-KEM, all 768 of them are zero with probability $(6/16)^{768} \approx 10^{-327}$. Lattice-reduction attacks do much better than guessing, but their cost still grows exponentially with the dimension.

ML-KEM uses Module-LWE [9], in which the entries of $\mathbf{A}$, $\mathbf{s}$, and $\mathbf{e}$ are polynomials with 256 coefficients and $\mathbf{A}$ is a $k \times k$ matrix. This structure makes the keys much shorter than in plain LWE of dimension $256k$, while the best known attacks do not benefit noticeably from it.

### 2.3 The Polynomial Ring and the Number-Theoretic Transform

ML-KEM computes in the ring $R_q = \mathbb{Z}_q[X]/(X^{256} + 1)$ with $q = 3329$, that is, with polynomials of degree below 256 and coefficients modulo $q$. Polynomials are multiplied as usual and reduced with $X^{256} = -1$. Done directly, this schoolbook multiplication needs $256^2 = 65{,}536$ coefficient products.

The modulus makes a faster method possible. Since $q - 1 = 13 \cdot 256$, $\mathbb{Z}_q$ contains a primitive 256th root of unity $\zeta = 17$, and $X^{256} + 1$ splits into 128 factors $X^2 - \zeta^{2\,\mathrm{BitRev}_7(i) + 1}$. The NTT maps a polynomial to its remainders modulo these factors in $O(n \log n)$ operations, so a product becomes 128 independent products of degree-one polynomials. ML-KEM even samples $\mathbf{A}$ directly in the NTT domain and stores $\mathbf{t}$ and $\mathbf{s}$ there, which saves most transforms.

### 2.4 K-PKE and the Fujisaki–Okamoto Transform

The core of ML-KEM is the public-key encryption scheme K-PKE. Key generation expands the matrix $\mathbf{A}$ from a 32-byte seed $\rho$ and samples small $\mathbf{s}$ and $\mathbf{e}$ from the centered binomial distribution (CBD). The public key is $\mathbf{t} = \mathbf{A}\mathbf{s} + \mathbf{e}$ together with $\rho$, which is a Module-LWE instance, and the secret key is $\mathbf{s}$. To encrypt a 32-byte message $m$, the sender samples small $\mathbf{y}$, $\mathbf{e}_1$, and $e_2$ and computes

$$\mathbf{u} = \mathbf{A}^\top \mathbf{y} + \mathbf{e}_1, \qquad v = \mathbf{t}^\top \mathbf{y} + e_2 + \mu,$$

where $\mu$ maps bit 0 to 0 and bit 1 to $\lceil q/2 \rceil = 1665$. Then $\mathbf{u}$ and $v$ are compressed to $d_u$ and $d_v$ bits per coefficient. The receiver computes $w = v - \mathbf{s}^\top \mathbf{u}$, in which the large terms $\mathbf{s}^\top \mathbf{A}^\top \mathbf{y}$ cancel:

$$w = \mu + \mathbf{e}^\top \mathbf{y} - \mathbf{s}^\top \mathbf{e}_1 + e_2 + \text{(rounding errors of the compression)}.$$

Each coefficient of $w$ is decoded as the nearer of 0 and $q/2$, which is correct as long as its error stays below $q/4 \approx 832$.

On a circle, where $x \in \mathbb{Z}_q$ is drawn at the angle $2\pi x/q$, the values 0 and $q/2$ lie on opposite sides. Fig. 3a follows one ML-KEM-768 encryption: the coefficients of $w$ form two narrow clusters around 0 and $q/2$, and decoding by halves of the circle gives all 256 bits correctly.

![Fig. 3a](../viz/out/message_encoding_768.png)

*Fig. 3a. Message bits of one ML-KEM-768 encryption on the circle $\mathbb{Z}_q$: encoding, the received coefficients $w$, and decoding by halves of the circle*

Fig. 3b shows why an eavesdropper cannot do the same. For them, the message in $v$ is hidden under $\mathbf{t}^\top \mathbf{y}$, which is uniform over the whole circle. Rounding $v$ gives 127 correct bits out of 256, and subtracting $\mathbf{s}'^\top \mathbf{u}$ for a guessed key $\mathbf{s}'$ gives 126, which is no better than tossing a coin. Only the owner of $\mathbf{s}$ can cancel the large term.

![Fig. 3b](../viz/out/message_attacker_768.png)

*Fig. 3b. The receiver compared with an eavesdropper who rounds $v$ directly or subtracts $\mathbf{s}'^\top \mathbf{u}$ for a guessed key $\mathbf{s}'$, for the same ML-KEM-768 ciphertext*

K-PKE alone is secure only against passive attackers, since an active attacker could send modified ciphertexts and watch whether decryption succeeds. ML-KEM therefore wraps it in a variant of the Fujisaki–Okamoto (FO) transform [10], [11]. Encaps picks a random $m$, derives $(K, r) = G(m \,\|\, H(\mathsf{ek}))$, and encrypts $m$ with the randomness $r$. Decaps decrypts $m'$, encrypts it again, and returns $K'$ only if the result equals the received ciphertext. Otherwise, it returns $J(z \,\|\, c)$, a pseudorandom key derived from a secret $z$ stored in $\mathsf{dk}$. This implicit rejection gives the attacker no observable difference between valid and invalid ciphertexts.

### 2.5 Parameter Sets

*Table 1. ML-KEM parameter sets defined in FIPS 203 [3]*

| Parameter set | $k$ | $\eta_1$ | $\eta_2$ | $d_u$ | $d_v$ | $\mathsf{ek}$ | $\mathsf{dk}$ | $c$ | $K$ |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ML-KEM-512 | 2 | 3 | 2 | 10 | 4 | 800 B | 1632 B | 768 B | 32 B |
| ML-KEM-768 | 3 | 2 | 2 | 10 | 4 | 1184 B | 2400 B | 1088 B | 32 B |
| ML-KEM-1024 | 4 | 2 | 2 | 11 | 5 | 1568 B | 3168 B | 1568 B | 32 B |

Table 1 lists the three parameter sets. The module rank $k$ gives the Module-LWE dimension $256k$ and the NIST security categories one, three, and five. The parameters $\eta_1$ and $\eta_2$ set the width of the noise, which is wider in ML-KEM-512 key generation ($\eta_1 = 3$) to compensate for the smaller dimension, and $d_u$ and $d_v$ trade the ciphertext size against the compression error.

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
| kyber-py | 1.2.0 (pinned) | Reference implementation used as a test oracle [6] |
| Ruff | 0.6 or later | Linting and formatting |
| Matplotlib | 3.8 or later | Figures in Sections 2 and 4 |

We pinned the reference library kyber-py [6] to an exact version because several tests call its internal functions (for example, the per-coefficient compression helpers and the generation of the public matrix), which may change between releases. It is imported only in the `tests/` directory, never in `src/`, so the implementation itself does not rely on it.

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

The source code, the tests, and the scripts for all figures are publicly available at https://github.com/nix746/ml-kem. Listing 2 shows the structure of the repository. Its modules mirror the sections of FIPS 203 [3], so that every function can be checked against the algorithm it implements.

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

The module `params.py` holds the constants `N = 256`, `Q = 3329`, `ZETA = 17`, and `N_INV = 3303` ($128^{-1} \bmod q$). A parameter set is an immutable data class `MLKEMParams` with the fields $k$, $\eta_1$, $\eta_2$, $d_u$, and $d_v$. The key and ciphertext sizes are computed from these fields, $|\mathsf{ek}| = 384k + 32$, $|\mathsf{dk}| = 768k + 96$, and $|c| = 32(d_u k + d_v)$ bytes, so they cannot get out of sync with them.

The module `crypto_primitives.py` implements the symmetric functions of FIPS 203, Section 4.1, with `hashlib`: $H$ is SHA3-256, $G$ is SHA3-512 split into two halves, $J$ is SHAKE256 with 32 bytes of output, the pseudorandom function (PRF) $\mathrm{PRF}_\eta$ is SHAKE256 with $64\eta$ bytes of output, and the extendable-output function (XOF) is SHAKE128. FIPS 203 squeezes the XOF incrementally, while we request a fixed number of bytes at once, which is equivalent because a longer SHAKE output starts with the shorter one. One detail needed care: key generation applies $G$ to $d \,\|\, k$, not to $d$ alone. This domain separation is new in the final standard, so code that follows the original Kyber produces different keys.

The function `sample_ntt` (FIPS 203, Algorithm 7) expands $\rho$ into the matrix $\hat{\mathbf{A}}$ directly in the NTT domain, with the XOF input $\rho \,\|\, j \,\|\, i$. Every three bytes give two 12-bit candidates, and only those below $q$ are accepted. We request 840 bytes, which give about 455 accepted candidates on average, and double the length in the rare case that fewer than 256 are accepted. The tests compare the whole matrix with kyber-py, which also catches swapped indices.

### 3.4 Polynomial Arithmetic and the NTT

We store a polynomial as a NumPy `int64` array of 256 coefficients in $[0, q)$, a vector as an array of shape $(k, 256)$, and a matrix as an array of shape $(k, k, 256)$. In the first phase, `schoolbook_mul` computed the full product of 511 coefficients and subtracted its upper half from the lower half, which applies $X^{256} = -1$. It needs 64-bit integers, because one coefficient can reach $256 (q-1)^2 \approx 2.8 \cdot 10^9$, which would silently overflow a 32-bit integer. This was enough for a complete and correct prototype.

In the second phase, we implemented the NTT as in FIPS 203, Algorithms 9–12 [3]. The tables `ZETAS[i]` $= \zeta^{\mathrm{BitRev}_7(i)} \bmod q$ and `GAMMAS[i]` $= \zeta^{2\,\mathrm{BitRev}_7(i)+1} \bmod q$ are computed once at import. The function `ntt` runs seven layers of butterflies $(f_j, f_{j+\ell}) \mapsto (f_j + \zeta f_{j+\ell},\; f_j - \zeta f_{j+\ell})$ for $\ell = 128, 64, \ldots, 2$, and `inv_ntt` reverses them and multiplies the result by 3303. The function `base_case_multiply` computes $(a_0 + a_1 X)(b_0 + b_1 X) \bmod (X^2 - \gamma_i) = (a_0 b_0 + a_1 b_1 \gamma_i) + (a_0 b_1 + a_1 b_0) X$, and `multiply_ntts` applies it to all 128 pairs. K-PKE uses only these functions and the helpers `dot`, `matvec`, `transpose`, and `ntt_vec` built on top of them.

We kept `schoolbook_mul` as an independent oracle. The tests check that `inv_ntt(multiply_ntts(ntt(f), ntt(g)))` equals `schoolbook_mul(f, g)` for random polynomials, which checks the NTT without relying on kyber-py.

### 3.5 Compression and Byte Encoding

The module `compress.py` converts polynomials between their arithmetic form and the byte strings that form keys and ciphertexts. It implements the four functions of FIPS 203, Section 4.2.1 [3], together with the bit conversions of Algorithms 3 and 4 on which they rely.

**Compression.** A coefficient $x \in \mathbb{Z}_q$ needs 12 bits. ML-KEM reduces most ciphertext coefficients to $d$ bits with

$$
\mathrm{Compress}_d(x) = \left\lceil \frac{2^d}{q} \, x \right\rfloor \bmod 2^d,
\qquad
\mathrm{Decompress}_d(y) = \left\lceil \frac{q}{2^d} \, y \right\rfloor
$$

for $d \in \{1, 4, 5, 10, 11\}$. Viewing $\mathbb{Z}_q$ as a circle divided into $2^d$ equal arcs, $\mathrm{Compress}_d$ returns the index of the nearest arc and $\mathrm{Decompress}_d$ returns its center. The round trip therefore loses information, but the error is bounded by $\lceil q / 2^{d+1} \rfloor$, which is 832, 104, 52, 2, and 1 for the five values of $d$. Both functions are evaluated with integer arithmetic only: the rounding $\lceil a / q \rfloor$ is computed as $\lfloor (a + \lfloor q/2 \rfloor) / q \rfloor$, which is exact because $q$ is odd, and the reduction modulo $2^d$ is a bit mask. Both functions accept a single polynomial or a whole vector of polynomials.

**Byte encoding.** $\mathrm{ByteEncode}_d$ (Algorithm 5) writes the $d$ bits of each of the 256 coefficients one after another, least significant bit first, and packs the resulting $256d$ bits into $32d$ bytes. $\mathrm{ByteDecode}_d$ (Algorithm 6) reverses the process. The implementation extracts all bits at once with NumPy broadcasting, as bit $j$ of coefficient $i$ is $\lfloor F[i] / 2^j \rfloor \bmod 2$. For $d = 12$, used for keys, $\mathrm{ByteDecode}_{12}$ reduces every 12-bit value modulo $q$, as required by FIPS 203. This reduction is what makes the encapsulation-key check of FIPS 203, Section 7.2 [3] possible: a key that contains a value of 3329 or more does not survive the round trip $\mathrm{ByteEncode}_{12}(\mathrm{ByteDecode}_{12}(\mathsf{ek}))$ unchanged and is rejected.

**Input validation.** Every function checks its parameter $d$, the shape of its input, the range of its values, and the length of byte strings, and raises `ValueError` otherwise. Without these checks, a value that does not fit into $d$ bits would be truncated silently, and the error would only appear later as a mismatching shared key.

### 3.6 Noise Sampling with the Centered Binomial Distribution

The function `sample_poly_cbd` in `sampling.py` implements $\mathrm{SamplePolyCBD}_\eta$ (FIPS 203, Algorithm 8) [3], which produces the noise polynomials $\mathbf{s}$, $\mathbf{e}$, $\mathbf{y}$, $\mathbf{e}_1$, and $e_2$. From $64\eta$ bytes of PRF output, it takes $2\eta$ bits per coefficient and subtracts the number of ones in the second half from the number of ones in the first half:

$$
f_i = \sum_{j=0}^{\eta-1} b_{2i\eta + j} \;-\; \sum_{j=0}^{\eta-1} b_{2i\eta + \eta + j} \pmod q
$$

Every coefficient thus lies in $[-\eta, \eta]$, has mean 0 and variance $\eta/2$, and equals $x$ with probability $\binom{2\eta}{\eta + x} / 2^{2\eta}$. The CBD approximates Gaussian noise using only bit counting. In the code, we reshape the bits from `bytes_to_bits` into a $256 \times 2\eta$ array and sum its two halves, and we store negative values modulo $q$, for example, $-1$ as 3328.

### 3.7 K-PKE and ML-KEM

Together, `src/pke.py` and `src/kem.py` form the top layer of our project, combining the lower-level modules from Sections 3.3–3.6 into a complete key encapsulation mechanism. In `src/pke.py`, we implement the three K-PKE functions from Section 2.4 and FIPS 203 (Algorithms 13–15) [3]. `k_pke_keygen` creates the matrix $\hat{\mathbf{A}}$ and the secret noise vectors, computes $\hat{\mathbf{t}} = \hat{\mathbf{A}} \circ \hat{\mathbf{s}} + \hat{\mathbf{e}}$ in the NTT domain (Section 2.3), and encodes both keys into bytes. `k_pke_encrypt` decodes the public key, adds fresh encryption noise to the message, and compresses the result into a ciphertext $c$. `k_pke_decrypt` decompresses $c$, removes the secret term $\hat{\mathbf{s}}^\top \circ \mathrm{NTT}(\mathbf{u})$, and recovers the 32 B message.

In `src/kem.py`, we build the full KEM from Sections 2.1 and 2.4 (Algorithms 16–21) on top of K-PKE [3]. We first define three deterministic `_internal` functions that take fixed seeds for testing. `ml_kem_keygen_internal` calls `k_pke_keygen` and joins $\mathsf{dk}_{\mathrm{PKE}}$, $\mathsf{ek}$, $H(\mathsf{ek})$, and $z$ into the decapsulation key $\mathsf{dk}$. `ml_kem_encaps_internal` derives the shared key $K$ and the randomness $r$ from the message and the public-key hash, and then encrypts the message.

`ml_kem_decaps_internal` implements the FO transform with implicit rejection (Section 2.4): it unpacks $\mathsf{dk}$, decrypts the message, and re-encrypts it to get a candidate ciphertext $c'$. It also computes a fallback key $\bar{K} = J(z \,\|\, c)$ on every call. We compare $c$ and $c'$ with `secrets.compare_digest` and return $\bar{K}$ if they differ, so invalid ciphertexts fail silently.

Next, we wrap these helpers in three public functions that add randomness and check all inputs against the sizes in Table 1 (Section 2.5) and FIPS 203 (Section 7) [3]. `ml_kem_keygen` draws fresh 32 B seeds $d$ and $z$ via `secrets.token_bytes`. `ml_kem_encaps` checks the length of $\mathsf{ek}$ and ensures that every coefficient is below $q$ before drawing a random message. `ml_kem_decaps` checks the lengths of $c$ and $\mathsf{dk}$ and verifies the stored hash $H(\mathsf{ek})$, raising `ValueError` on any error. In Section 4, we verify this implementation with tests and experiments.

## 4 Experiments

In this section, we validate our ML-KEM implementation and study its empirical behavior. First, we check correctness and bit-for-bit conformance against kyber-py using our automated test suite (Section 4.1) [6]. Next, we examine the sampled noise, the compression error, the decryption noise, the noise scaling limits, and the execution times (Sections 4.2–4.6).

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

Table 3 summarizes our pytest suite, in which all 311 tests pass across ML-KEM-512, ML-KEM-768, and ML-KEM-1024. We verify every low-level module independently and also check `src/pke.py` and `src/kem.py` against kyber-py [6]. On fixed seeds, our internal functions produce $\mathsf{ek}$, $\mathsf{dk}$, $c$, and $K$ that match kyber-py bit for bit. We also run bidirectional interoperability tests: keys from our code work with kyber-py encapsulation, and keys from kyber-py work with our encapsulation.

Because a simple round-trip test can pass even if the FO transform is broken, we test implicit rejection directly. We flip one bit in a valid ciphertext and confirm that `ml_kem_decaps` returns the exact fallback key $J(z \,\|\, c)$, matching kyber-py [6]. Finally, we test all input checks from Section 7 of FIPS 203 [3]. Both `ml_kem_encaps` and `ml_kem_decaps` raise `ValueError` on wrong key or ciphertext lengths, on non-canonical coefficients ($\ge 3329$) in $\mathsf{ek}$, and on a corrupted hash inside $\mathsf{dk}$.

### 4.2 Distribution of the Sampled Noise

This experiment checks that the noise produced by `sample_poly_cbd` follows the distribution specified in FIPS 203 [3]. We sampled 1000 polynomials for each $\eta \in \{2, 3\}$, that is, 256,000 coefficients each, feeding the function with PRF output exactly as K-PKE does: four random 32-byte seeds $\sigma$ and the counters $N = 0, \ldots, 249$. The seed of the random generator is fixed, so the experiment gives the same result on every run.

![Fig. 4](../viz/out/fig2_cbd.png)

*Fig. 4. Relative frequency of the coefficients returned by `sample_poly_cbd` (bars) and the theoretical centered binomial distribution $\binom{2\eta}{\eta + x}/4^\eta$ (black marks) for $\eta = 2$ and $\eta = 3$*

Fig. 4 shows that the sampled frequencies agree with the theoretical probabilities for every value: the largest difference is 0.0018, which is consistent with random variation for this sample size. The measured mean is 0.0004 for $\eta = 2$ and 0.0045 for $\eta = 3$, and the measured variance is 0.999 and 1.503, against the theoretical values 0 and $\eta/2 = 1$ and $1.5$. No coefficient lies outside $[-\eta, \eta]$. The noise is therefore small, symmetric around zero, and distributed as specified, which is the property on which both the correctness of decryption and the hardness of Module-LWE rely. The next experiment adds the second source of error in a ciphertext, the rounding introduced by compression.

### 4.3 Compression Error

This experiment measures the error introduced by compression for every coefficient. We applied $\mathrm{Compress}_d$ followed by $\mathrm{Decompress}_d$ to all 3329 values $x \in \mathbb{Z}_q$ for $d \in \{1, 4, 5, 10, 11\}$ and measured the error $(x' - x) \bmod^{\pm} q$ on the circle $\mathbb{Z}_q$.

![Fig. 5](../viz/out/fig3_compression.png)

*Fig. 5. Top: the round trip $\mathrm{Decompress}_d(\mathrm{Compress}_d(x))$ for all $x \in \mathbb{Z}_q$, zoomed in on $x = 1000$–$1020$ for $d = 10$ and $d = 11$. Bottom: how many values of $x$ give each error, with the bound $\lceil q / 2^{d+1} \rfloor$ shown as dashed lines*

The round trip in Fig. 5 is a staircase with $2^d$ levels around the line $y = x$. For $d = 1$, only the two values 0 and 1665 remain, which is how a message bit is decoded. The maximum error is 832, 104, 52, 2, and 1 for $d = 1$, 4, 5, 10, and 11, exactly the bound given in Table 4, so the bound is tight and never exceeded. The histograms in the bottom row show that the error is spread evenly over this range. For every $d$, each error value strictly inside the bound occurs exactly $2^d$ times, once per level. Only the two extreme values $\pm\lceil q / 2^{d+1} \rfloor$ can occur less often, because the step $q / 2^d$ is not an integer, so not every level reaches the bound exactly.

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

This experiment measures how large the decryption error is and where it comes from. As derived in Section 2.4, the error of a coefficient of $w$ is the sum of five terms: $\mathbf{e}^\top \mathbf{y}$, $-\mathbf{s}^\top \mathbf{e}_1$, $e_2$, the rounding error of $v$, and $\mathbf{s}^\top$ times the rounding error of $\mathbf{u}$. The script `viz/kpke_internals.py` repeats K-PKE with these values exposed. For every run, it checks that the keys, the ciphertext, and the message match `src/pke.py` byte for byte and that the five terms add up exactly to $w - \mu$. We ran 100 encryptions per parameter set, which gives 25,600 coefficients each.

Fig. 6a shows the five terms for ML-KEM-768. The two products are bell-shaped and reach about $\pm 120$, because each of their coefficients is a sum of $256k$ small products. The error $e_2$ never exceeds two, and the rounding error of $v$ is uniform up to $q/2^{d_v+1} \approx 104$.

![Fig. 6a](../viz/out/noise_1_ingredients_768.png)

*Fig. 6a. The five terms of the decryption error of ML-KEM-768, measured separately over 100 encryptions*

Fig. 6b shows the sum of the five terms. The largest error was 261, less than a third of the limit $q/4 = 832$, and no bit was decoded incorrectly.

![Fig. 6b](../viz/out/noise_2_total_768.png)

*Fig. 6b. Total decryption error of ML-KEM-768 over 100 encryptions against the limit $q/4$, beyond which a bit is decoded incorrectly*

Table 5 gives the same measurement for all three parameter sets. ML-KEM-1024 has the smallest error despite its dimension, because one more bit per coefficient ($d_v = 5$) halves the rounding error of $v$, while ML-KEM-512 has the largest because of its wider key noise ($\eta_1 = 3$). In all cases, the error stays far below the limit, in line with the failure probabilities of about $2^{-139}$, $2^{-165}$, and $2^{-175}$ given in FIPS 203 [3]. Section 4.5 examines how much larger the errors would have to be for decryption to fail.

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

In this project, we built a complete ML-KEM implementation in Python with NumPy from scratch, following FIPS 203 [3]. Our code covers all three parameter sets (ML-KEM-512, ML-KEM-768, and ML-KEM-1024) and mirrors the structure of the standard, from hash functions and NTT arithmetic to K-PKE and the FO transform.

We achieved our main goal of bit-for-bit parity with the kyber-py [6] reference implementation of FIPS 203. All 311 tests in our pytest suite pass, confirming correct implicit rejection and full Section 7 input validation. Our experiments in Section 4 also confirmed the expected noise distribution, a bounded compression error, a wide safety margin against decryption failure, and predictable runtime scaling across the three variants.

We also reached our second goal, to show why the scheme works. Our figures showcase the inner workings step by step: the key exchange between Alice and Bob, the noise that hides the secret in Module-LWE, the encoding of the message on the circle $\mathbb{Z}_q$, and the errors added by compression and by the noise itself. The visualizations make it clear why only the holder of the secret key can decrypt the message, and how much larger the errors would have to be before decryption fails.

Despite these results, our implementation is strictly educational and is not ready for production use. It does not run in constant time: the Python interpreter, NumPy operations, and the `if`-based key selection in `ml_kem_decaps_internal` can leak timing information. In addition, pure-Python NTT loops are much slower than low-level implementations, and we do not zeroize secret keys in memory.

We see several promising directions for further development of this project. Rewriting the performance-critical routines in C or Rust could bring constant-time execution with branchless key selection and hardware acceleration. Integrating the official NIST Known Answer Tests (KAT) from the Automated Cryptographic Validation Protocol (ACVP) test vectors [12] would also add an independent check alongside kyber-py. Finally, the same Module-LWE and NTT foundation opens the door to implementing the companion post-quantum signature standard, the Module-Lattice-Based Digital Signature Algorithm (ML-DSA, FIPS 204) [13].

## Use of AI Tools

We used large language models (LLMs) as a supporting tool in four areas of the project: in testing, by suggesting test cases and edge cases for our pytest suite; in visualization, by helping to write and refine the scripts that produce the figures; in debugging, by reviewing our code and pointing out bugs; and in verification, by helping us to check the correctness of the implementation against FIPS 203 [3]. We designed the implementation ourselves, and we checked every piece of code produced or changed with the help of an LLM with our test suite and against kyber-py [6] before merging it. All results reported in Section 4 come from running our own code.

## References

[1] P. W. Shor, "Polynomial-Time Algorithms for Prime Factorization and Discrete Logarithms on a Quantum Computer," SIAM Journal on Computing, vol. 26, no. 5, pp. 1484–1509, 1997, doi: 10.1137/S0097539795293172.

[2] National Institute of Standards and Technology, "Post-Quantum Cryptography." [Online]. Available: https://csrc.nist.gov/projects/post-quantum-cryptography (accessed Dec. 15, 2026).

[3] National Institute of Standards and Technology, "Module-Lattice-Based Key-Encapsulation Mechanism Standard," FIPS 203, Aug. 2024, doi: 10.6028/NIST.FIPS.203.

[4] J. Bos, L. Ducas, E. Kiltz, T. Lepoint, V. Lyubashevsky, J. M. Schanck, P. Schwabe, G. Seiler, and D. Stehlé, "CRYSTALS – Kyber: A CCA-Secure Module-Lattice-Based KEM," in Proc. IEEE European Symposium on Security and Privacy (EuroS&P), pp. 353–367, 2018, doi: 10.1109/EuroSP.2018.00032.

[5] CrypTool Contributors, "Kyber (ML-KEM)," CrypTool-Online. [Online]. Available: https://www.cryptool.org/en/cto/kyber/ (accessed Dec. 15, 2026).

[6] G. Pope, "kyber-py: A pure Python implementation of ML-KEM (FIPS 203) and CRYSTALS-Kyber," version 1.2.0. [Online]. Available: https://github.com/GiacomoPope/kyber-py (accessed Dec. 15, 2026).

[7] A. Langley, M. Hamburg, and S. Turner, "Elliptic Curves for Security," RFC 7748, Internet Engineering Task Force, Jan. 2016, doi: 10.17487/RFC7748.

[8] O. Regev, "On Lattices, Learning with Errors, Random Linear Codes, and Cryptography," in Proc. 37th ACM Symposium on Theory of Computing (STOC), pp. 84–93, 2005, doi: 10.1145/1060590.1060603.

[9] A. Langlois and D. Stehlé, "Worst-Case to Average-Case Reductions for Module Lattices," Designs, Codes and Cryptography, vol. 75, no. 3, pp. 565–599, 2015, doi: 10.1007/s10623-014-9938-4.

[10] E. Fujisaki and T. Okamoto, "Secure Integration of Asymmetric and Symmetric Encryption Schemes," in Advances in Cryptology – CRYPTO '99, Lecture Notes in Computer Science, vol. 1666, Springer, 1999, pp. 537–554, doi: 10.1007/3-540-48405-1_34.

[11] D. Hofheinz, K. Hövelmanns, and E. Kiltz, "A Modular Analysis of the Fujisaki-Okamoto Transformation," in Theory of Cryptography – TCC 2017, Lecture Notes in Computer Science, vol. 10677, Springer, 2017, pp. 341–371, doi: 10.1007/978-3-319-70500-2_12.

[12] National Institute of Standards and Technology, "ACVP-Server: Automated Cryptographic Validation Protocol Test Vectors." [Online]. Available: https://github.com/usnistgov/ACVP-Server (accessed Dec. 15, 2026).

[13] National Institute of Standards and Technology, "Module-Lattice-Based Digital Signature Standard," FIPS 204, Aug. 2024, doi: 10.6028/NIST.FIPS.204.
