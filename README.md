# QPR — lossless predictive coding of BF16 language model weights

**Author: Nuno Rumor (independent researcher).** [English research preprint](docs/QPR11_EN.pdf) · [German research preprint](docs/QPR11_Volltext.pdf) · Bilingual edition DOI: [10.5281/zenodo.25776453](https://doi.org/10.5281/zenodo.25776453) · [All versions](https://doi.org/10.5281/zenodo.25776062) · [Original German preprint](https://doi.org/10.5281/zenodo.25776063).

Research reference implementation with full source, benchmark records, decoder, build scripts and a reproducibility guide. MIT-licensed project code. The upstream Qwen weights are separately licensed and are not redistributed here.

**10.298807 bits per unique BF16 weight** on Qwen3-0.6B, including all archive metadata; the original three safetensors shards were reconstructed byte-for-byte. This is a research archive codec, with sequential entropy decoding. No inference speed or GPU throughput claim is made.

## Results on the verified benchmark

| Stage | Size (bytes) | Bits/weight | Saved vs QPR8 (bytes) |
|---|---:|---:|---:|
| QPR6 | 769449722 | 10.327319 | −116890 |
| QPR8 | 769332832 | 10.325750 | 0 |
| QPR9 without neighbor context | 769321990 | 10.325605 | 10842 |
| QPR9 | 769319835 | 10.325576 | 12997 |
| QPR10 (exact row copies) | 768844360 | 10.319194 | 488472 |
| QPR11 (near row templates) | 767325395 | 10.298807 | 2007437 |

Denominator: 596,049,920 BF16 values (310 unique tensors). The byte-identical tied embedding and output matrices are counted once; both copies and the exact original headers are restored. 35.63% smaller than the unique BF16 payload. QPR10 and QPR11 are alternative extensions of QPR9, so their gains are not additive. See [measurements](data/results.csv), [byte comparison logs](data/verified.txt), [input hashes](data/original.sha256), [output archive hash](data/archive11.sha256), and [QPR8 measurements](baseline/qpr8/results.txt).

## Method and why QPR8/QPR9 matter

- **QPR2–QPR6:** reversible prediction using row/column scales, previous-row references, adaptive regression, mixture probability distributions and integer rANS entropy coding. The predicted value only defines a probability interval; decoding restores the exact original 16-bit word.
- **QPR8:** rank-codes reference indices from a graph of previously decoded references. The first reference is a direct distance; later references may use one of up to 255 deterministic candidates, or a direct distance on a miss. Mode 22 uses up to 64 recently added neighbors per already decoded reference. This changes metadata coding without losing any references or requiring near-identical rows. See [QPR8 English guide and source](baseline/qpr8/README.en.md).
- **QPR9:** adjusts the seven mantissa-bit probability splits using context (matrix role, exponent classes, prior prefix, available left/upper/previous-layer bits). Additional neighbor context provides 2,155 bytes net reduction on this checkpoint. The entropy coder retains every word.
- **QPR10/11:** optional use of exact duplicate or near-identical embedding rows. QPR11 stores two prototype rows, positions, template choices and exact modular differences, Zigzag-coded and compressed with LZMA. Selected rows are reconstructed before they can be referenced by later predictions.

**Model dependence.** An exploratory port by Claude to a modified Qwen3.8-27B checkpoint did not find the near-identical row clusters seen in the small model (sampled pair search). This is a negative observation from a modified checkpoint, not a result for the original 27B and not proof that no such relationships exist in other checkpoints. Its numerical compression result is intentionally excluded from this benchmark. QPR8 and QPR9 deserve evaluation independently of the QPR11 template gain; they do not depend on these clusters. The port did not implement QPR8/QPR9, so gains for them on 27B are unknown.

On Qwen3-0.6B, QPR11 selects 2,202 embedding rows with at least 512 of 1,024 identical raw words to templates 138380 and 151680 (zero-based). The rANS stream shrinks by 2,368,240 bytes and the new block costs 373,800 bytes, resulting in a net 1,994,440-byte gain over QPR9. Both prototypes and all side information are included. Selection is checkpoint-specific and was made after inspecting the data.

## Get started

Linux x86-64, Python 3.12 with NumPy 2.x, g++ (C++20), Bash, unzip, sha256sum and cmp. Allow roughly 20 GB free workspace for a full run; monitor actual disk and RAM usage. Do not run Python with -O. These are experimental programs for trusted inputs.

```bash
python -m venv .venv
source .venv/bin/activate
pip install numpy
python beispiele.py
```

### Obtain the exact tensor data

The recorded upstream revision is [Qwen/Qwen3-0.6B at c1899de289a04d12100db370d81485cdf75e47ca](https://huggingface.co/Qwen/Qwen3-0.6B/tree/c1899de289a04d12100db370d81485cdf75e47ca) (from the saved model companion files). Our historical benchmark uses a specific three-shard layout, not necessarily the layout distributed upstream. The repository includes the exact benchmark headers, not model weights. Obtain the upstream BF16 safetensors at that revision; place them in a local directory. Prepare the historical layout losslessly using:

```bash
python tools/prepare_shards.py /path/to/upstream-safetensors /path/to/benchmark-shards
python pruefung.py /path/to/benchmark-shards
```

The preparation helper reconstructs exact headers and tensor ordering, copies raw tensor bytes without casting, restores the tied output if absent, and refuses to accept a mismatched shard hash. The helper has been tested on the historical local shards; the remote upstream download has not been tested end-to-end. If the hashes fail, stop and check revision, dtype and tensor values. No claim is made for a different checkpoint. Expected filenames, sizes and hashes are defined in [data/original.sha256](data/original.sha256) and [model/](model/).

The quick check tests the prototypes, reversible deltas, LZMA block sizes and stored byte accounting. It does not rerun the full encoder. Compare its output with [kontrolle.txt](kontrolle.txt).

### Full historical pipeline

```bash
bash tools/reproduce_all.sh /path/to/benchmark-shards /path/to/new-run-directory
```

If you already have the exact QPR8 archive (hash in [data/archive.sha256](data/archive.sha256)), pass its absolute path as a third argument to skip rebuilding the predecessor stages. The wrapper creates a fresh directory, copies the experiment, symlinks the read-only inputs, and runs the original reproduction script.

The bundled QPR8 ZIP recursively includes QPR6, QPR5, QPR4, QPR3 and QPR2 dependencies. An unpacked browsable copy is in [baseline/](baseline/). The original scripts rely on the nested ZIPs and relative paths. The combined historical reproduction script has not been independently rerun from start to finish on another platform. Historical component-level trials and byte verification are recorded in the accompanying logs. Floating-point probability computations must agree on both ends; a cross-platform guarantee has not been established. If RAM is limited, avoid concurrent decoders (see data/check.sh).

### Decoder only (after building)

In a fresh output directory with `decode11.py`, `unpack.py`, `near.so`, `rank.so`, `read.py`, `indices.py` and an existing `model.qpr11`:

```bash
python decode11.py model.qpr11 --write
```

Without --write the decoder computes checksums only. Compile native modules on the target machine using the original scripts. Verify all shards with SHA-256 and cmp against the expected inputs. See [English reproduction instructions](data/README.en.md) · [German original](data/README.md) for all stages.

## Repository map

All historical README guides have English companions named README.en.md. Original raw logs, checksums, filenames, and executable source remain unchanged. See [English documentation index](docs/README.en.md).

- [data/](data/) — reference codec, encoder/decoder, reproduction scripts, original CSVs, logs, checksums and nested baseline source archives.
- [baseline/qpr8/](baseline/qpr8/) — browse the original QPR8 and predecessor sources, including rank coding and baseline experiments.
- [docs/QPR11_EN.pdf](docs/QPR11_EN.pdf) — complete English translation; [LaTeX manuscript](docs/QPR11_EN.tex).
- [docs/QPR11_Volltext.pdf](docs/QPR11_Volltext.pdf) — German research preprint, with equations, examples, results and repository references (no embedded source archive); [LaTeX manuscript](docs/QPR11.tex).
- [beispiele.py](beispiele.py) — runnable educational examples, no model required.
- [pruefung.py](pruefung.py) — model-dependent quick verification.
- [tools/](tools/) — shard preparation and reproducible working-directory wrapper.

This is an experimental, checkpoint-specific archive codec. An unchanged original model is required for comparable benchmarks. Report exact input hash, metadata-inclusive size, count of unique weights, hardware, times, peak memory and verification evidence. No world-record or universal transferability claim is made. Please cite the exact Git commit, using [CITATION.cff](CITATION.cff). The paper is a technical research report, not independently peer-reviewed.

The MIT license covers the project code and documentation. Upstream models and external publications retain their own licenses.

QPR7 is also provided as a negative experiment in [baseline/qpr7/](baseline/qpr7/): automatic reference search from short row prefixes produced a larger archive than QPR6.
