[Deutsch / Original](README.md)

# QPR5 — Low-rank prediction of QPR4 residuals
Full Qwen3-0.6B experiment: 596,049,920 unique BF16 weights. Three inputs are from verified QPR4 reconstruction, SHA-256 in bestdecoded.txt. Identical lm_head and embed_tokens counted once, both reconstructed.

| Variant | Archive bytes | Bits/weight | Gain vs QPR4 |
|---|---:|---:|---:|
| QPR4 | 770,051,527 | 10.335396 | 0 |
| Binary factors or no correction | 769,978,514 | 10.334416 | 73,013 |
| Selection with ternary factors | 769,888,989 | 10.333215 | 162,538 |

Final variant saves 663,784 rANS bytes gross; factors, masks and lengths cost 501,246. Of 215 packets, 154 use ternary factors, one binary, 60 no correction. Gain is around 0.0211% of QPR4. File sizes omit search, reconstruction and GPU access costs. No 27B result.

## Method
QPR4 order, references, scales and probability tables stay fixed. Encoder computes standardized residual per packet. Randomized SVD with four iterations and 40 search directions initializes up to 32 rank-one terms. Alternating projections optimize both vectors per term. Subtract each fitted contribution before the next. Store a Float32 weight per term. Only prediction is quantized; rANS still codes original BF16 words.

First experiment uses entries −1/+1; second also permits zero. Threshold comparison in magnitude order accounts for estimated mask entropy and needed signs. Masks and active signs are packed and compressed together with zlib. Rank preselection is heuristic. Binary tests actually pack rank 1, 32, and best estimated net gain. Ternary preselects one rank from 1, 2, 4, 8, 12, 16, 24, 32 using estimated error reduction and measured factor cost. Per packet, smaller actual stream wins; no global-optimality guarantee.

## Reproduction
Linux x86-64, Python 3.12 / NumPy 2.x, g++ C++20. Weights and large archives excluded. qpr4 contains predecessor source; follow its guide including best.sh to reproduce from originals. Input is smaller model.qpc4 matching best.sha256. project_sources must sort 3, 2, 1 (21-, 22-, 23- prefixes).

```bash
bash check.sh qpr4/model.qpc4
```

Alternatively reconstruct the three shards from existing QPR4 in a separate directory with QPR4 codec.so; QPR5 has a new C++ interface. Standalone best-variant decoding: decode_sparse.py, QPR5 codec.so from build.sh, sparse.qps5. `python decode_sparse.py sparse.qps5 --write` writes shards into empty target; omit --write for SHA-256 in memory. Trusted archives only. No cross-platform or GPU verification.

## Measurement files
results.txt: tensor, start, row count, QPR4 bytes, binary packet bytes, rank, leading approximate singular value, estimated gain and measured rank differences vs QPR4. sparse.txt: name, start, rows, QPR4 bytes, final packet bytes, flag, binary bytes, ternary bytes excluding additional length, chosen factor bytes excluding four-byte length and preselected ternary rank. For flag >=128, rank = flag −128. Sizes refer to packets. Full archives including shared metadata in report.txt lines 3, 4, 6; line 7 forces ternary. archives.sha256 records archive hashes.
