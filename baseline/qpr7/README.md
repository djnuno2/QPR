[English version](README.en.md)

# QPR7 – Referenzsuche anhand des Zeilenanfangs

CPU-Experiment mit Qwen3-0.6B. Ziel ist eine verlustfreie Rekonstruktion ohne die expliziten Referenzlisten, Referenzanzahlen und Vorzeichen aus QPR6. Die Modellgewichte und die großen Archive sind nicht im ZIP enthalten. Der Nenner umfasst 596.049.920 BF16-Gewichte wie bei QPR6. Die identischen Tensoren lm_head und embed_tokens werden einmal gezählt und beide wiederhergestellt.

## Verfahren
Für alle 215 Pakete bleiben die Zeilenreihenfolge, Skalen, Verteilungsindizes und niedrig-rangigen Korrekturen von QPR6 erhalten. Diese Informationen stammen aus der Offline-Analyse des vollständigen Modells. Daher ist das Format weiterhin auf gespeicherte Zusatzdaten angewiesen. Die beiden neuen Archive enthalten weder Listen der Referenzzeilen noch deren Vorzeichen oder Anzahlen.

Zunächst werden die ersten 64 bzw. 128 BF16-Werte jeder Zeile in einem eigenen rANS-Strom je Paket kodiert. Dafür gibt es keine Zeilenreferenz. Nach dem Entpacken der Zeilenanfänge stehen für die Suche nur diese Spalten zur Verfügung. Zulässig sind frühere Zeilen des Pakets und die bereits verfügbaren Vorgänger aus dem QPR6-Fenster. Die Spalten werden skaliert, die Vektoren normiert, mit 512 multipliziert, gerundet und auf ±255 begrenzt. Die Suche wählt maximal eine frühere Zeile nach dem größten absoluten Skalarprodukt. Mindestwert geteilt durch 512² ist 0,47 bei 64 bzw. 0,35 bei 128 Werten. Die Schwellen sind heuristisch. Der Decoder lernt das Gewicht der Referenz mit der rekursiven Kleinste-Quadrate-Schätzung aus QPR6. Dazu verarbeitet er auch den schon dekodierten Anfang zum Lernen. Die restlichen Werte kommen aus einem zweiten rANS-Strom.

## Reproduktion
Linux x86-64, Python 3.12 mit NumPy 2.x und g++ mit C++20. Die drei Original-Shards unter project_sources ablegen. Die lexikografische Reihenfolge ist Shard 3, 2, 1 wie bei den Präfixen 21-, 22-, 23-. Als Basis wird mix.qps6 nach reference.sha256 benötigt. Es lässt sich bei Bedarf mit den im QPR6-ZIP enthaltenen Quellen in einem separaten Verzeichnis erzeugen.

In einem frischen Verzeichnis `bash reproduce.sh /pfad/zu/mix.qps6` starten. Das Skript fasst die getesteten Einzelschritte zusammen. Für den separaten Decoder reichen decode.py, die Bibliothek codec.so aus build.sh und das Archiv. Beispiel für ein leeres Zielverzeichnis mit diesen Dateien und einem BLAS-Thread je Prozess ist `OPENBLAS_NUM_THREADS=1 python decode.py p128.qpr7 --write`. Nur eigene vertrauenswürdige Archive verwenden. Getestet auf CPU in derselben Umgebung. Portabilität und GPU-Leistung ungeprüft.

## Dateien
measurements.txt enthält zuerst die XZ-Größen der Metadaten von QPR6 und QPR7. Dann folgen je Paket Tensorname, Zeilenstart, Zeilenanzahl, Anzahl der QPR6-Referenzen, QPR6-Nutzdatenbytes und Vorzeichenbytes. Für jede Präfixlänge folgen vier Werte. Das sind Präfixbytes, Restbytes, Anzahl automatisch gewählter Referenzen und Treffer in der QPR6-Liste derselben Zeile. Treffer sind ein Diagnosewert. Eine abweichende Wahl kann ebenfalls nützlich sein. summary.txt bilanziert die tatsächlichen Archivgrößen und Teilbereiche.

control.txt und comparison.txt untersuchen mit gemessenen rANS-Größen die erste gespeicherte QPR6-Referenz je Zeile mit und ohne getrenntes 128er-Präfix. Die Kontrollvarianten dienen der Ursachenanalyse. Sie wurden nicht als vollständige Archive verifiziert. Die erste Kontrollstufe entfernt neben weiteren Referenzen auch die Vorzeicheninitialisierung. Die nächste Stufe ändert den Start der Vorhersage. Erst die letzte Stufe ersetzt die bekannte erste Referenz durch die automatische Suche mit Schwellenwert.

## Ergebnis

| Variante | Archivbytes | Bit pro Gewicht | Mehrbedarf zu QPR6 |
|---|---:|---:|---:|
| QPR6 | 769.449.722 | 10,327319 | 0 |
| QPR7 mit 64 Werten | 780.617.222 | 10,477206 | 11.167.500 |
| QPR7 mit 128 Werten | 778.858.742 | 10,453604 | 9.409.020 |

Beide Archive bestanden SHA-256 und cmp für alle drei rekonstruierten Shards. Bei 128 Werten steigen die rANS-Nutzdaten um 12.032.120 Bytes. Davon entfallen in der getesteten Reihenfolge 5.930.228 Bytes auf die Reduktion auf die erste Referenz samt Wegfall der Vorzeicheninitialisierung, 2.600.936 auf den getrennten Zeilenanfang und 3.500.956 auf den Wechsel zur automatischen Auswahl. Die übrigen Daten schrumpfen netto um 2.623.100 Bytes. QPR6 bleibt die Basis. Die Messung betrifft die getestete Ein-Referenz-Suche und schließt bessere mehrstufige Verfahren nicht aus.
