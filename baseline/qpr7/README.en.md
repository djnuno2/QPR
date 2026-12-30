[Deutsch / Original](README.md)

# QPR7 — Reference search from row prefixes

CPU experiment on Qwen3-0.6B seeking lossless reconstruction without explicit QPR6 reference lists, counts and signs. Weights and large archives are excluded. The denominator is 596,049,920 BF16 weights, counting identical lm_head and embed_tokens once and restoring both.

## Method
For all 215 packets, retain QPR6 row order, scales, distribution indices and low-rank corrections from offline full-model analysis. Thus stored auxiliary data are still needed. The two new archives omit reference lists, signs and counts.

First encode the first 64 or 128 BF16 values of every row in a separate rANS stream per packet, without row references. After decoding prefixes, search only these columns. Eligible candidates are prior packet rows and already available predecessors from the QPR6 window. Scale columns, normalize vectors, multiply by 512, round and clip to ±255. Select at most one previous row by largest absolute dot product; threshold divided by 512² is 0.47 for 64 and 0.35 for 128 values. Thresholds are heuristic. The decoder learns the reference coefficient using QPR6 recursive least squares, including the already decoded prefix. Remaining values come from a second rANS stream.

## Reproduction
Linux x86-64, Python 3.12 with NumPy 2.x, g++ C++20. Put original shards in project_sources in lexical order 3, 2, 1 (prefixes 21-, 22-, 23-). Baseline mix.qps6 must match reference.sha256; rebuild from the QPR6 source in a separate directory if needed.

Run `bash reproduce.sh /path/to/mix.qps6` in a fresh directory. Standalone decoder requires decode.py, codec.so from build.sh, and the archive. Example with empty output directory and one BLAS thread per process: `OPENBLAS_NUM_THREADS=1 python decode.py p128.qpr7 --write`. Trusted archives only. CPU test in identical environment; portability and GPU performance not tested.

## Files
measurements.txt first records XZ metadata sizes of QPR6 and QPR7, then tensor, row start/count, QPR6 references, payload and sign bytes for each packet. Each prefix length has four fields: prefix bytes, remainder bytes, automatically selected reference count, and matches in the QPR6 list for that row. Matches are diagnostic; alternative selections can also help. summary.txt reports actual archive sizes and components.

control.txt and comparison.txt analyze measured rANS sizes using the first stored QPR6 reference with and without separate 128-value prefix. These diagnostic controls were not verified as complete archives. First control removes extra references and sign initialization, next changes prediction start, last replaces the known reference with automatic search and threshold.

## Results
| Variant | Archive bytes | Bits/weight | Extra bytes vs QPR6 |
|---|---:|---:|---:|
| QPR6 | 769,449,722 | 10.327319 | 0 |
| QPR7 with 64 values | 780,617,222 | 10.477206 | 11,167,500 |
| QPR7 with 128 values | 778,858,742 | 10.453604 | 9,409,020 |

Both archives passed SHA-256 and cmp for all three shards. At 128 values, rANS payload grows by 12,032,120 bytes: 5,930,228 from limiting to the first reference and removing sign initialization; 2,600,936 from separate prefix; 3,500,956 from automatic selection, in tested order. Other data shrink by net 2,623,100 bytes. QPR6 remains baseline. This tests single-reference search and does not exclude better multistage schemes.
