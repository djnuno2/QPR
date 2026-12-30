[Deutsch / Original](README.md)

# QPR3 — Distributions and metadata of Qwen3-0.6B
CPU prototype for the three project shards. Sources, measurements and checksums included; no weights. Input verified QPR2 archive matching archive2.sha256. qpr2 contains source to rebuild it.

## Reproduction
Linux x86-64, Python 3.12 / NumPy 2.x, g++ C++20. Fresh directory: originals in project_sources according to hashes.txt, lexical order 3, 2, 1. Allow about 10 GB for intermediate files and output.

```bash
set -e
export OPENBLAS_NUM_THREADS=1
(cd qpr2 && ln -s ../project_sources . && bash build.sh && python fit.py > search.log && python pack.py > sizes.txt)
bash build.sh
python experiment.py qpr2/packets/model.qpr > measurements.txt
python report.py > summary3.txt
python compact.py > compact.txt
mkdir verify
cp codec.so unpack.py model.qpc verify/
(cd verify && python unpack.py model.qpc --write)
for p in project_sources/*safetensors; do cmp "$p" "verify/model-${p##*model-}"; done
```

Standalone unpack.py needs codec.so and archive, also accepts model.qpr3. Without --write computes checksums only. Trusted archives only. Cross-platform decoding and GPU performance untested.

## Experimental setup
All 596,049,920 weights counted as in QPR2, identical lm_head and embed_tokens counted once and reconstructed twice. References, coefficients, row/column scales and rANS precision unchanged. First refine predicted mean grid from 1/8 to 1/16 standard deviation and reversibly flip sign for negative predictions to reuse same table; first comparison includes both changes.

Seven distributions: one Gaussian and six mixtures with different tail weights. First corresponds to QPR2 mixture. Choice minimizes sum of negative logarithms of discrete probabilities. Actual rANS packet sizes encoded for all variants. Adaptive archive uses twelve selector bytes per packet. Classes for reference counts: 0, 1–2, >=3; for absolute predicted mean in grid units: 0, 1–5, 6–15, >=16. Decoder knows these values before reconstructing current weight.

For model.qpc rANS payload unchanged. compact.py separates selector bytes, column scales, both row-scale bytes, counts, both reference-distance bytes and coefficients. Eight streams jointly LZMA-compressed in XZ format. Joint metadata decompression disadvantages direct packet access.

## Analysis
measurements.txt: tensor, start row, weights, QPR2 bytes, refined grid/sign flip bytes, one distribution per packet including selector, twelve classes including twelve selectors, selected packet distribution, twelve indices in hex. extra includes headers and norm tensors. summary3.txt aggregates. compact.txt records raw grouped metadata, XZ size and complete archive sizes. Intermediate variants account for packets; two final archives separately decoded. Checksum logs decoded3.txt and decodedcompact.txt.
