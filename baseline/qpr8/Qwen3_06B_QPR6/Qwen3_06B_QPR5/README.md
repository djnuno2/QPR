[English version](README.en.md)

# QPR5 – Niedrigrangige Vorhersage der QPR4-Residuen

Versuch am vollständigen Qwen3-0.6B mit 596.049.920 einzeln gezählten BF16-Gewichten. Die drei Eingabedateien stammen aus der verifizierten QPR4-Rekonstruktion. Die SHA-256-Werte der Eingaben stehen in bestdecoded.txt. Die zwei Modelleingaben lm_head und embed_tokens sind bytegleich und werden wie bei QPR4 nur einmal gezählt. Beide werden wiederhergestellt.

## Ergebnis

| Variante | Archiv in Bytes | Bit/Gewicht | Gewinn zu QPR4 in Bytes |
|---|---:|---:|---:|
| QPR4 | 770.051.527 | 10,335396 | 0 |
| Binäre Faktoren oder keine Korrektur | 769.978.514 | 10,334416 | 73.013 |
| Auswahl mit ternären Faktoren | 769.888.989 | 10,333215 | 162.538 |

Die letzte Variante spart brutto 663.784 Bytes an rANS-Daten. Die zusätzlichen Faktoren, Masken und Längenfelder beanspruchen 501.246 Bytes. Von 215 Paketen nutzen 154 ternäre Faktoren, eines binäre Faktoren und 60 keine Korrektur. Der Zusatzgewinn ist mit rund 0,0211 Prozent des QPR4-Archivs klein. Die Kosten der Suche, der Rekonstruktion und des GPU-Zugriffs sind in den Dateigrößen nicht abgebildet. Der Versuch liefert keine Aussage über 27B.

## Ansatz

QPR4 bleibt einschließlich Reihenfolge, Referenzen, Skalen und Verteilungstabellen fixiert. Der Encoder bildet das standardisierte Residuum je Paket. Eine randomisierte SVD mit vier Iterationen und 40 Suchrichtungen liefert Startwerte für bis zu 32 Rang-eins-Terme. Je Term optimieren abwechselnde Projektionen die beiden Vektoren. Nach dem Fit wird der Beitrag vor dem nächsten Term abgezogen. Jeder Term speichert ein Float32-Gewicht. Nur die Vorhersage wird quantisiert. Der rANS-Strom kodiert weiter das originale BF16-Bitmuster.

Im ersten Versuch liegen die Vektoreinträge bei −1 oder +1. Im zweiten Versuch darf ein Eintrag null sein. Ein nach Beträgen sortierter Schwellenwertvergleich berücksichtigt die geschätzte Entropie der Maske und die Anzahl benötigter Vorzeichen. Die Maske und die Vorzeichen der aktiven Elemente werden gepackt und gemeinsam mit zlib komprimiert. Die Rangvorauswahl ist heuristisch. Für die binäre Variante werden Rang 1, Rang 32 und der nach geschätztem Nettogewinn beste Rang tatsächlich gepackt. Für die ternäre Variante wird aus 1, 2, 4, 8, 12, 16, 24 und 32 ein Rang anhand der geschätzten Fehlerreduktion und der gemessenen Faktorkosten vorausgewählt und gepackt. Anschließend gewinnt je Paket der kürzere tatsächliche Datenstrom. Keine Garantie für das globale Optimum.

## Reproduktion

Linux x86-64, Python 3.12 mit NumPy 2.x und g++ mit C++20. Gewichte und große Binärarchive sind nicht im ZIP. Im Ordner qpr4 sind die bisherigen Quellen enthalten. Für die Reproduktion aus den Originalen zuerst den dortigen Anleitungen einschließlich best.sh folgen. Als Eingabe dient die kleinere model.qpc4 gemäß best.sha256. Die drei Shards unter project_sources müssen lexikografisch in der Reihenfolge 3, 2, 1 stehen. Die Namenspräfixe 21-, 22-, 23- wie beim alten Stand erfüllen dies.

```bash
bash check.sh qpr4/model.qpc4
```

Alternativ lassen sich für den Test die drei Shards aus dem bereits vorhandenen QPR4-Archiv rekonstruieren. Dafür im separaten Ordner mit der QPR4-Version von codec.so arbeiten. QPR5 verwendet eine neue C++-Schnittstelle. Für die eigenständige Dekodierung der besten Variante genügen decode_sparse.py, die QPR5-Bibliothek codec.so aus build.sh und sparse.qps5. Der Befehl python decode_sparse.py sparse.qps5 --write schreibt drei Shards in ein leeres Zielverzeichnis. Ohne --write berechnet er die SHA-256-Prüfsummen im Speicher. Nur vertrauenswürdige Testarchive verwenden. Plattformübergreifende Dekodierung und GPU-Betrieb sind ungeprüft.

## Messdateien

results.txt enthält je Paket den Tensornamen, die Anfangszeile, Zeilenzahl, QPR4-Bytes, binäre Paketbytes, Rang, führenden approximativen Singulärwert, geschätzten Gewinn und tatsächliche Differenzen einzelner Ränge zu QPR4. sparse.txt enthält Name, Anfang, Zeilenzahl, QPR4-Bytes, finale Paketbytes, Kennbyte, binäre Bytes, ternäre Bytes ohne zusätzliches Längenfeld, gewählte Faktorbytes ohne das vier Byte große Längenfeld und vorausgewählten ternären Rang. Ab Kennbyte 128 ist der Rang gleich Kennbyte minus 128. Die Byteangaben betreffen Paketdaten. Die vollständigen Archivgrößen einschließlich gemeinsamer Metadaten stehen in report.txt, Zeilen 3, 4 und 6. Zeile 7 ist eine Bilanz bei erzwungener ternärer Variante. archives.sha256 dokumentiert die Archivprüfsummen.
