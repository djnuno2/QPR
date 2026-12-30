[English version](README.en.md)

# QPR11 · Quellen zum Forschungsbericht 3.0
Nuno Rumor, 30. Dezember 2026. DOI: [10.5281/zenodo.25776063](https://doi.org/10.5281/zenodo.25776063). Die PDF enthält keine eingebetteten Quelldateien. Zweisprachige Ausgabe 3.1: [10.5281/zenodo.25776453](https://doi.org/10.5281/zenodo.25776453). [Englische PDF](QPR11_EN.pdf).

Das editierbare Manuskript QPR11.tex enthält alle Formeln, Tabellen, Abbildungen und Listings. Für den Satz mit einer vollständigen TeX-Live-Installation im entpackten Ordner zweimal folgenden Befehl ausführen.

    pdflatex -jobname=QPR11_Paper QPR11.tex

## Kleine Beispiele
python beispiele.py
Keine Drittanbieterpakete nötig. Die vier Listings und die zusätzlichen Tests laufen ohne Modell. Python ohne -O verwenden.
## Nachprüfung
python pruefung.py /pfad/zum/ordner/mit/den/drei/shards
Ab Python 3.11 mit NumPy. Die Ausgabe des Berichtslaufs steht in kontrolle.txt. Alle Prüfungen benötigen exakt die in data/original.sha256 verzeichneten Dateien. Namenspräfixe sind beim Schnelltest erlaubt. Das Skript prüft den Vorlagenpfad und die Bilanz, keine vollständige Neuencodierung.
## Vollständiger Versuch
data/ enthält das entpackte Projektarchiv Qwen3_06B_QPR9_bis_QPR11.zip mit allen Vorstufen, Quellcode, Protokollen und der damaligen Anleitung. Zum Reproduzieren eine Arbeitskopie von data/ anlegen. Im Arbeitsordner der Anleitung in README.md folgen. Die Originaldaten gehören in den Unterordner project_sources, die Reihenfolge der Dateinamen ist dort relevant. Die Shellskripte erzeugen lokale Zwischenstände und überschreiben Messprotokolle der Arbeitskopie. Nur vertrauenswürdige Archive verwenden. Die Modellgewichte sind nicht enthalten.
