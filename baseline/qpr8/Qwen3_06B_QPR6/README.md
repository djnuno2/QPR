[English version](README.en.md)

# QPR6 – Online-Lernen der Referenzkoeffizienten

Versuch am vollständigen Qwen3-0.6B. Basis sind die drei BF16-Original-Shards mit den Prüfsummen in original.sha256. Das aus den Originalen neu erzeugte QPR5-Archiv hat dieselbe SHA-256 wie der vorherige Versuch. Wie bisher werden die beiden bytegleichen Matrizen für Embeddings und Ausgabekopf einmal gezählt und beide wiederhergestellt. Der Nenner beträgt 596.049.920 Gewichte.

| Archiv | Bytes | Bit pro Gewicht | Ersparnis zu QPR5 |
|---|---:|---:|---:|
| QPR5 | 769.888.989 | 10,333215 | – |
| QPR6 ohne Koeffizienten für Zeilenreferenzen | 769.519.778 | 10,328259 | 369.211 |
| QPR6 mit einem Vorzeichen pro Referenz | 769.666.637 | 10,330231 | 222.352 |
| QPR6 mit Auswahl pro Paket | 769.449.722 | 10,327319 | 439.267 |

## Was der Decoder lernt

Der Test ersetzt die 1.498.375 gespeicherten Koeffizienten der QPR4-Zeilenreferenzen. Die Referenzpositionen, ihre Reihenfolge, die Skalen, Verteilungsindizes, Zeilenpermutationen und QPR5-Faktoren einschließlich deren eigener Gewichte bleiben im Archiv. Die Suche nach Referenzen erfolgt weiterhin offline am Original. Die Entscheidung für eine Variante fällt ebenfalls beim Packen. Das Verfahren ist kein vollständig metadatenfreier Prädiktor.

Der Decoder liest zuerst die schon rekonstruierten Referenzzeilen und normiert sie unter Berücksichtigung der Spaltenskalen. Pro Zielzeile startet eine rekursive Kleinste-Quadrate-Schätzung (RLS) mit höchstens 16 Merkmalen. Variante 0 startet mit Nullgewichten und diagonalen Kovarianzen 0,25 und 0,07 für die erste bzw. weitere Referenzen. Variante 1 erhält je ein Vorzeichen und startet mit Beträgen 0,275 bzw. 0,193 und Kovarianzen 0,0225 bzw. 0,0036. Das sind feste Versuchsparameter.

Für jeden Wert berechnet der Decoder aus Merkmalen und bisherigen Gewichten den Erwartungswert und berücksichtigt die Schätzunsicherheit in der Verteilungsbreite. Anschließend rekonstruiert er das originale BF16-Bitmuster über rANS. Erst danach aktualisiert er die Koeffizienten und Kovarianz für den nächsten Wert. Der Encoder berechnet dieselben Wahrscheinlichkeitsintervalle in Vorwärtsrichtung und kodiert sie für rANS rückwärts. Bei der Paketwahl wird die kleinere tatsächliche Paketgröße einschließlich Vorzeichen verwendet. Die 215 Auswahlbytes sind mitgezählt.

## Bilanz der Paketwahl

Die XZ-komprimierten gemeinsamen Metadaten schrumpfen um 1.095.752 Bytes. Der rANS-Strom wächst um 549.480 Bytes. Hinzu kommen 106.789 Bytes für Vorzeichen inklusive Paketauffüllung, 215 Auswahlbytes und ein globales Modusbyte. Netto bleiben 439.267 Bytes. 155 Pakete nutzen Vorzeichen und 60 starten bei null. Das Ziel von 10,30 Bit ist noch 2.035.450 Bytes entfernt.

## Reproduktion

Linux x86-64, Python 3.12 mit NumPy 2.x, g++ mit C++20, unzip. Frisches Arbeitsverzeichnis mit mindestens 12 GB freiem Speicher empfohlen. Unter project_sources genau die drei Shards ablegen, lexikografisch sortiert in der Reihenfolge 3, 2, 1 wie mit den Präfixen 21-, 22- und 23-. Das Paket enthält die Quelltexte einschließlich QPR5, keine Modellgewichte.

- Mit vorhandenem QPR5-Archiv den Befehl `bash reproduce.sh /pfad/zu/sparse.qps5` ausführen.
- Ohne Archiv baut `bash reproduce.sh` zusätzlich die Vorstufen anhand der gespeicherten QPR4-Paketwahl aus dem beiliegenden ZIP auf. Die Einzelstufen wurden im Versuch ausgeführt. Das zusammengefasste Startskript wurde nach dem Lauf erstellt.
- Für die unabhängige Dekodierung genügen decode_all.py, die mit build.sh erstellte codec.so und das betreffende QPR6-Archiv. `python decode_all.py mix.qps6 --write` schreibt die Shards in ein leeres Zielverzeichnis. Ohne --write berechnet der Decoder die Prüfsummen im Speicher.

Die Prüfdateien zero.sha256, sign.sha256 und mix.sha256 enthalten die SHA-256 der rekonstruierten Shards. measures.txt beginnt mit den XZ-Größen vorher und nachher sowie der unkomprimierten Koeffizientenzahl. Danach folgen Tensor, Startzeile, Zeilenzahl, Referenzanzahl, QPR5-Paketbytes, Nullstart-Paketbytes, Vorzeichen-Paketbytes inklusive Vorzeichen und die darin enthaltenen Vorzeichenbytes. report.txt trennt Mehrkosten des rANS-Stroms und Vorzeichen. mix.txt enthält Gesamtbytes, Bitrate, Einsparung und Zahl der Pakete mit Vorzeichen.

Nur für eigene vertrauenswürdige Archive. CPU-Prototyp mit Gleitkommarechnung, getestet in derselben Umgebung. Plattformübergreifende Dekodierung ist ungeprüft. Der Lernschritt hat quadratischen Aufwand in der Zahl der Referenzen und eine sequenzielle Abhängigkeit innerhalb der Zeile. Keine GPU-Messung, keine Aussage zur 27B-Bitrate.
