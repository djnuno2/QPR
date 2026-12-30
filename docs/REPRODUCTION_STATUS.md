# Reproduction status — 2026-12-30
- Original Qwen3-0.6B experiments: QPR9, QPR10 and QPR11 have recorded complete cmp and SHA-256 verification; results are in data/verified.txt. The QPR9 control passed SHA-256.
- On 2026-12-30, the educational example tests passed. The new shard preparation utility reconstructed all three historical input files from the original local tensor data with identical SHA-256. It has not been tested with a fresh Hugging Face download.
- The model-dependent quick test reproduced the historical output exactly on the rebuilt shards.
- This is not a new end-to-end compression run. No independent reproduction or multi-platform compatibility claim.
- The full paper PDF is preserved as the original archival report. The README is the updated entry point and discloses the transferability observation made after the report was written.
