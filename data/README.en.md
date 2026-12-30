[Deutsch / Original](README.md)

# Qwen3-0.6B · Lossless BF16 compression on CPU

## Reproduction on Linux x86-64
The package contains source code, the earlier QPR8 stages, and measurement logs. Weights and finished archives are excluded. Unpack into a new directory. Requirements: Python 3.12 with NumPy, g++ with C++20, Bash, unzip, sha256sum and cmp. Allow approximately 20 GB of free disk space. Scripts create local intermediate files; run only on your own trusted input.

Place the three original shards in project_sources. In alphabetical order, their names must end with model-00003-of-00003.safetensors, model-00002-of-00003.safetensors and model-00001-of-00003.safetensors. Use the original prefixes 21-, 22-, and 23-. The startup script verifies hashes. Do not run Python with -O.

```bash
bash reproduce.sh
```

With a hash-identical QPR8 archive, use `bash reproduce.sh /path/to/model.qpr8`. Originals are necessary for encoding and comparison. Floating-point calculations in earlier stages may differ on other hardware. In the original run, decoders ran concurrently in separate directories. Initial QPR9 and QPR11 verification runs were stopped due to memory pressure; the second run kept only required matrix data. Full QPR10 and control comparisons used the original memory management. The startup script checks variants sequentially and its entire combined workflow was not separately rerun.

## Experimental setup
596,049,920 BF16 weights including 65,536 normalization values. lm_head and embed_tokens are byte-identical and counted once. All three complete Safetensors files are reconstructed including headers and both copies. Measured archive sizes include all extra data stored for this model; software itself is excluded as in QPR8.

- QPR9 adjusts only the conditional frequencies of the seven mantissa bits within the same sign/exponent range. Tables consider matrix role, absolute and relative exponent classes, prior mantissa bits, and the corresponding bit to the left, above, and in the previous layer. Missing neighbors yield zero. The without.qpr9 control zeroes only the extra neighbor coefficients. QPR8 references remain active.
- Every fourth row in coding order is a control for the new tables. The QPR8 base uses the whole model. gain_bits.csv and without.csv show log-probability gains in bits per bit position, low to high. Row one contains fitting data, row two control data. Actual archive sizes also include tables and rounding to whole rANS words.
- QPR10 copies bit-identical embedding rows from previously reconstructed rows. Index pairs are compressed. Direct comparison confirms each hash match.
- QPR11 is a separate alternative based on QPR9. Two examples selected after inspecting data (zero-based rows 138380 and 151680) serve as templates. At least 512 of 1,024 words must match. Archives include templates, target positions, template selections and complete signed differences of BF16 bit patterns modulo 65536. ZigZag and LZMA compress differences. Four layouts were measured; the smallest and its mode were stored. These rows are omitted from rANS and are available before subsequent prediction. No external dictionary.
- Templates are model-specific. Archive size is measured, not inference speed or GPU decoding. Transferability is open.

## Verification and data
results.csv contains overall sizes. contexts.csv isolates the effect of added neighbor bits before table costs. pairs.csv counts differing bits before reordering; detail.csv compares adjacent and randomly paired rows within embedding blocks. Excluding similar pairs is a post hoc diagnosis, not an independent test. duplicates.csv contains directly checked repetitions. copy.log and near.log record the row methods, block start, replacements and payload bytes saved before the shared extra header.

For standalone QPR11 decoding after a build, place decode11.py, unpack.py, near.so, rank.so, read.py, indices.py, and model.qpr11 in an empty output folder. Run `python decode11.py model.qpr11 --write`; without --write only checksums are calculated. Build binary modules on the target system.

## Measured sizes

| Variant | Archive bytes | Bits per weight | Bytes saved vs QPR8 |
|---|---:|---:|---:|
| QPR8 | 769,332,832 | 10.325750 | 0 |
| QPR9 without additional neighbor bits | 769,321,990 | 10.325605 | 10,842 |
| QPR9 | 769,319,835 | 10.325576 | 12,997 |
| QPR10 | 768,844,360 | 10.319194 | 488,472 |
| QPR11 | 767,325,395 | 10.298807 | 2,007,437 |

Added neighboring bits save 2,155 bytes net. Before table costs, 196 projection matrices together save 8 bytes, the first 15 embedding blocks lose 1,716 bytes, and the last four gain 3,980 bytes. QPR11 gains more through shared templates for 2,202 rows. The stream shrinks by 2,368,240 bytes; the new extra block costs 373,800 bytes, yielding a net 1,994,440-byte saving over QPR9. The functional role of these rows and how they arise during training are unknown.

The control without neighbor bits was verified by SHA-256; QPR9, QPR10 and QPR11 by SHA-256 and cmp. Direct comparisons are recorded in verified.txt.
