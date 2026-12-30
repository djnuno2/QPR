[Deutsch / Original](README.md)

# QPR2 for Qwen3-0.6B
CPU research prototype with full BF16 reconstruction. Sources, measurements and checksums included; weights and archive excluded.

## Reproduction on Linux x86-64
Python 3.12 / NumPy 2.x, g++ C++20. Put three original shards in project_sources per hashes.txt; lexical order shard 3, 2, 1 using 21-, 22-, 23- as in test. Use fresh directory.

```bash
export OPENBLAS_NUM_THREADS=1
bash build.sh
python fit.py > search.log
python pack.py > sizes.txt
bash check.sh
```

Standalone decoder: decode.py, codec.so, packets/model.qpr. `python decode.py packets/model.qpr --write` restores shards in current folder. check.sh additionally uses cmp on each original. Trusted archives only. Tables computed with floating-point functions; portability unverified.

## Method
Up to 32 candidates per row by absolute normalized correlation. Sources: prior rows, previously processed matrices of same group and corresponding prior-layer group. Embedding window starts 16,384 rows before current 8,192-row block or at matrix start. Groups up/down/gate, k/q, v/o; down and o transposed.

omp.cpp selects incrementally by residual explanatory contribution. pack.py solves joint regularized least squares for each cap, logarithmically quantizes coefficients, reestimates scales from residuals. rANS codes unchanged BF16 patterns using shifted fixed Gaussian mixture. Predicted mean range extended to ±8 standard deviations. Changes vs QPR1 tested together; direct comparison varies only caps.

## Measurement files
sizes.txt per row: tensor, start, weights, packet sizes for caps 4, 8, 16, smallest size, selected cap, metadata including framing, used references and prior-layer references. extra includes header and one-dimensional tensors. No extra selector because row reference count is stored. Only smallest packet enters verified archive. full.txt records QPR1 reference; totals2.txt aggregates using stats.py. lm_head and embed_tokens counted once, reconstructed twice.

## Verified run
771,009,748 bytes for 596,049,920 weights = 10.34825738 bits/weight; 4,805,248 bytes metadata, framing and extra. check.sh completed successfully; all three shards matched byte-for-byte. hashes.txt contains original checksums; decoded.txt reconstructed SHA-256. Empty candidates excluded; encoder/decoder check positive backward distances.
