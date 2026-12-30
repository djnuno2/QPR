[Deutsch / Original](README.md)

# QPR8 — Rank coding of reference indices
CPU test on full Qwen3-0.6B. QPR6 and QPR8 use the same 596,049,920 unique BF16 weights, references, scales, and predictions. lm_head and embed_tokens are byte-identical and both restored. The new format changes only metadata packing; unlike QPR7, it needs no separately coded initial values.

## Results
| Variant | Archive bytes | Bits/weight | Gain vs QPR6 |
|---|---:|---:|---:|
| QPR6 | 769,449,722 | 10.327319 | 0 |
| Direct distances, adaptive arithmetic coding (0) | 769,406,097 | 10.326734 | 43,625 |
| Last eight rows (1) | 769,433,037 | 10.327095 | 16,685 |
| All three candidate sources (7) | 769,387,548 | 10.326485 | 62,174 |
| Reference graph, 64 entries per starting node (22) | 769,332,832 | 10.325750 | 116,890 |

Combined XZ metadata shrinks from 2,898,632 to 579,328 bytes when both index streams are removed. New index stream costs 2,202,409 bytes plus five bytes for mode and length. The 73,265-byte difference from arithmetic control without a list is the additional rank-coding effect. Savings versus full QPR6: around 0.0152%.

## Candidate construction
Reference counts remain stored. During packet reading, the decoder incrementally builds a graph from decoded indices. A row is linked to its references, and references used together in a row are connected pairwise. The graph resets per packet.

In mode 22 the first reference is always a directly coded distance. For each additional reference, consider up to 64 most recently inserted neighbors of each already read reference, in reverse insertion order. Discard invalid/duplicate candidates and cap the distinct list at 255. Rank 1 means the first candidate; rank 0 means the actual distance follows. Omit the rank symbol when the list is empty. Ranks and distances are coded bitwise with an adaptive arithmetic coder using matrix type, reference-list position, and row region. Rank coding saves space only when ranks and misses jointly cost less than direct distances.

Best mode obtains 163,368 hits out of 1,498,375 references (10.90%, including cases with no candidate list). Hit rate is not a model-quality metric. Original indices are always reconstructed exactly.

## Reproduction
Linux x86-64, Python 3.12 with NumPy 2.x and g++ C++20. Input is mix.qps6 matching baseline.sha256. The included QPR6 sources and guide explain how to generate it from original shards. Model weights and large archives are not included.

In a fresh directory run `bash reproduce.sh /path/to/mix.qps6`. The script combines tested steps of both searches. Standalone decoder needs decode.py, read.py, indices.py, codec.so, rank.so and model.qpr8. Run `python decode.py model.qpr8 --write` in an empty target directory to reconstruct all three shards; omit --write to compute SHA-256 in memory. Use trusted archives only. Tailored to Qwen3-0.6B packets. No portability/performance measurement on other systems.

## Measurement files
results.txt contains index bytes, total bytes, bits per weight, savings relative to QPR6, and hit counts at rank 1, ranks 1–16 and all ranks. Every index variant was decoded and compared to QPR6 indices. Intermediate total sizes combine measured index data with unchanged data. The winner was written and independently checked. verify.py compares the seven reconstructed metadata streams and all subsequent archive bytes against QPR6. decoded.txt and original.sha256 contain shard checksums.

Modes 0–7 combine candidate sources with three flags: 1 = last eight rows, 2 = fixed distances, 4 = graph with local offsets. Modes 8–15 vary the neighborhood with offsets; 16–23 without them. Limit is 2 raised to (mode modulo 8). Tested selection is in experiment.py. Rows in ranks*.csv correspond to up, down, gate, k, q, v, o, and embeddings; column 0 counts directly coded references including empty lists; other columns count hits by rank.
