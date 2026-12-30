[English version](README.en.md)

# QPR2 für Qwen3-0.6B

CPU-Forschungsprototyp mit vollständiger BF16-Rekonstruktion. Das Paket enthält Quellcode, Messdaten und Prüfsummen. Gewichte und Archiv sind nicht enthalten.

## Reproduktion unter Linux x86-64
Python 3.12 mit NumPy 2.x und g++ mit C++20. Drei Original-Shards gemäß hashes.txt in project_sources ablegen. Die lexikografische Sortierung der Namen muss Shard 3, 2, 1 ergeben, wie bei den Präfixen 21-, 22-, 23- im Test. In einem frischen Verzeichnis starten.

```bash
export OPENBLAS_NUM_THREADS=1
bash build.sh
python fit.py > search.log
python pack.py > sizes.txt
bash check.sh
```

Der separate Decoder benötigt nur decode.py, codec.so und packets/model.qpr. Mit python decode.py packets/model.qpr --write stellt er die Shards im aktuellen Verzeichnis wieder her. check.sh führt zusätzlich cmp gegen jede Originaldatei aus. Nur eigene vertrauenswürdige Archive verwenden. Die Tabellen werden mit Gleitkommafunktionen erzeugt. Plattformübergreifende Dekodierung ist ungeprüft.

## Verfahren
Pro Zeile werden maximal 32 Kandidaten nach absoluter normalisierter Korrelation ausgewählt. Als Quellen dienen frühere Zeilen, zuvor verarbeitete Matrizen derselben Gruppe und die entsprechende Gruppe der vorherigen Schicht. Für Embeddings beginnt das Fenster 16.384 Zeilen vor dem aktuellen 8.192er-Block oder am Matrixanfang. Die Gruppen sind up/down/gate, k/q und v/o. down und o sind transponiert.

omp.cpp wählt schrittweise nach dem verbleibenden Erklärungsbeitrag aus. pack.py löst für jede Obergrenze eine gemeinsame regularisierte Ausgleichsrechnung, quantisiert die Koeffizienten logarithmisch und schätzt die Skalen anhand der Residuen neu. Der rANS-Codec kodiert die unveränderten BF16-Bitmuster mit einer verschobenen festen Gaußmischung. Der Bereich der vorhergesagten Mittelwerte wurde auf ±8 Standardabweichungen erweitert. Die Änderungen gegenüber QPR1 wurden gemeinsam getestet. Nur die Referenzobergrenzen werden im direkten Vergleich variiert.

## Messdaten
sizes.txt enthält je Zeile Tensor, Startzeile, Gewichte, Paketbytes bei maximal 4, 8 und 16 Referenzen, kleinste Paketgröße, gewählte Obergrenze, Metadatenbytes inkl. Rahmen, Anzahl genutzter Referenzen und davon Referenzen auf die vorige Schicht. extra enthält Header und eindimensionale Tensoren. Die Paketwahl kostet kein zusätzliches Feld, da die Referenzzahl pro Zeile gespeichert ist. Nur das jeweils kleinste Paket geht in das geprüfte Archiv ein. full.txt enthält die QPR1-Referenzmessung. totals2.txt aggregiert die Größen mit stats.py. lm_head und embed_tokens werden einmal gezählt und doppelt wiederhergestellt.

## Geprüfter Lauf
771.009.748 Bytes für 596.049.920 Gewichte ergeben 10,34825738 Bit pro Gewicht. Davon entfallen 4.805.248 Bytes auf Metadaten, Paketrahmen und extra. check.sh wurde erfolgreich ausgeführt. Alle drei Shards stimmten im Bytevergleich überein. hashes.txt enthält die Originalprüfsummen, decoded.txt die SHA-256-Werte der neu geschriebenen Shards. Leere Kandidaten sind bei der Auswahl ausgeschlossen. Encoder und Decoder prüfen positive Rückwärtsabstände.
