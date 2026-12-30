"""Recreate benchmark shard headers/ordering from identical upstream BF16 tensors.
No weight conversion. Abort if any reconstructed shard hash differs.
"""
import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
def header(path):
    with path.open("rb") as f:
        n = int.from_bytes(f.read(8), "little")
        return 8 + n, json.loads(f.read(n))

def entries(h):
    return ((k, v) for k, v in h.items() if k != "__metadata__")

def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()

def run(source, target):
    assert source.resolve() != target.resolve(), "use a separate output directory"
    target.mkdir(parents=True, exist_ok=True)
    expected = dict(line.split() for line in (ROOT / "data/original.sha256").read_text().splitlines())
    tensors = {}
    files = sorted(source.glob("*.safetensors"))
    if not files:
        raise ValueError(f"No safetensors found in {source}")
    for path in files:
        base, h = header(path)
        for k, v in entries(h):
            if k in tensors:
                raise ValueError(f"Duplicate input tensor {k}")
            tensors[k] = (path, base, v)
    for hp in sorted((ROOT / "model").glob("*.header")):
        name = hp.name.removesuffix(".header")
        sha, = (v for k, v in expected.items() if name.endswith(k))
        out = target / name
        if out.exists():
            if digest(out) != sha:
                raise ValueError(f"Existing output mismatch: {out}")
            print(f"{out.name}: OK (existing)")
            continue
        raw = hp.read_bytes()
        base = len(raw)
        h = json.loads(raw[8:])
        tmp = out.with_suffix(".partial")
        if tmp.exists():
            raise ValueError(f"Remove stale temporary file first: {tmp}")
        try:
            with tmp.open("xb") as dst:
                dst.write(raw)
                pos = 0
                for k, v in sorted(entries(h), key=lambda kv: kv[1]["data_offsets"][0]):
                    # Tied output may be omitted by upstream safetensors serialization.
                    key = "model.embed_tokens.weight" if k == "lm_head.weight" and k not in tensors else k
                    p, start, w = tensors[key]
                    if (v["shape"], v["dtype"]) != (w["shape"], w["dtype"]):
                        raise ValueError(f"Shape/dtype mismatch: {k}")
                    a, b = v["data_offsets"]
                    x, y = w["data_offsets"]
                    if a != pos or b - a != y - x:
                        raise ValueError(f"Unexpected offsets: {k}")
                    with p.open("rb") as src:
                        src.seek(start+x)
                        left = y-x
                        while left:
                            buf = src.read(min(left, 8*1024*1024))
                            if not buf:
                                raise EOFError(p)
                            dst.write(buf)
                            left -= len(buf)
                    pos = b
            got = digest(tmp)
            if got != sha:
                raise ValueError(f"{name}: expected {sha}, got {got}. Check exact revision and dtype.")
            tmp.rename(out)
            print(f"{name}: OK {sha}")
        except BaseException:
            tmp.unlink(missing_ok=True)
            raise
if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path)
    p.add_argument("target", type=Path)
    a = p.parse_args()
    run(a.source, a.target)
