[English version](README.en.md)

# Qwen3-0.6B • Verlustfreie BF16-Kompression auf der CPU

## Reproduktion unter Linux x86-64

Das Paket enthält Quelltexte, die QPR8-Vorstufen und Messprotokolle. Die Gewichte und die fertigen Modellarchive sind ausgenommen. In ein neues Verzeichnis entpacken. Python 3.12 mit NumPy, g++ mit C++20, Bash, unzip, sha256sum und cmp werden benötigt. Rund 20 GB freien Plattenplatz vorsehen. Die Skripte erzeugen lokale Zwischenstände. Nur mit eigenen vertrauenswürdigen Eingaben ausführen.

Die drei Original-Shards im Unterordner project_sources ablegen. Ihre Dateinamen müssen in alphabetischer Reihenfolge auf model-00003-of-00003.safetensors, model-00002-of-00003.safetensors und model-00001-of-00003.safetensors enden. Präfixe 21-, 22- und 23- wie beim Versuch verwenden. Die Hashwerte prüft das Startskript. Python ohne -O starten.

```bash
bash reproduce.sh
```

Mit vorhandenem, hashgleichem QPR8-Archiv genügt auch `bash reproduce.sh /pfad/model.qpr8`. Originale sind für den Encoder und den Vergleich erforderlich. Auf abweichender Hardware können die Gleitkommarechnungen der Vorstufen andere Ergebnisse liefern. Im Messlauf liefen Decoder in separaten Verzeichnissen parallel. Die ersten Prüfläufe von QPR9 und QPR11 wurden wegen Speicherdruck beendet. Beim zweiten Durchgang behielt der Decoder nur die jeweils benötigten Matrixdaten. Die vollständigen Vergleiche für QPR10 und die Kontrolle liefen mit der ursprünglichen Speicherverwaltung. Das Startskript prüft die Varianten nacheinander. Der vollständige Ablauf des zusammengefassten Startskripts wurde nicht nochmals separat ausgeführt.

## Versuchsaufbau

596.049.920 BF16-Gewichte einschließlich 65.536 Normwerten. lm_head und embed_tokens sind bytegleich und zählen einmal. Die drei vollständigen Safetensors-Dateien werden samt Headern und beiden Kopien rekonstruiert. Jede gemessene Archivgröße enthält alle für dieses Modell im Format abgelegten Zusatzdaten. Die Software selbst ist wie bei QPR8 ausgenommen.

- QPR9 passt nur die bedingten Häufigkeiten der sieben Mantissenbits innerhalb desselben Vorzeichen- und Exponentenbereichs an. Die Tabellen berücksichtigen Matrixrolle, absolute und relative Exponentenklassen, bisherige Mantissenbits sowie das entsprechende Bit links, oberhalb und in der vorherigen Schicht. Nicht vorhandene Nachbarn liefern null. Der Kontrolllauf without.qpr9 setzt nur die zusätzlichen Nachbarkoeffizienten auf null. QPR8-eigene Referenzen bleiben aktiv.
- Für die neuen Tabellen dient jede vierte Zeile in der Codierreihenfolge als Kontrolle. Der QPR8-Unterbau kennt das gesamte Modell. gain_bits.csv und without.csv zeigen die Log-Wahrscheinlichkeitsgewinne in Bit je Bitposition von niedrig nach hoch. Die erste Zeile enthält die Anpassungsdaten, die zweite die Kontrollzeilen. Die realen Archivgrößen umfassen zusätzlich Tabellen und die Rundung auf ganze rANS-Wörter.
- QPR10 kopiert bitgleiche Embedding-Zeilen aus bereits rekonstruierten Zeilen. Die Indexpaare sind komprimiert. Bei der Suche bestätigt ein direkter Vergleich jeden Hash-Treffer.
- QPR11 ist eine separate Alternative auf QPR9. Zwei nach Sichtung der Daten gewählte Beispiele mit den nullbasierten Zeilennummern 138380 und 151680 dienen als Vorlagen. Mindestens 512 von 1.024 Wörtern müssen übereinstimmen. Das Archiv enthält die Vorlagen selbst, die Zielpositionen, die Auswahl der Vorlage und die vollständigen vorzeichenbehafteten Differenzen der BF16-Bitmuster modulo 65536. Zigzag und LZMA komprimieren diese Differenzen. Vier Layouts wurden gemessen, das kleinste inklusive Modus gespeichert. Die betreffenden Zeilen entfallen im rANS-Strom. Sie stehen dem Decoder vor der weiteren Vorhersage zur Verfügung. Kein externes Wörterbuch.
- Die Vorlagen sind modellspezifisch. Der Versuch misst Archivgrößen, keine Inferenzgeschwindigkeit oder GPU-Dekompression. Eine Übertragbarkeit auf andere Checkpoints bleibt offen.

## Prüfung und Daten

results.csv enthält die Gesamtgrößen. contexts.csv trennt die Wirkung der zusätzlichen Nachbarbits vor den Tabellenkosten. pairs.csv zählt unterschiedliche Bits vor der Umsortierung, detail.csv prüft benachbarte und zufällig gepaarte Zeilen innerhalb der Embedding-Blöcke. Der Ausschluss ähnlicher Paare ist eine nachträgliche Diagnose und kein unabhängiger Test. duplicates.csv enthält direkt geprüfte Wiederholungen. Die zusätzlichen Zeilenverfahren werden mit copy.log und near.log protokolliert. Dort stehen Blockanfang, Zeilenzahl der Ersetzungen und eingesparte Nutzbytes vor dem gemeinsamen Zusatzheader.

Für den separaten QPR11-Decoder nach dem Build genügen decode11.py, unpack.py, near.so, rank.so, read.py und indices.py sowie model.qpr11. In einem leeren Ausgabeordner mit diesen Dateien `python decode11.py model.qpr11 --write` starten. Ohne --write berechnet der Decoder nur Prüfsummen. Die Binärmodule müssen auf dem Zielsystem gebaut werden.

## Gemessene Größen

| Variante | Archiv in Byte | Bit pro Gewicht | Ersparnis gegenüber QPR8 in Byte |
|---|---:|---:|---:|
| QPR8 | 769.332.832 | 10,325750 | 0 |
| QPR9 ohne zusätzliche Nachbarbits | 769.321.990 | 10,325605 | 10.842 |
| QPR9 | 769.319.835 | 10,325576 | 12.997 |
| QPR10 | 768.844.360 | 10,319194 | 488.472 |
| QPR11 | 767.325.395 | 10,298807 | 2.007.437 |

Die Zusatzinformation der Nachbarbits bringt insgesamt 2.155 Byte. Vor Tabellenkosten entfallen auf die 196 Projektionsmatrizen zusammen 8 Byte, auf die ersten 15 Embedding-Blöcke ein Verlust von 1.716 Byte und auf die letzten vier ein Gewinn von 3.980 Byte. Die größere Ersparnis bei QPR11 entsteht durch gemeinsame Vorlagen für 2.202 Zeilen. Der bisherige Datenstrom verkürzt sich um 2.368.240 Byte. Der neue Zusatzblock benötigt 373.800 Byte. Das ergibt gegenüber QPR9 netto 1.994.440 Byte. Ob diese Zeilen dieselbe Funktion haben oder wie sie beim Training entstanden sind, ist ungeklärt.
Kontrollvariante ohne Nachbarbits per SHA-256 geprüft. QPR9, QPR10 und QPR11 per SHA-256 und cmp geprüft. Die Ausgabe des direkten Vergleichs steht in verified.txt.
