# Grundy-Wert und Spielsumme: Zerlegen und fair suchen – Streamlit-Demo

**[→ Demo live ausprobieren](https://sebastianhanisch-grundy-wert-demo.streamlit.app/)** (die App ist noch nicht deployt)

Stück der Linie **Kombinatorische Spiele** in der „Konzepte“-Reihe für die Website „Sebastian Hanisch – Operations Research und Machine Learning“. Das Repo gehört zu `github.com/sebastianhanisch-net/grundy-wert-demo`. Die Spiele sind das Vehikel, es gibt keine Logistikkulisse: Nim, Kayles (Reihen von Pins), Node Kayles und Geography, immer im **Normalspiel** (wer nicht ziehen kann, verliert), unparteiisch und endlich. Neben diesem Stück stehen in der Linie `nim-summe-demo` (die Nim-Summe und die Zählformeln der Nim-Zustände), `oktale-spiele-demo`, `wythoff-demo`, `misere-demo` und `partizane-spiele-demo`.

## Warum dieses Problem

Eine Spielsumme aus unabhängigen Teilen (Nim-Haufen, Kayles-Reihen) hat sehr viele Positionen. Der Satz von Sprague–Grundy sagt: Jedes Teil ist in jeder Summe gleichwertig zu einem Nim-Haufen, und der Ausgang der Summe folgt aus dem XOR der **Grundy-Werte** der Teile. Die Kernfrage: **Was spart die Zerlegung gegenüber einer fairen Suche, in benannten Einheiten und mit Budget?** „Fair“ heißt: Die Suche bricht beim ersten Gewinnzug ab, merkt sich Ergebnisse in einer Tabelle auf der sortierten Multimenge der Reihen und zieht in einer festen, von der Instanz unabhängigen Reihenfolge ohne Tabelle der Lösung („Suche F“, in zwei Ordnungen; die Ordnung Mitte-zuerst nutzt Strukturwissen über Kayles, siehe Zugreihenfolgen). Die Wahrheit ist nie das mex: Die Aussagen werden gegen eine Rückwärtsinduktion ohne mex und ohne XOR geprüft. Bei Nim und Kayles bricht sie beim ersten Gewinnzug ab und besucht nicht alle Positionen; bei Node Kayles und Geography läuft sie über alle erreichbaren Zustände. Der Grundy-Wert einer Position ist der **eine** Nim-Haufen h, für den „Position + Haufen h“ eine P-Position ist.

## Modell

* **Spiele:** Nim (k Haufen, ein Zug verkleinert einen Haufen), Kayles (Reihen aus Pins; ein Zug entfernt einen Pin oder zwei benachbarte Pins, die Reihe zerfällt in null, eine oder zwei Reihen), Node Kayles (ein Knoten wird gewählt, er und seine Nachbarn werden entfernt; die Restmenge zerfällt in Zusammenhangskomponenten) und Geography (gerichteter Graph, Startknoten 0, die Marke wandert entlang eines Pfeils, kein Knoten wird zweimal besucht).
* **P und N:** P: Der Spieler am Zug verliert (der Beginner verliert); N: Er gewinnt. Jede Tabelle nennt den Start.
* **Grundy-Wert:** mex der Werte der Optionen (kleinste Zahl ab 0, die fehlt); eine Summe ist P genau dann, wenn das XOR der Werte 0 ist. Die Kayles-Reihen 0 bis 11 haben die Werte 0, 1, 2, 3, 1, 4, 3, 2, 1, 4, 2, 6.
* **Zähleinheiten, nie vermischt:** **Knoten** (aufgeklappte Positionen einer Suche), **Treffer** (aus der Tabelle beantwortet), **erzeugte Kinder** (Züge, die die Suche ansieht), **Zustände** (alle von der Startposition erreichbaren Positionen, die eine vollständige Rückwärtsinduktion besuchen müsste; eine Kayles-Reihe aus n Pins hat p(n + 1) davon, in `gru_frozen.json` sind die Zahlen der Einzelreihen aus dieser Formel eingesetzt, nicht aufgezählt; aufgezählt bestätigt ist sie für n = 1 bis 30), **Komponentenzustände** (Einträge der Grundy-Tabelle bei Node Kayles), **Optionspaare** (Kayles, beim mex, ungeordnet a ≤ b: n(n + 1) ÷ 2, 1830 bei n = 60), **Optionen** (Node Kayles, beim mex betrachtete Züge) und **XOR-Operationen** (zum Verknüpfen der Reihenwerte: k − 1 bei k Reihen; je Optionspaar kommt beim mex ein weiteres XOR hinzu, das in den Optionspaaren mitgezählt ist). Sekunden sind nirgends eine Messgröße.
* **Budget:** Die Suche zählt Knoten; wird das Budget überschritten, gilt der Lauf als abgebrochen („über dem Budget“, nicht „unlösbar“). Die Raster sind mit 300 000 Knoten ausgewertet, die Einzelreihen mit 2 000 000 Knoten gemessen; die Nim-Messreihe hat 150 000 Knoten.
* **Alle Instanzen sind erfundene Zufallsdaten** (zufällige Zerlegungen, G(n, p), zufällige Digraphen), erzeugt mit SplitMix64 aus festen Zufalls-Seeds (der Zufalls-Seed der Messreihen ist 20261213); die Demo berät nicht, sie rechnet Spiele. Die Formeln stehen im 📐-Expander der App.

## Methodik

* **Experiment 1: Wert aus der Definition.** Kayles-Reihe oder Nim-Haufen der Größe n: die Optionen mit ihren Werten, das mex, und die Probe aus der Definition (welche Haufen h machen „Position + Haufen h“ zu P).
* **Experiment 2: Gleichwertig, nicht gleich.** Eine Kayles-Reihe A mit Wert g und der Nim-Haufen g haben in jedem Kontext (leer, ein oder zwei Nim-Haufen 1 bis 7, wahlweise dazu eine Kayles-Reihe 1 bis 8: 324 Kontexte) denselben Ausgang; ein anderer Haufen stimmt nicht in allen Kontexten überein.
* **Experiment 3 (Kern): Zerlegen gegen durchsuchen.** Kayles-Summen aus k = 1 bis 4 Reihen mit T = 12 bis 48 Pins (bis zu 4 Instanzen je Klasse): Suche F natürlich und Mitte-zuerst (Knoten), dazu rohe Suchen (Baum ohne Tabelle, Tabelle auf der Bitmaske des Bretts, nur T ≤ 24 gemessen) und die Grundy-Rechnung (Optionspaare, XOR-Operationen). Dazu Nim als Gegenprobe (Baum, Tabelle auf geordneten Tupeln, Tabelle auf sortierten Tupeln). Bis 40 Pins rechnet die App selbst, die Zellen mit 48 Pins stehen in `gru_frozen.json`.
* **Experiment 4 (Falle): „Die Suche wird unbrauchbar“.** Einzelreihen bis 60 Pins, eingefroren; die Grenze hängt am Budget.
* **Experiment 5: Graphenspiele.** Node Kayles zerfällt in Komponenten; Geography hat keine Summe. Positionen (Komponentenzustände gegen Knoten) und Züge (Optionen gegen erzeugte Kinder) stehen getrennt.
* **Zugreihenfolgen der Suche F:** *natürlich*: Reihen aufsteigend, 1 Pin vor 2 Pins, Teilung von außen nach innen; *Mitte-zuerst*: Reihen von der längsten, 2 Pins vor 1 Pin, Teilung von der Mitte nach außen. Beide Ordnungen sind fest und hängen nicht von der Instanz ab; eine Ordnung, die Gewinnzüge aus einer Tabelle der Lösung vorzieht, ist kein faires Verfahren und kommt nicht vor. Mitte-zuerst nutzt aber die Spiegelsymmetrie von Kayles (der Mittezug lässt zwei gleich lange Reihen übrig): In Einzelreihen gerader Länge ist ihr erstes Kind ein Gewinnzug, in der natürlichen Ordnung steht der Gewinnzug nicht an erster Stelle (beides geprüft für n = 2 bis 60). Mitte-zuerst ist damit eine Heuristik mit Strukturwissen über die Lösung.
* **Alpha-Beta** mit dem Fenster (−1, +1) hat auf den zwei Werten Gewinn und Verlust nichts Eigenes: 15 von 15 festen kleinen Kayles-Instanzen haben dieselben Knoten, Treffer und Kinder wie Suche F. Darum gibt es keine eigene Spalte.
* **Literatur** (aus der Literatur, Zusammenfassung gelesen, vor Veröffentlichung am Original prüfen): Bouton (1901/02), Annals of Mathematics 3; Sprague (1935/36), Tôhoku Mathematical Journal 41; Grundy (1939), Eureka 2. Zur Komplexität (nur Einordnung, nicht gemessen): die Frage „gewinnt der Beginner?“ ist für Node Kayles und gerichtete Geography auf allgemeinen Graphen PSPACE-vollständig (Schaefer 1978; für Geography schreiben die Quellen den Härtebeweis Schaefer 1978 oder Lichtenstein–Sipser 1980 zu); die ungerichtete Knoten-Variante der Geography ist nach Sekundärquellen (Vorlesungsnotizen) polynomial lösbar; die Zuordnung dieses Ergebnisses zu Fraenkel–Scheinerman–Ullman 1993 ist nicht bestätigt, denn deren Titel nennt die Kanten-Variante („Undirected edge geography“), und ist am Original zu prüfen. Das sagt nichts über zufällige Graphen mit 6 bis 22 Knoten.

## Befunde (gemessen, keine Behauptungen)

Die Zahlen der Tabelle sind in `tests/test_claims.py` neu gerechnet (oder gegen `gru_frozen.json` gelesen; die Datei prüft `tests/test_frozen.py` an einer Auswahl von Zellen neu, und `tools/gru_make_tables.py --check` rechnet sie ganz neu); einzelne Nebenzahlen in den Erläuterungen stehen in keinem eigenen Test. Medians über die Instanzen einer Zelle; bei gerader Instanzzahl ist es das Mittel der beiden mittleren Werte, auf eine ganze Zahl abgerundet (Standardzelle: Optionspaare 144,5 → 144, Zustände 11 697,5 → 11 697), sodass ein angezeigter Median kein Wert einer Instanz sein muss. „Im Budget“ heißt höchstens so viele Knoten wie das Budget.

| Frage | Befund | Test |
|---|---|---|
| Wert aus der Definition | Kayles-Reihe 5 hat den Grundy-Wert 4 (nicht 5): von 9 geprüften Haufen macht genau h = 4 die Summe zu P. Für die Reihen 1 bis 24 und die Nim-Haufen 1 bis 24 stimmt die Probe aus der Definition mit dem mex überein; der größte Kayles-Wert bis n = 24 ist 7. | `test_claims.py`, `test_oracle_grundy.py` |
| Gleichwertig, nicht gleich | Kayles-Reihe 0 bis 10 gegen den Haufen mit ihrem Grundy-Wert: in 324 Kontexten je Reihe gleicher Ausgang (3564 von 3564 Vergleichen). Reihe 5 hat 11 erreichbare Positionen, der Haufen 4 hat 5. | `test_claims.py` |
| Grundy-Rechnung | Bis n = 60 genau n(n + 1) ÷ 2 Optionspaare (1830 bei n = 60); zum Verknüpfen der Reihenwerte k − 1 XOR-Operationen, je Optionspaar ein weiteres beim mex (in den Optionspaaren enthalten). | `test_claims.py` |
| Rohe Suche, Budget 300 000 Knoten | Baum ohne Tabelle: bei T = 12 Pins in 19 von 19 Läufen über dem Budget. Tabelle auf der Bitmaske: bei T = 16 alle 20 Läufe im Budget (Median je Zelle 15 517 bis 47 499 Knoten), bei T = 20 in 19 von 20 Läufen über dem Budget. | `test_claims.py`, `test_frozen.py` |
| Suche F bei T = 48 Pins | Alle 24 Summen aus 2 bis 4 Reihen: 56 016 bis 201 949 Knoten, also im Budget von 300 000 Knoten. Standardzelle (4 Reihen, 32 Pins, Start P): natürlich 10 989 (9 687 bis 11 850), Mitte-zuerst 5 868 (5 694 bis 7 230) Knoten; Grundy: 144 Optionspaare (Median der vier Instanzen 190, 120, 153, 136: 144,5, abgerundet; Spanne 120 bis 190) und 3 XOR-Operationen für die Reihenwerte. | `test_claims.py` |
| Wie viele Zustände öffnet die Tabelle? | Knoten ÷ Zustände (Median der Quotienten je Zelle, 14 Zellen mit T = 24 und 32, je 1 bis 4 Instanzen): natürlich 0,70 bis 0,95, Mitte-zuerst 0,35 bis 0,70. Die natürliche Ordnung öffnet also 70 bis 95 % aller Zustände, bei den Einzelreihen n = 44 bis 60 sogar 96 bis 97 %, Mitte-zuerst 35 bis 70 %. Die Tabelle auf der Multimenge nutzt damit schon die Aufteilung in Reihen, spart gegenüber der vollständigen Aufzählung der Zustände aber in der natürlichen Ordnung wenig. Standardzelle: 11 697 Zustände. | `test_claims.py` |
| „Die Suche wird unbrauchbar“ | Einzelreihe, Start N, Suche F in Knoten: n = 44 / 48 / 52 / 56 / 60: natürlich 85 429 / 166 715 / 318 624 / 594 479 / 1 089 653, Mitte-zuerst 48 007 / 93 633 / 167 016 / 331 237 / 636 998. **Bei 300 000 Knoten reicht natürlich bis zum gemessenen Punkt n = 48 und bricht beim nächsten gemessenen Punkt n = 52 ab; Mitte-zuerst reicht bis zum gemessenen Punkt n = 52 und bricht beim nächsten, n = 56, ab. Bei 2 000 000 Knoten bleiben beide Ordnungen bis n = 60 im Budget.** Gemessen sind nur n = 4, 8, ..., 32, 40, 44, 48, 52, 56, 60; die Grenze liegt irgendwo zwischen zwei gemessenen Punkten. In diesen Einzelreihen (n = 44 bis 60) unterscheiden sich die Ordnungen um den Faktor 1,7 bis 1,9 (Knoten natürlich ÷ Knoten Mitte-zuerst); auf den Rastersummen liegen die Mediane der Quotienten je Zelle zwischen 1,15 und 2,78. | `test_claims.py` |
| Nim als Gegenprobe | 4 Haufen, Größen 1 bis 15, Start P, Budget 150 000 Knoten: Baum ohne Tabelle in 4 von 5 Läufen über dem Budget, Tabelle auf geordneten Tupeln 3 659 Knoten (65 536 Zustände), auf sortierten Tupeln 863 Knoten (3 876 Zustände); 3 XOR-Operationen. 6 Haufen, Größen 1 bis 23: 191 102 976 geordnete, 475 020 sortierte Zustände. Knoten ÷ sortierte Zustände bei Start P: Median je Zelle 0,05 bis 0,65 (25 Zellen), also **kein fester Anteil**. | `test_claims.py` |
| Node Kayles, 22 Knoten, 5 Graphen je Zelle | p = 0,15: 9 211 Zustände; Suche F 3 137 Knoten und 9 616 erzeugte Kinder; Zerlegung 954 Komponentenzustände und 8 129 Optionen (Optionen < Kinder in 4 von 5 Graphen). p = 0,5: 246 Zustände, Suche F 43 Knoten und 79 Kinder, Zerlegung 187 Komponentenzustände und 894 Optionen: die Suche liegt im Median über 5 Graphen in beiden Einheiten vorn (bei den Komponentenzuständen liegt die Zerlegung in 1 von 5 Graphen vorn). **Ob die Zerlegung vorn liegt, hängt an der Dichte.** Mit 15 Graphen bleibt die Richtung (p = 0,15: Zerlegung bei den Optionen vorn in 10 von 15 Graphen); bei einzelnen Graphen (4 von 15 bei p = 0,15) liegt sie nur in einer der beiden Einheiten vorn. Dass auch die Einheit das Ergebnis dreht, zeigt nur die Zelle p = 0,3 mit 5 Graphen (Komponentenzustände 460 gegen 500 Knoten, aber 3 244 Optionen gegen 1 248 Kinder); mit 15 Graphen liegt sie bei den Komponentenzuständen nicht mehr vorn (565 gegen 376). | `test_claims.py` |
| Geography, keine Summe | Zufällige Digraphen mit mittlerem Ausgrad 6 (Pfeilwahrscheinlichkeit 6 ÷ (n − 1), kein fester Ausgrad), Median über 5 Graphen: Suche F 70 / 557 / 7 549 / 65 007 Knoten bei n = 8 / 12 / 16 / 20; Zustände 431 / 7 671 / 120 946 und bei n = 20 in 5 von 5 Graphen über 300 000. Der vollständige Digraph K_n hat 1 + (n − 1)·2^(n − 2) Zustände (K_4: 13). | `test_claims.py`, `test_graphs.py` |

### Befunde und Korrekturen gegenüber dem Plan

* **Optionspaare bei T = 48:** Der Plan nannte „Median 351 bis 820 Optionspaare je Zelle“. Die Neumessung gibt für die Zellen mit 2 bis 4 Reihen als **Median über die Instanzen 267,5 bis 597** (hier ohne Abrunden); 351 bis 820 sind die **größten** Werte je Zelle. Für eine einzelne Reihe aus 48 Pins sind es 1 176. Die App und diese README nennen den Median.
* **Knoten ÷ Zustände:** Der Plan nannte natürlich 0,70 bis 0,97 und Mitte-zuerst 0,35 bis 0,69. Die Neumessung (Median der Quotienten je Zelle) gibt 0,70 bis 0,95 und 0,35 bis 0,70 auf denselben 14 Zellen; der Planwert 0,97 ist hier nicht entstanden. Die Deutung „schon halb zerlegt“ des Plans gilt nur eingeschränkt: Die natürliche Ordnung öffnet 70 bis 95 % aller Zustände (siehe Befund).
* **Nim-Messreihe:** Die Obergrenze von 4 Sekunden je Lauf aus dem Plan entfällt (sie wäre nicht reproduzierbar); die Nim-Zellen haben nur das Budget von 150 000 Knoten. Der Median „kein fester Anteil“ liegt hier bei 0,05 bis 0,65 über 25 Zellen (Plan: 0,11 bis 0,58 über 6 Zellen).
* **Zufallszahlen:** Statt `random()` des Plans erzeugt `gru_rng.py` (SplitMix64, Kopie der Vorlage) alle Zufallsdaten; die Zustände, Knoten und Optionen der Graphenzellen stimmen mit dem Plan überein (n = 22: 9 211 / 3 137 / 954 / 8 129 bei p = 0,15 und 246 / 43 / 187 / 894 bei p = 0,5).
* **Übernommen ohne Abweichung:** die Einzelreihen (alle zehn Zahlen), die Zellen der Standardfälle (z. B. 4 Reihen, 48 Pins, Start P: 190 113 und 111 619 Knoten), Geography 12/6 (7 671 Zustände, 557 Knoten) und 16/4 (40 611 und 1 923).

## Ehrliche Grenzen

* **Gemessen sind nur** Kayles (Einzelreihen bis 60 Pins, Summen aus 1 bis 4 Reihen bis 48 Pins, je bis zu 4 Instanzen je Zelle und Klasse), Nim mit zufälligen Stellungen, G(n, p) und zufällige Digraphen (5 Graphen je Zelle, Nachmessung 15). Mehr als 4 Reihen, Summen über 48 Pins und strukturierte Graphen sind nicht gemessen. Die Zustandszahlen der Einzelreihen in `gru_frozen.json` sind aus p(n + 1) eingesetzt, nicht aufgezählt.
* **Die Aussage „Zerlegung ist billiger“** gilt in der gemessenen Einheit und gegen die gemessene Suche. Bei Node Kayles kippt sie mit der Dichte; ob auch die Einheit entscheidet, zeigt nur eine Zelle mit 5 Graphen (p = 0,3), die bei 15 Graphen nicht bleibt. Bei einzelnen Graphen weichen die Einheiten voneinander ab. Die Zählungen sind verschiedene Einheiten (Knoten, Optionspaare, XOR-Operationen), ein Zeitvergleich ist nicht gemessen.
* **Die rohen Suchen** (Baum ohne Tabelle, Tabelle auf der Bitmaske) sind im Raster nur bis T = 24 Pins gemessen, bei den Einzelreihen der Baum bis n = 20 und die Bitmaske bis n = 32; darüber sagt die Demo nichts („nicht gemessen“, nicht „über dem Budget“).
* **Ein Budget** ist eine Obergrenze der Knoten, keine Aussage über Unlösbarkeit. „Über dem Budget“ heißt nicht „aperiodisch“ oder „nicht entscheidbar“; ob eine Suche im Budget bleibt, hängt an der Zugreihenfolge (Faktor 1,7 bis 1,9 zwischen den zwei Ordnungen in den Einzelreihen n = 44 bis 60; auf den Rastersummen liegen die Mediane je Zelle zwischen 1,15 und 2,78).
* **Normalspiel, unparteiisch, endlich:** Misère, partizane Spiele und Schleifenspiele sind nicht Teil dieser Demo.
* **Die Klasse (P oder N)** der Instanzen wird nach dem Grundy-XOR gewählt und im Messcode von der Suche F bestätigt (0 Abweichungen); gegen die Rückwärtsinduktion prüfen sie die Tests an Zellen bis T = 20. Die Klasse sagt nichts über den Suchaufwand.
* **Das PSPACE-Ergebnis** ist eine Aussage über den schlechtesten Fall bei allgemeinen Graphen; die gemessenen Graphen haben höchstens 22 Knoten.

## Verifikation

* **Kern:** `tests/test_core.py` (Mini-Instanzen von Hand gerechnet: Kayles 4 → 1, 5 → 4, (1, 4) ist P, (2, 2) ist P, Werte 0 bis 30, Optionspaare, p(n + 1)), `tests/test_search.py` (Suche F von Hand gezählt: (2, 2) natürlich 6 Knoten und 3 Treffer, Nim (1, 1) sortiert 3 Knoten, Abbruch, Budget, Alpha-Beta, Verzweigungstest der zwei Ordnungen), `tests/test_graphs.py` (Weg 3 = 2, Kreis 4 = 0, Dreieck = 1, Stern 3 = 1; Geography 0 → 1 → 2 ist P).
* **Orakel gegen die Definition:** `tests/test_oracle_grundy.py` spielt Kayles auf dem rohen Brett (Bitmaske, ohne Zerlegung und ohne XOR), Nim auf geordneten Tupeln, Node Kayles auf allen 1024 Graphen mit 5 Knoten und 60 zufälligen Graphen mit 8 Knoten, Geography auf Pfaden, und vergleicht erst dann mit mex und XOR.
* **Zahlen:** `tests/test_claims.py` rechnet die Zahlen der Befunde neu (Nebenzahlen der Erläuterungen nicht alle); `tests/test_frozen.py` prüft die Datei `gru_frozen.json` in allen Zellen auf innere Widersprüche (jedes erzeugte Kind ist ein Knoten oder ein Treffer, Knoten ≤ Zustände) und rechnet eine Auswahl von Zellen neu.
* **Randfälle, Verdikte, Presets:** `tests/test_edge_cases.py` (leere Position, eine Reihe, Budget 1, Geography ohne Pfeile), `tests/test_verdicts.py` (jedes Verdikt an handgesetzten Zeilen, alle Zweige und Schwellen), `tests/test_presets.py` (vollständig, gültig, eindeutig).
* **Oberfläche:** AppTest für den Standardlauf, jedes Preset, jeden Knopf und jeden Regler an seinen Grenzen (`tests/test_app.py`), Layout und Hervorhebung (`tests/test_layout.py`), Footer, Laufzeit-Importe, Kopien gemeinsamer Module (`tests/test_copies.py`, `tests/test_modul_frisch.py`).
* **Tests:** 313 Tests.

## Dateistruktur

| Datei | Zweck |
|---|---|
| `.github/workflows/tests.yml` | CI: Push, Pull Request, wöchentlicher Canary |
| `.gitignore` | venv, Caches, Streamlit-Secrets |
| `.streamlit/config.toml` | Streamlit-Einstellungen (keine Nutzungsstatistik) |
| `app.py` | Streamlit-App mit fünf Experimenten |
| `gru_constants.py` | Regler-Grenzen, feste Annahmen, Farben, Presets |
| `gru_core.py` | Spielsumme aus Atomen, Rückwärtsinduktion (Wahrheit), mex, Grundy-Tabellen |
| `gru_search.py` | Suche F, Zugreihenfolgen, Alpha-Beta als Hinweis |
| `gru_graph.py` | Node Kayles und Geography |
| `gru_instanzen.py` | Zufällige Instanzen (Zerlegungen, Nim-Stellungen) |
| `gru_measure.py` | Messläufe in benannten Einheiten |
| `gru_evaluation.py` | Rechnungen der Experimente, Tabellen, Verdikte |
| `gru_visualization.py` | Plotly-Abbildungen (Achsen gesperrt) |
| `gru_layout.py` | Fester Kopf (Stylesheet) |
| `gru_presets.py` | Permalink, Presets, Zufalls-Seed-Button |
| `gru_rng.py` | SplitMix64 (unveränderte Kopie der Vorlage) |
| `gru_frozen.json` | Eingefrorene Messreihen (Erzeuger: `tools/gru_make_tables.py`) |
| `modul_frisch.py` | Lädt geänderte Hilfsmodule nach einem Update neu |
| `tools/gru_make_tables.py` | Erzeugt und prüft (`--check`) die eingefrorenen Messreihen |
| `requirements-dev.txt` | Laufzeit plus pytest |
| `requirements.txt` | Laufzeit-Bibliotheken (ungepinnt) |
| `tests/` | Siehe Verifikation |

## Bewusst nicht umgesetzt

* **Eigene Spalte für Alpha-Beta:** auf zwei Werten nichts Eigenes (15 von 15 gleiche Zählungen).
* **Eine Suche mit Tabelle der Lösung** (Gewinnzüge aus einer Tabelle zuerst): wäre kein faires Verfahren.
* **Sekunden:** keine Laufzeitvergleiche; nur deterministische Zählungen.
* **Subtraktionsspiele, Perioden, Misère, Zahlen und Temperaturen:** andere Fragen, sie gehören zu anderen Stücken der Linie.
* **Strukturierte Graphen und mehr als 4 Reihen:** nicht gemessen.

## Lokal ausführen

```bash
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

pip install -r requirements.txt
streamlit run app.py
```

## Tests ausführen

```bash
pip install -r requirements-dev.txt
pytest tests/ -v
```

Die eingefrorenen Messreihen neu rechnen und vergleichen (dauert einige Minuten):

```bash
python tools/gru_make_tables.py --check
```

Gebaut mit Streamlit, Plotly und NumPy.

---

Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html).
