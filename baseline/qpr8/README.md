[English version](README.en.md)

# QPR8 – Rangcodierung der Referenzindizes

CPU-Test auf dem vollständigen Qwen3-0.6B. QPR6 und QPR8 verwenden dieselben 596.049.920 einmal gezählten BF16-Gewichte, Referenzen, Skalen und Vorhersagen. lm_head und embed_tokens sind bytegleich und werden beide wiederhergestellt. Das neue Format ändert ausschließlich die Verpackung der Metadaten. Es benötigt keine separat kodierten Anfangswerte wie QPR7.

## Ergebnis

| Variante | Archivbytes | Bit/Gewicht | Gewinn zu QPR6 |
|---|---:|---:|---:|
| QPR6 | 769.449.722 | 10,327319 | 0 |
| Direkte Abstände mit adaptiver arithmetischer Codierung (0) | 769.406.097 | 10,326734 | 43.625 |
| Letzte acht Zeilen (1) | 769.433.037 | 10,327095 | 16.685 |
| Kombination aller drei Kandidatenquellen (7) | 769.387.548 | 10,326485 | 62.174 |
| Referenzgraph mit 64 Einträgen je Ausgangspunkt (22) | 769.332.832 | 10,325750 | 116.890 |

Die zusammen mit XZ komprimierten Metadaten schrumpfen von 2.898.632 auf 579.328 Bytes, wenn die beiden Index-Teilströme entfernt werden. Der neue Indexstrom benötigt 2.202.409 Bytes zuzüglich fünf Bytes für Modus und Länge. Die Differenz von 73.265 Bytes gegenüber der arithmetischen Kontrolle ohne Liste ist der zusätzliche Effekt der Rangcodierung. Die Einsparung gegenüber dem gesamten QPR6-Archiv beträgt rund 0,0152 Prozent.

## Wie die Liste entsteht

Die Referenzanzahlen jeder Zeile bleiben gespeichert. Beim Lesen eines Pakets erzeugt der Decoder schrittweise einen Graphen aus den bereits dekodierten Indizes. Eine Zeile wird mit ihren Referenzen verbunden. Auch die in derselben Zeile gemeinsam benutzten Referenzen werden paarweise verbunden. Der Graph wird für jedes Paket zurückgesetzt.

In Modus 22 ist die erste Referenz einer Zeile immer ein direkt codierter Abstand. Für jede weitere Referenz werden von jeder bereits gelesenen Referenz der aktuellen Zeile aus bis zu 64 zuletzt eingetragene Nachbarn in umgekehrter Eintragsreihenfolge betrachtet. Ungültige und doppelte Kandidaten entfallen. Maximal 255 verschiedene Kandidaten bleiben. Rang 1 ist der erste Kandidat. Rang 0 bedeutet, dass der tatsächliche Abstand folgt. Bei leerer Liste entfällt das Rangsymbol. Rang und Abstand werden bitweise mit einem adaptiven arithmetischen Codierer verarbeitet. Er berücksichtigt die Matrixart, die Position innerhalb der Referenzliste und den Zeilenbereich. Die Rangliste spart nur dann Platz, wenn die Kosten für Ränge und Fehlversuche zusammen kleiner sind als die Kosten direkter Abstände.

Der beste Modus erzielt 163.368 Treffer bei insgesamt 1.498.375 Verweisen. Diese 10,90 Prozent beziehen sich auch auf Verweise ohne verfügbare Liste. Der Trefferanteil ist keine Modellqualitätsmetrik. Die ursprünglichen Indizes werden immer exakt rekonstruiert.

## Reproduktion

Linux x86-64, Python 3.12 mit NumPy 2.x und g++ mit C++20. Als Eingang dient mix.qps6 mit dem Hash aus baseline.sha256. Das beiliegende QPR6-ZIP enthält die vorherigen Quellen und die Anleitung, um dieses Archiv aus den Original-Shards zu erzeugen. Das Forschungspaket enthält weder Modellgewichte noch große Archive.

Im frischen Verzeichnis `bash reproduce.sh /pfad/zu/mix.qps6` starten. Das Skript fasst die getesteten Einzelschritte der beiden Suchläufe zusammen. Für den separaten Decoder genügen decode.py, read.py, indices.py, codec.so, rank.so und model.qpr8. `python decode.py model.qpr8 --write` rekonstruiert drei Shards im leeren Zielordner. Ohne --write berechnet er die SHA-256-Werte im Speicher. Nur eigene vertrauenswürdige Archive verwenden. Die Implementierung ist auf die Qwen3-0.6B-Paketstruktur zugeschnitten. Keine Leistungs- oder Portabilitätsmessung auf anderen Systemen.

## Messdaten

results.txt enthält je Modus die Indexbytes, Gesamtbytes, Bit pro Gewicht, Einsparung zu QPR6 und Trefferzahlen auf Rang 1, auf Rang 1 bis 16 sowie auf allen Rängen. Jede Indexvariante wurde zurückdekodiert und mit den QPR6-Indizes verglichen. Die Gesamtgröße der Zwischenvarianten ergibt sich aus den kodierten Indexbytes und den übrigen unveränderten Daten. Für den Sieger wurde das Archiv geschrieben und unabhängig überprüft. verify.py prüft die sieben rekonstruierten Metadatenströme und alle folgenden Archivbytes gegen QPR6. decoded.txt und original.sha256 enthalten die Prüfsummen der Shards.

Die Modi 0 bis 7 kombinieren die Quellen über drei Schalter. 1 nutzt die letzten acht Zeilen, 2 feste Abstände und 4 den Graphen samt lokalen Offsets. Die Modi 8 bis 15 variieren die Nachbarschaft mit zusätzlichen Offsets, 16 bis 23 ohne diese. Das jeweilige Limit ist 2 hoch (Modus modulo 8). Die getestete Auswahl steht in experiment.py. Die Zeilen der Dateien ranks*.csv entsprechen up, down, gate, k, q, v, o und Embeddings. Spalte 0 zählt direkt codierte Verweise einschließlich leerer Listen. Die übrigen Spalten zählen Treffer je Rang.
