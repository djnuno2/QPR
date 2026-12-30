[Deutsch / Original](README.md)

# Qwen3-0.6B — Row-order experiment
Does changing row order improve lossless prediction after all costs? Each reference points to an already decoded row; original order is restored after each packet, permitting independent decisions per projection matrix or embedding block. 196 matrices and 19 embedding blocks, 596,049,920 unique BF16 values. Both identical lm_head and embed_tokens are written.

## Variants
0. QPR3, existing packet selection from 4, 8 and 16 references.
1. Reverse packet order.
2. Free graph order, up to 64 strongly correlated candidates per row ranked by absolute normalized correlation. Greedy choice of row strongest connected to available rows; in weakly connected regions weighted node degree selects start. Inverse permutation costs 16 bits/index.
3. Four levels by predecessor depth in variant 2, depth >=3 combined. Stable within level, two bits/row.
4. Original-order control with same candidate set and cap as 1–3.

Variants 1–4 use up to 32 available vectors out of 64 candidates, selecting up to 16 references through joint regression. Graph chooses order, regression chooses final references. Heuristic search, not optimization of all permutations or arbitrary packet boundaries.

## Reproduction
Linux x86-64, Python 3.12 / NumPy 2.x, g++ C++20. In fresh directory place three original shards in project_sources per baseline/hashes.txt; lexical order 3, 2, 1. Generate baseline/model.qpr3 following baseline/README.en.md; create baseline/project_sources symlink to ../project_sources. Weights and large archives are excluded.

```bash
set -e
export OPENBLAS_NUM_THREADS=1
mkdir -p cand
bash build.sh
python graph.py > graph.log
python order.py > order.log
python control.py > control.log
python combine.py baseline/model.qpr3 > results.txt
python extra.py baseline/model.qpr3 > extra.txt
python sampling.py > samples.txt
bash check.sh
```

Standalone decoder: decode4.py, codec.so, model.qpc4. check.sh writes three shards in a new directory and compares with cmp. Trusted test archives only. GPU performance and portability untested.

## Measurement files
packet_sizes.tsv records tensor, start row, row count, sizes for modes 0–4 and choice. Local compressed metadata include permutation costs; final metadata are jointly XZ-compressed as in QPR3, so local choice need not be globally optimal. results.txt gives selection statistics, then payload including lengths, XZ size, control bytes including inverse permutation, total bytes and rate. Pure QPR3 omits mode bytes; otherwise selector costs one byte per packet. extra.txt tests additional selection sets and optional compression of indices. Model comparison uses unpacked index lists. Individual variants account for actually encoded packets. Mixed archive fully decoded; individual modes additionally sampled against original reference rows.

## Closer comparison and verification
After check.sh, run `bash best.sh baseline/model.qpr3`. best.sh renames first archive mixed.qpc4 and creates model.qpc4 from modes 1–4, decodes entire model in memory, compares SHA-256 with first run. archive.sha256 refers to initial archive before rename, best.sha256 to second.

| Selection | Total bytes | Difference vs QPR3 |
|---|---:|---:|
| QPR3 | 770,062,108 | 0 |
| Same search, original order (4) | 770,072,375 | +10,267 |
| Always reverse (1) | 770,207,899 | +145,791 |
| Always graph order (2) | 771,146,767 | +1,084,659 |
| Always four levels (3) | 770,225,935 | +163,827 |
| QPR3 or reverse | 770,055,999 | −6,109 |
| Packet choice 0–4 | 770,052,799 | −9,309 |
| Packet choice 1–4 | 770,051,527 | −10,581 |

Final run: 171 original, 39 reverse, 2 graph, 3 four-level packets. Gain vs matching control 4 is 20,848 bytes. Mode 2 vs 4 shrinks framed payload by 110,072 bytes, XZ metadata grows by 20,432, indices add 1,164,032. Even separately XZ-compressed lists (890,520 bytes) would erase gain.
