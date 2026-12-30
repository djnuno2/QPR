[Deutsch / Original](README.md)

# QPR6 — Online learning of reference coefficients
Full Qwen3-0.6B experiment. Original three BF16 shards are hashed in original.sha256. Rebuilt QPR5 archive matches previous SHA-256. Identical embedding/output matrices count once and both are restored; denominator 596,049,920 weights.

| Archive | Bytes | Bits/weight | Gain vs QPR5 |
|---|---:|---:|---:|
| QPR5 | 769,888,989 | 10.333215 | – |
| QPR6 without row-reference coefficients | 769,519,778 | 10.328259 | 369,211 |
| QPR6 with one sign per reference | 769,666,637 | 10.330231 | 222,352 |
| QPR6 with packet selection | 769,449,722 | 10.327319 | 439,267 |

## What the decoder learns
Replace the 1,498,375 stored QPR4 reference coefficients. Positions, order, scales, distribution indices, row permutations and QPR5 factors including their weights remain stored. Reference search and variant selection are performed offline on the original. This is not a metadata-free predictor.

The decoder reads reconstructed reference rows, normalizing with column scales. For every target row, recursive least squares (RLS) starts with at most 16 features. Mode 0 starts at zero weights and diagonal covariances 0.25/0.07 for first/subsequent references. Mode 1 gets signs and uses magnitudes 0.275/0.193 and covariances 0.0225/0.0036. These are fixed experimental parameters.

For each value, decoder predicts from features and weights, accounting for estimation uncertainty in spread; then reconstructs original BF16 with rANS and updates coefficients/covariance only afterward. Encoder calculates identical intervals forward and codes backward. Packet selection uses smaller measured size including signs, counting all 215 selector bytes.

## Packet selection accounting
Shared XZ metadata shrinks by 1,095,752 bytes. rANS grows by 549,480; signs plus padding add 106,789, selectors 215, global mode 1. Net saving 439,267 bytes. 155 packets use signs and 60 zero start. The 10.30-bit target remains 2,035,450 bytes away.

## Reproduction
Linux x86-64, Python 3.12 / NumPy 2.x, g++ C++20, unzip. Fresh directory with at least 12 GB free. Place exactly three shards in project_sources, lexical order 3, 2, 1 using 21-, 22-, 23-. Source includes QPR5; no model weights.

- With QPR5 archive, run `bash reproduce.sh /path/to/sparse.qps5`.
- Without it, `bash reproduce.sh` builds preceding stages using stored QPR4 packet choices. Individual stages were run; combined script was created afterward.
- Independent decoding: decode_all.py, codec.so from build.sh and QPR6 archive. `python decode_all.py mix.qps6 --write` writes shards into empty directory; omit --write to compute checksums in memory.

zero.sha256, sign.sha256, mix.sha256 record reconstructed shard hashes. measures.txt begins with old/new XZ size and uncompressed coefficient count, followed by tensor, start row, row count, reference count, QPR5 packet bytes, zero-start bytes, sign-mode packet bytes and included sign bytes. report.txt separates rANS overhead and signs. mix.txt totals bytes, bitrate, savings and sign packet count.

Trusted archives only. CPU floating-point prototype tested in identical environment; cross-platform decoding unverified. Learning has quadratic cost in reference count and sequential within-row dependency. No GPU measurement or 27B bitrate claim.
