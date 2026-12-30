[English version](README.en.md)

# Qwen3-0.6B – Versuch zur Zeilenreihenfolge

Die Frage ist, ob sich eine geänderte Reihenfolge bei der verlustfreien Vorhersage nach allen Kosten auszahlt. Jede Referenz verweist auf eine bereits dekodierte Zeile. Nach jedem Paket wird die ursprüngliche Reihenfolge wiederhergestellt. Das erlaubt eine unabhängige Wahl pro Projektionsmatrix oder Embedding-Block. Es werden 196 Matrizen und 19 Embedding-Blöcke verarbeitet. Das Modell hat 596.049.920 einmal gezählte BF16-Werte. Die identischen Tensoren lm_head und embed_tokens werden beim Entpacken beide geschrieben.

## Varianten
0. QPR3 mit der bisherigen Paketauswahl aus 4, 8 und 16 Referenzen.
1. Umgekehrte Reihenfolge innerhalb des Pakets.
2. Freie Reihenfolge auf Grundlage eines Graphen. Bis zu 64 stark korrelierte Kandidaten je Zeile, bewertet nach dem Betrag der normierten Korrelation. Ein Greedy-Verfahren wählt die Zeile mit der stärksten Verbindung zum bereits verfügbaren Bestand. In schwach verbundenen Bereichen dient die gewichtete Knotengrad-Summe zur Wahl des Startpunkts. Rücksortierung über 16 Bit je Index.
3. Vier Ebenen nach Tiefe der Vorgängerbeziehung in Variante 2, ab Tiefe 3 zusammengefasst. Innerhalb einer Ebene bleibt die Reihenfolge stabil. Zwei Bit je Zeile.
4. Kontrollversuch in Originalreihenfolge mit der gleichen Kandidatenmenge und derselben Obergrenze wie 1 bis 3.

Varianten 1 bis 4 verwenden aus den 64 Kandidaten bis zu 32 bereits verfügbare Vektoren und bis zu 16 Referenzen mit gemeinsamer Regression. Der Graph legt die Reihenfolge fest. Die endgültige Referenzauswahl trifft die Regression. Die Suche ist heuristisch. Sie optimiert weder alle Permutationen noch Abhängigkeiten über frei wählbare Paketgrenzen.

## Reproduktion
Linux x86-64, Python 3.12 mit NumPy 2.x und g++ mit C++20. In einem frischen Verzeichnis die drei Projekt-Shards gemäß baseline/hashes.txt unter project_sources bereitstellen. Die lexikografische Reihenfolge ist Shard 3, 2, 1. Das Eingabearchiv baseline/model.qpr3 wie in baseline/README.md erzeugen. Dazu im Verzeichnis baseline einen Link project_sources auf ../project_sources anlegen. Die ursprünglichen Modellgewichte und die großen Archive sind im Paket nicht enthalten.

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

Der separate Decoder benötigt nur decode4.py, codec.so und model.qpc4. check.sh verwendet ein neues Verzeichnis, schreibt die drei Shards und vergleicht jeden mit cmp. Der Decoder ist für vertrauenswürdige eigene Testarchive bestimmt. GPU-Leistung und Portabilität wurden nicht geprüft.

## Messdateien
packet_sizes.tsv enthält Tensor, Startzeile, Zeilenzahl, Paketgrößen 0 bis 4 und gewählte Variante. Die Entscheidung erfolgt auf Basis lokal komprimierter Metadaten einschließlich Permutationskosten. Im fertigen Archiv werden die Metadaten wie bei QPR3 gemeinsam mit XZ komprimiert. Die Auswahl ist daher keine Garantie für das globale Optimum. results.txt enthält nach der Auswahlstatistik je Variante die Nutzdaten inklusive Längen, XZ-Größe, Steuerbytes einschließlich Rücksortierung, Gesamtbytes und Bit pro Gewicht. Für die reine QPR3-Basis entfallen die Modusbytes, sonst kostet die Auswahl ein Byte je Paket. extra.txt testet zusätzliche Auswahlmengen und die optionale Kompression der Indexlisten. Der Vergleich der Modellgrößen nutzt die unverpackten Indexlisten. Die einzelnen Varianten sind Größenbilanzen tatsächlich kodierter Pakete. Das gemischte Archiv wird vollständig dekodiert, die Einzelvarianten zusätzlich stichprobenartig anhand der originalen Referenzzeilen geprüft.

## Engerer Vergleich und Verifikation
Die Auswahl nach lokaler Paketgröße ist bei gemeinsamer XZ-Kompression nicht zwingend optimal. Daher wurde zusätzlich das kleinste der in extra.txt untersuchten Gesamtarchive gebaut. Dazu nach check.sh den Befehl `bash best.sh baseline/model.qpr3` ausführen. best.sh benennt das erste Archiv in mixed.qpc4 um, erzeugt model.qpc4 aus den Varianten 1 bis 4, dekodiert das vollständige Modell im Speicher und vergleicht die SHA-256-Werte mit denen des ersten Laufs. archive.sha256 bezieht sich auf das erste Archiv vor der Umbenennung. best.sha256 bezieht sich auf das zweite Archiv.

| Auswahl | Bytes gesamt | Differenz zu QPR3 |
|---|---:|---:|
| QPR3 | 770.062.108 | 0 |
| Gleiche Suche, nur Originalreihenfolge (4) | 770.072.375 | +10.267 |
| Immer rückwärts (1) | 770.207.899 | +145.791 |
| Immer freie Sortierung (2) | 771.146.767 | +1.084.659 |
| Immer vier Ebenen (3) | 770.225.935 | +163.827 |
| QPR3 oder rückwärts | 770.055.999 | −6.109 |
| Paketwahl aus 0 bis 4 | 770.052.799 | −9.309 |
| Paketwahl aus 1 bis 4 | 770.051.527 | −10.581 |

Im letzten Lauf blieben 171 Pakete in Originalreihenfolge. 39 wurden umgekehrt, 2 frei sortiert und 3 in vier Ebenen aufgeteilt. Die Differenz zur passenden Kontrolle 4 beträgt 20.848 Bytes. Im direkten Vergleich 2 gegen 4 schrumpfen die gerahmten Nutzdaten um 110.072 Bytes. Die XZ-Metadaten wachsen um 20.432 Bytes und die Indexlisten kosten zusätzlich 1.164.032 Bytes. Selbst die separat XZ-komprimierten Listen mit 890.520 Bytes würden den Gewinn aufzehren.
