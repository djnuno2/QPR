[Deutsch / Original](README.md)

# QPR11 · Research report — bilingual edition 3.1
Nuno Rumor, December 30, 2026. Original German publication DOI: [10.5281/zenodo.25776063](https://doi.org/10.5281/zenodo.25776063). Bilingual edition: [10.5281/zenodo.25776453](https://doi.org/10.5281/zenodo.25776453). Both PDFs contain no embedded source archives.

- [English paper (PDF)](QPR11_EN.pdf) · [LaTeX source](QPR11_EN.tex)
- [German paper (PDF)](QPR11_Volltext.pdf) · [LaTeX source](QPR11.tex)

The editable manuscript contains equations, tables, figures, and listings. With a full TeX Live installation, compile twice from this directory:

    pdflatex QPR11_EN.tex

## Small examples
From the repository root, run `python beispiele.py`. No third-party packages are needed for the four listings and additional tests. Do not use Python -O.

## Verification
From the root, run `python pruefung.py /path/to/three/shards`. Requires Python 3.11+ and NumPy. The report's check output is in kontrolle.txt. Checks need the exact files listed in data/original.sha256; filename prefixes are allowed for the quick check. It tests the template path and byte accounting, not an entire re-encode.

## Full experiment
The data/ directory contains the unpacked historical research package, including preceding stages, source, logs and original instructions. Use a working copy and follow [the English reproduction instructions](../data/README.en.md). The three original model files belong in project_sources; filename order matters. Scripts create intermediate files and overwrite working-copy logs. Use trusted archives only. Model weights are not included.
