# Post-Quantum Cryptography: Lattice-Based Foundations (ML-KEM)

A group project implementing the **NIST FIPS 203 (ML-KEM, derived from CRYSTALS-Kyber)** standard from scratch in Python and NumPy, for all three parameter sets (ML-KEM-512, ML-KEM-768, ML-KEM-1024). The security of ML-KEM rests on the **Module-LWE (Module Learning With Errors)** problem.

Our keys, ciphertexts, and shared secrets are identical bit for bit to those of the reference library [kyber-py](https://github.com/GiacomoPope/kyber-py), which the tests check for every variant.

Authors: Tymon Woźniak, Martyna Peukert, Kacper Ślęzak.

---

## Quick start

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
pytest -q
```

Then:

```powershell
python demo.py 768 --fixed      # one key exchange in the terminal, stage by stage
python viz/present.py           # the live presentation (figure windows, Enter = next stage)
```

`viz/present.py` needs a matplotlib backend that can open windows (Windows Python, or `sudo apt install python3-tk` in WSL). `python viz/present.py --from 3` starts at part 3, `--no-windows` runs it without figures.

## Project structure

```text
ml-kem/
├── src/                      the implementation (numpy + standard library only)
│   ├── params.py             constants n = 256, q = 3329 and the three parameter sets (FIPS 203, Section 8)
│   ├── crypto_primitives.py  hash functions H, G, J, PRF and XOF (Section 4.1)
│   ├── polynomial.py         arithmetic in R_q, schoolbook multiplication and the NTT (Section 4.3)
│   ├── sampling.py           SampleNTT and SamplePolyCBD (Section 4.2.2)
│   ├── compress.py           Compress, Decompress, ByteEncode and ByteDecode (Section 4.2.1)
│   ├── pke.py                K-PKE: KeyGen, Encrypt and Decrypt (Section 5)
│   └── kem.py                ML-KEM with the Fujisaki-Okamoto transform and input checks (Sections 6 and 7)
├── tests/                    311 pytest tests, kyber-py as the reference oracle
├── viz/                      figures for the report and the presentation (PNG files in viz/out/)
├── demo.py                   terminal walkthrough of one key exchange
└── docs/
    └── Final_raport_template.md   the final report
```

## Figures

Every figure in the report is made by a script in `viz/` and saved to `viz/out/`:

| Script | Figure in the report | Author |
| --- | --- | --- |
| `viz/fig1_key_exchange.py` | Fig. 1, key exchange between Alice and Bob | Martyna |
| `viz/lwe_toy.py` | Fig. 2a, 2b, toy LWE example (+ live slider) | Kacper |
| `viz/message_encoding.py` | Fig. 3a, 3b, message bits on the circle Z_q | Kacper |
| `viz/fig2_cbd.py` | Fig. 4, CBD noise distribution | Martyna |
| `viz/fig3_compression.py` | Fig. 5 and Table 4, compression error | Martyna |
| `viz/decryption_noise.py` | Fig. 6a, 6b and Table 5, decryption error (+ live slider) | Kacper |
| `viz/noise_scaling.py` | Fig. 7a, 7b, decryption failure under scaled noise | Tymon |
| `viz/performance.py` | Fig. 8, execution times | Tymon |

`viz/circle.py` and `viz/kpke_internals.py` are helpers: the first draws Z_q as a circle, the second repeats K-PKE with every intermediate value kept and checks it byte for byte against `src/pke.py`.

## Team guidelines

1. Production code (`src/`) uses only `numpy` and the Python standard library (`hashlib`, `os`, `secrets`).
2. The `kyber-py` library is used **only inside `tests/`** as a reference oracle.
3. Before every commit, run `ruff check`, `ruff format` and `pytest`.
4. The implementation is educational: it is not constant-time and must not be used in production.
