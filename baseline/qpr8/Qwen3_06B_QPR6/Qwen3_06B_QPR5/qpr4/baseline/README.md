[English version](README.en.md)

# QPR3 – Verteilungen und Metadaten von Qwen3-0.6B
CPU-Prototyp für die drei Projekt-Shards. Das ZIP enthält Quellcode, Messdaten und Prüfsummen. Es enthält keine Modellgewichte. Als Eingabe dient das geprüfte QPR2-Archiv mit der SHA-256 aus archive2.sha256. Der Unterordner qpr2 enthält die Quellen zur Erzeugung dieses Archivs aus den drei Originalen.

## Reproduktion
Linux x86-64, Python 3.12 mit NumPy 2.x und g++ mit C++20. In einem frischen Verzeichnis die drei Originale entsprechend hashes.txt in project_sources ablegen. Die lexikografische Reihenfolge ist Shard 3, 2, 1. Für Zwischenstände und Ausgaben etwa 10 GB freien Speicher einplanen.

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

Der separate Decoder unpack.py benötigt nur codec.so und das Archiv. Er akzeptiert auch model.qpr3. Ohne --write berechnet er nur die Prüfsummen. Der Code ist für vertrauenswürdige eigene Testarchive bestimmt. Plattformübergreifende Dekodierung und GPU-Leistung wurden nicht geprüft.

## Messaufbau
Alle 596.049.920 Gewichte werden wie bei QPR2 gezählt. Das identische Paar lm_head und embed_tokens zählt einmal und wird beim Entpacken zweimal rekonstruiert. Gleich bleiben Referenzen, Koeffizienten, Zeilen- und Spaltenskalen sowie die rANS-Präzision. Zuerst wird das Raster des vorhergesagten Mittelwerts von 1/8 auf 1/16 der Standardabweichung verfeinert. Bei negativer Vorhersage wird das Vorzeichenbit reversibel gespiegelt, um die gleiche Tabelle zu nutzen. Dieser erste Vergleich enthält beide Änderungen.

Die sieben Verteilungen umfassen eine Normalverteilung und sechs Gaußmischungen mit unterschiedlichen Anteilen großer Abweichungen. Die erste entspricht der QPR2-Mischung. Die Wahl minimiert die Summe der negativen Logarithmen der diskreten Modellwahrscheinlichkeiten. Die tatsächlichen rANS-Paketgrößen wurden für alle Varianten kodiert. Das adaptive Archiv nutzt zwölf Auswahlbytes pro Paket. Die drei Klassen für die Anzahl der Referenzen sind 0, 1–2 und mindestens 3. Die vier Klassen für den Betrag des vorhergesagten Mittelwerts in Rastereinheiten sind 0, 1–5, 6–15 und ab 16. Diese Größen kennt der Decoder vor der Rekonstruktion des aktuellen Wertes.

Für model.qpc bleiben die rANS-Daten unverändert. compact.py trennt die Auswahlbytes, Spaltenskalen, beide Bytes der Zeilenskalen, Anzahlen, beide Bytes der Referenzabstände und Koeffizienten. Alle acht Datenströme werden gemeinsam mit LZMA im XZ-Format komprimiert. Die gemeinsame Dekompression der Metadaten ist für direkten Paket-Zugriff ein Nachteil.

## Auswertung
measurements.txt enthält je Zeile Tensor, Startzeile, Gewichte, QPR2-Bytes, Bytes für feineres Raster mit Spiegelung, Bytes für eine Verteilung pro Paket einschließlich eines Auswahlbytes, Bytes für zwölf Klassen einschließlich zwölf Auswahlbytes, gewählte Paketverteilung und die zwölf Indizes in Hex. extra enthält Header und Normtensoren. summary3.txt summiert die Werte. compact.txt zeigt Rohgröße der gruppierten Nebeninformationen, XZ-Größe und die beiden vollständigen Archivgrößen. Für die Zwischenvarianten werden Paketgrößen bilanziert. Die beiden endgültigen Archive wurden separat dekodiert. Prüfsummen stehen in decoded3.txt und decodedcompact.txt.
