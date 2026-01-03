# Detaillierte Programmbeschreibung: Mongolian Dictionary Parser & Analyzer

## 1. Einleitung und Zielsetzung

Das vorliegende Softwaresystem stellt eine spezialisierte Lösung für die digitale Aufbereitung und vergleichende Analyse historischer mehrsprachiger Wörterbücher dar. Im Zentrum steht die Verarbeitung eines mongolisch-deutsch-russischen Wörterbuchs aus dem Jahr 1835, verfasst von I.J. Schmidt, das als OCR-gescannter Text[^1] vorliegt. Die primäre Zielsetzung besteht darin, diese unstrukturierten, fehleranfälligen OCR-Daten in maschinenlesbare, strukturierte Formate zu überführen und dabei die wissenschaftliche Integrität der historischen Sprachdaten zu bewahren.

Das Programm adressiert dabei mehrere zentrale Herausforderungen der digitalen Geisteswissenschaften: die Extraktion von trilingualen Textabschnitten aus verrauschten OCR-Daten, die präzise Spracherkennung unter Berücksichtigung historischer Orthographien, die Qualitätsbewertung der extrahierten Einträge sowie die vergleichende lexikographische Analyse über verschiedene Wörterbuchquellen hinweg.

## 2. Architektur und Systemdesign

Die Softwarearchitektur folgt einem modularen Aufbau mit klar definierten Verantwortlichkeiten. Das System gliedert sich in drei Hauptkomponenten: das Extraktionsmodul für OCR-basierte Wörterbuchparsierung, das Vergleichsmodul für cross-linguistische Analysen sowie das Orchestrierungsmodul, das den gesamten Analyseworkflow koordiniert.

Die zentrale Steuerung des Systems erfolgt über Jupyter Notebooks, die interaktive Datenanalyse ermöglichen. Der Workflow gliedert sich in drei Hauptnotebooks:

- `loading_dictionaries.ipynb` für das Laden und die Erstanalyse beider Wörterbücher
- `evaluate.ipynb` für die Durchführung des Exact Word Matching
- `analye_exact_matches.ipynb` für die detaillierte Analyse der identifizierten Matches

Diese Orchestrierung gewährleistet, dass alle Zwischenergebnisse persistent gespeichert werden und bei Bedarf unabhängig voneinander nachvollzogen werden können.

### 2.1 Typischer Analyseworkflow

Ein vollständiger Analysedurchlauf folgt dieser Sequenz:

1. **loading_dictionaries.ipynb** öffnen und ausführen, welches beide Wörterbücher lädt, das Parsing durchführt und erste Statistiken sowie Visualisierungen zur Datenqualität generiert
2. **evaluate.ipynb** ausführen, das den Exact Word Matching-Algorithmus ausführt und die drei JSON-Ausgabedateien `schmidt_exact.json`, `natsagdorj_excat.json` und `exact_matches.json` generiert
3. **analye_exact_matches.ipynb** ausführen für eine Detailanalyse der identifizierten Matches, statistische Auswertungen sowie die Identifikation von Mustern und Anomalien in den Matching-Ergebnissen

Das Extraktionsmodul ist zweigeteilt: `dictionary_parser.py` behandelt das trilinguale mongolische Wörterbuch, während `eb_parser.py` auf das zweisprachige deutsche-mongolische Natsagdorj-Wörterbuch spezialisiert ist. Diese Trennung berücksichtigt die fundamental unterschiedlichen Strukturen und Anforderungen beider Quellen.

## 3. Verarbeitung des mongolisch-deutsch-russischen Wörterbuchs

Die Verarbeitung des historischen Wörterbuchs von 1835 beginnt mit dem Einlesen der OCR-gescannten Textdatei `bsb10691089.txt`, die aus der Bayerischen Staatsbibliothek stammt. Diese Datei enthält **32.479 Einträge**, die über **572 Seiten** verteilt sind und in einem komplexen, dreisprachigen Format vorliegen. Der Parser implementiert einen mehrstufigen Ansatz, der die besonderen Herausforderungen historischer OCR-Texte adressiert.

### 3.1 Phase 1: Seitenextraktion

In der ersten Verarbeitungsstufe erfolgt die Seitenextraktion mittels regulärer Ausdrücke, die nach dem charakteristischen Muster der Seitenmarkierungen suchen. Dabei werden die ersten 50 Seiten, die typischerweise Vorwort und Einleitungstext enthalten, systematisch übersprungen, um sich auf die eigentlichen lexikographischen Einträge zu fokussieren. Diese Filterung basiert auf der empirischen Beobachtung, dass historische Wörterbücher dieser Epoche üblicherweise umfangreiche Vorreden enthalten, die für die lexikographische Analyse nicht relevant sind. Die genaue Seitenzahl wurde in diesem Fall manuell festgelegt.

### 3.2 Phase 2: OCR-Fehlerkorrektur

Die zweite Stufe befasst sich mit der Korrektur typischer OCR-Fehler. Das `MultilineEntryHandler`-Modul implementiert Algorithmen zur Rekonstruktion von Einträgen, die durch Seitenumbrüche oder Zeilentrennungen artifiziert fragmentiert wurden. Dabei werden Bindestriche am Zeilenende erkannt und die entsprechenden Wortteile zusammengeführt. Zusätzlich werden OCR-Artefakte wie fälschlicherweise eingefügte Zeilennummerierungen mittels Musterabgleich identifiziert und entfernt.

### 3.3 Phase 3: Trilinguale Spracherkennung

Das Kernstück der Verarbeitung bildet die trilinguale Spracherkennung, implementiert in der `LanguageDetector`-Klasse. Diese nutzt Unicode-basierte Zeichenbereichsanalysen, um mongolische, russische und deutsche Textabschnitte zu identifizieren:

**Mongolische Schrifterkennung:**
- Unicode-Bereiche: `U+1800` bis `U+18AF` (Traditional Mongolian)
- Unicode-Bereiche: `U+11EE0` bis `U+11EFF` (Mongolian Supplement)

**Russische Texterkennung:**
- Modernes kyrillisches Alphabet
- Historische Zeichen: ѣ (Jat), ѳ (Fita), ѵ (Yzhitsa) der vorrevolutionären russischen Orthographie (bis 1918)

**Deutsche Texterkennung:**
- Charakteristische deutsche Artikel: der, die, das, ein, eine
- Typische Nominalendungen: -ung, -heit, -keit, -schaft
- Adjektivendungen: -lich, -bar

### 3.4 Metadaten-Extraktion

Der Parser extrahiert für jeden Eintrag nicht nur die trilingualen Textkomponenten, sondern erfasst auch umfangreiche Metadaten:

- Seitennummer innerhalb des Originaldokuments
- Fortlaufende Eintragsnummer zur eindeutigen Identifikation
- Spaltenposition auf der Seite
- Qualitätsbezogene Indikatoren

Das System berechnet für jeden Eintrag einen Vollständigkeitsindex, der angibt, ob alle drei Sprachen vorhanden sind, und erstellt eine Liste fehlender Sprachkomponenten für unvollständige Einträge.

### 3.5 Qualitätssicherung

Die `EntryValidator`-Klasse implementiert einen Qualitätssicherungsmechanismus, der potenzielle Probleme systematisch identifiziert:

- Erkennung von Sprachfehlklassifikationen (z.B. kyrillischer Text im deutschen Textfeld)
- Markierung sehr kurzer Einträge (< 3 Zeichen) als verdächtig
- Dokumentation aller identifizierten Anomalien für wissenschaftliche Bewertung

### 3.6 Statistische Auswertung

Von **32.479** verarbeiteten Einträgen:

| Sprache | Einträge | Abdeckung |
|---------|----------|-----------|
| Deutsch | 32.479 | 100,0% |
| Russisch | 14.086 | 43,4% |
| Mongolisch | 1.777 | 5,5% |

**Vollständigkeitsanalyse:**

- **1.265 Einträge (3,9%)**: Alle drei Sprachkomponenten
- **13.333 Einträge (41%)**: Zwei Sprachen (davon 12.821 Deutsch-Russisch)
- **17.881 Einträge (55%)**: Nur deutsche Komponente

## 4. Verarbeitung des Natsagdorj-Wörterbuchs

Das Natsagdorj-Wörterbuch stellt eine kontrastierende Datenquelle dar: ein zweisprachiges deutsch-mongolisches Wörterbuch mit **10.159 Einträgen**, das in einer strukturierteren Form vorliegt. Der spezialisierte `EBDictionaryParser` nutzt diese regulärere Struktur für eine effizientere Verarbeitung.

### 4.1 Strukturtypen

Die Einträge weisen drei distinkte Strukturtypen auf:

1. **Einfache Einträge (45%)**: Nur deutsches Lemma ohne Annotationen
   Beispiele: "Gedeihen", "Gedenken"

2. **Einträge mit grammatikalischer Information (47%)**:
   - `(r)` markiert maskuline Substantive
   - `(e)` steht für feminine oder Pluralformen
   - `(s)` indiziert neutrale Genera
   - `(sich)` kennzeichnet reflexive Verben

3. **Mehrzeilige Einträge (8%)**: Fortsetzungszeilen durch Kleinbuchstaben oder Präpositionen gekennzeichnet

> [!NOTE]
> Die statistischen Angaben in diesem Dokument werden nach Abschluss der OCR-Überarbeitung aktualisiert.

### 4.2 Parsing-Algorithmus

Der Parser implementiert einen zustandsbasierten Algorithmus, der zwischen Haupteinträgen und Fortsetzungszeilen unterscheidet. Grammatikalische Annotationen werden mittels regulärer Ausdrücke extrahiert und in separaten Datenfeldern gespeichert.

**Fortsetzungszeilen-Erkennung:**
- Zeilen mit Kleinbuchstaben am Anfang
- Zeilen mit Präpositionen: "über", "von", "zu"

### 4.3 Statistische Auswertung

**Grammatikalische Kategorien:**

| Kategorie | Anzahl |
|-----------|--------|
| Maskulin (r) | 1.673 |
| Feminin/Plural (e) | 1.666 |
| Neutral (s) | 806 |

**Durchschnittliche Wortlänge:** 8,9 Zeichen (Spannweite: 2-23 Zeichen)

## 5. Vergleichsalgorithmus und Cross-Dictionary Analysis

Das Herzstück der komparativen Analyse bildet die Funktion `find_exact_word_matches()` im Modul `processing/comparison.py`, die zwei Wörterbuch-DataFrames basierend auf ihren deutschen Bedeutungskomponenten systematisch abgleicht.

### 5.1 GermanTextProcessor

Der `GermanTextProcessor` implementiert linguistisch informierte Textverarbeitungsalgorithmen:

**Stoppwort-Filterung:**
- Artikel: der, die, das, ein, eine
- Konjunktionen: und, oder, sowie
- Präpositionen: von, zu, mit, bei
- Auxiliarverben: sein, haben, werden

**Morphologische Analyse (Suffixentfernung):**

| Wortart | Endungen |
|---------|----------|
| Verben | -en, -eln, -ern, -st, -t |
| Nomen | -ung, -heit, -keit, -schaft |
| Adjektive | -lich, -ig, -isch, -bar, -haft, -sam |

**Besonderheit:** Behandlung von Konsonantenverdoppelungen
```
"plätten" → "plätt" → (Doppel-t erkannt) → "plät"
```

### 5.2 Exact Word Matching Algorithmus

Der optimierte Vergleichsalgorithmus implementiert einen exakten Wortmengen-Vergleich:

1. Für jeden Eintrag aus Wörterbuch 1: Extrahierte Wortstämme als Menge dargestellt
2. Für jeden Eintrag aus Wörterbuch 2: Extrahierte Wortstämme als Menge dargestellt
3. Berechnung der Schnittmenge
4. Berechnung des **Overlap Coefficient**: Verhältnis Schnittmenge / kleinere Menge
5. **Schwellwert:** 0,7 (70% Überlappung) für positive Übereinstimmung

**Berechnete Ähnlichkeitsmetriken:**

Der aktuelle Implementierungsstand des Vergleichsalgorithmus beschränkt sich auf das Exact Word Matching, bei dem Wortmengen-Überlappungen mit einem Schwellwert von 0,7 als Matching-Kriterium verwendet werden. Die Funktion `calculate_word_similarity()` der `GermanTextProcessor`-Klasse berechnet zusätzliche Ähnlichkeitsmetriken wie Jaccard-Similarity und String-Similarity mittels SequenceMatcher, diese dienen jedoch ausschließlich als ergänzende Qualitätsindikatoren für bereits identifizierte Exact Matches und werden nicht zur Identifikation neuer Match-Kandidaten herangezogen.

### 5.3 Vergleichsergebnisse

> [Vergleichsergebnisse werden nach Überarbeitung des OCR nachgereicht]

## 6. Datenstrukturen und Persistierung

Das System definiert präzise Datenstrukturen mittels Python-Dataclasses:

**DictionaryEntry (mongolisches Wörterbuch):**
```python
@dataclass
class DictionaryEntry:
    mongolian: str
    german: str
    russian: str
    page_number: int
    entry_number: int
    column_position: int
    is_complete: bool
    missing_languages: List[str]
```

**EBDictionaryEntry (Natsagdorj-Wörterbuch):**
```python
@dataclass
class EBDictionaryEntry:
    german_word: str
    grammatical_info: str
    is_multiline: bool
    continuation_lines: List[str]
    entry_type: str
```

### 6.1 JSON-Persistierung

Die Persistierung erfolgt aktuell ausschließlich im JSON-Format, wobei drei Hauptdateien generiert werden:

- **schmidt_exact.json**: Schmidt-Wörterbuch mit Match-Status-Flag
- **natsagdorj_excat.json**: Natsagdorj-Wörterbuch mit Match-Status-Flag
- **exact_matches.json**: Vollständige Match-Mappings mit allen berechneten Metriken

Die hierarchische Struktur von JSON bildet verschachtelte Datenstrukturen wie Listen fehlender Sprachen oder Fortsetzungszeilen natürlich ab, und die Verwendung von Unicode-Escape-Sequenzen gewährleistet die korrekte Darstellung mongolischer und russischer Schriftzeichen über verschiedene Systemumgebungen hinweg.

Die Parser-Klassen `DictionaryParser` und `EBDictionaryParser` bieten zwar Methoden für CSV-Export mittels `save_to_csv()` und Textberichte mittels `generate_detailed_report()`, diese werden im aktuellen Workflow jedoch nicht aufgerufen, ebenso ist keine SQLite-Datenbankintegration implementiert.

## 7. Performanz-Optimierungen und Skalierbarkeit

Die Entwicklung des Systems durchlief mehrere Optimierungsiterationen, die die Verarbeitungszeit von ursprünglich über 15 Minuten auf unter 60 Sekunden reduzierten.

### 7.1 Hauptoptimierungen

**1. Pre-Processing:**
- Wortstammextraktion einmalig vor Vergleichsoperationen
- Speicherung in Hash-Maps mit O(1) Zugriffszeit
- Komplexitätsreduktion: O(n×m×k) → O(n+m)
- Beschleunigung: Faktor 5-10

**2. Fortschrittsanzeige:**
- Ausgabe nur in regelmäßigen Intervallen
- Reduzierung I/O-Overhead

## 8. Logging und Prozess-Dokumentation

Das Vergleichsmodul implementiert ein detailliertes Logging-System, das sowohl File-Logs als auch Console-Ausgaben generiert. Logs werden automatisch im `logs/`-Verzeichnis mit Zeitstempel abgelegt (Format: `comparison_YYYYMMDD_HHMMSS.log`) und dokumentieren den gesamten Matching-Prozess.

**Logging-Level:**
- **File-Handler (DEBUG)**: Alle technischen Details, Preprocessing-Statistiken, Fortschritt, Probleme
- **Console-Handler (INFO)**: Nutzerorientierte Statusmeldungen

Dieses mehrstufige Logging ermöglicht sowohl die interaktive Überwachung während der Ausführung als auch die nachträgliche Analyse des Verarbeitungsprozesses für wissenschaftliche Dokumentation und Fehlerdiagnose.

## 9. Fehlerbehandlung und Datenqualität

Das System implementiert mehrschichtige Mechanismen zur Identifikation und Behandlung problematischer Daten:

### 9.1 Validierungsebenen

**Ebene 1: Syntaktische Validierung**
- Prüfung auf nicht-leere Textkomponenten
- Verwerfung vollständig leerer Einträge

**Ebene 2: Semantische Validierung**
- Spracherkennung zur Identifikation von Fehlklassifikationen
- Markierung als Warnung, keine automatische Löschung

**Ebene 3: Heuristische Qualitätsindikatoren**
- Markierung sehr kurzer Einträge (< 3 Zeichen)
- Kategorisierung von Anomalien

**Ebene 4: Statistische Korpusanalyse**
- Erkennung extremer Abweichungen von erwarteten Verteilungen
- Identifikation systematischer Probleme

Alle identifizierten Qualitätsprobleme werden mit konkreten Beispielen dokumentiert (Eintragsnummer, Seitenzahl, betroffener Text, Problembeschreibung).

## 10. Anwendungsszenarien und wissenschaftlicher Nutzen

Das System adressiert mehrere Anwendungsdomänen in den digitalen Geisteswissenschaften:

### 10.1 Historische Lexikographie
- Quantitative Analyse der Abdeckung und Struktur historischer Wörterbücher
- Systematische Untersuchung von Wortschätzen und Vollständigkeit
- Identifikation lexikographischer Lücken

### 10.2 Vergleichende Sprachwissenschaft
- Empirische Daten über lexikalische Überlappung zwischen Sprachpaaren
- Identifikation konsistenter Übersetzungsäquivalente
- Analyse von Diskrepanzen

### 10.3 Digitalisierung kulturellen Erbes
- Best Practices für Transformation historischer Textdokumente
- Methodologie: Spracherkennung, OCR-Fehlerkorrektur, Qualitätssicherung
- Übertragbarkeit auf andere historische Textkorpora

### 10.4 Lexikographische Infrastrukturen

Die generierten Datenbestände haben Potenzial für die Integration in umfassendere lexikographische Infrastrukturen. Die JSON-Formate sind kompatibel mit modernen Wörterbuch-APIs und können in webbasierte lexikographische Informationssysteme integriert werden.

## 11. Technische Implementierung und Abhängigkeiten

Das System ist in Python 3.12+ implementiert und nutzt externe wissenschaftliche Bibliotheken für Datenanalyse und Visualisierung. Für DataFrame-Operationen und numerische Berechnungen werden pandas und numpy eingesetzt, während matplotlib und seaborn statistische Visualisierungen ermöglichen. Die interaktive Notebook-Umgebung basiert auf jupyter und ipykernel, Excel-Kompatibilität wird durch openpyxl gewährleistet. Die Parser-Module `dictionary_parser.py` und `eb_parser.py` sowie das Comparison-Modul nutzen ausschließlich Python-Standardbibliotheken wie `re` für reguläre Ausdrücke, `json` und `csv` für Datenserialisierung sowie `dataclasses` zur strukturierten Datenrepräsentation, während die Analyse-Notebooks auf das wissenschaftliche Python-Ökosystem aufbauen.

Die Architektur vermeidet bewusst schwere maschinelles Lernen-Frameworks wie TensorFlow oder PyTorch, da regelbasierte Ansätze für die vorliegenden Strukturerkennungsaufgaben ausreichend sind und die Reproduzierbarkeit sowie Interpretierbarkeit erhöhen. Die Verzicht auf externe NLP-Bibliotheken wie spaCy oder NLTK reduziert die Komplexität der Deployment-Umgebung und Versionskonflikte.

## 12. Limitationen und zukünftige Erweiterungen

Das System weist mehrere Limitationen auf, die Ansatzpunkte für zukünftige Verbesserungen bieten:

### 12.1 OCR-Qualität
- Niedrige Erkennungsrate mongolischer Schriftzeichen (5,5%)
- Fundamentale Herausforderungen bei vertikalen Schriftsystemen
- **Lösungsansatz**: Spezialisierte OCR-Engines, maschinelles Lernen für Zeichenerkennung

### 12.2 Sprachklassifikation
- Heuristische Regeln generalisieren nicht auf beliebige Texte
- **Lösungsansatz**: Integration trainierter Sprachklassifikatoren

### 12.3 Morphologische Analyse
- Beschränkung auf Suffixentfernung
- Keine Behandlung von Präfixen, Infixen oder unregelmäßigen Formen
- **Lösungsansatz**: Fortgeschrittenere Stemming-Algorithmen oder Lemmatisierung

### 12.4 Semantische Ebene
- Vergleichsalgorithmus operiert ausschließlich lexikalisch
- Ignoriert Synonymie, Hyperonymie, Polysemie
- **Lösungsansatz**: Wortembeddings, lexikalische Datenbanken (WordNet)

### 12.5 Performance
- **Lösungsansatz**: Parallelisierung mittels Multiprocessing

### 12.6 Benutzeroberfläche
Die Benutzeroberfläche erfolgt über Jupyter Notebooks, was grundlegende Python-Kenntnisse erfordert. Eine webbasierte graphische Benutzeroberfläche könnte die Zugänglichkeit für nicht-technische Wissenschaftler weiter erhöhen. Die Integration zusätzlicher Visualisierungswerkzeugen für die statistische Analyse – Histogramme der Wortlängenverteilungen, Heatmaps der Sprachabdeckung über Seiten hinweg, Netzwerkgraphen der lexikalischen Überlappungen – könnte explorative Datenanalyse erleichtern.

## 13. Reproduzierbarkeit und wissenschaftliche Dokumentation

Die wissenschaftliche Reproduzierbarkeit wird durch mehrere Mechanismen gewährleistet:

1. **Deterministische Algorithmen**: Alle verwendeten Algorithmen sind deterministisch und regelbasiert, wodurch identische Eingaben konsistent zu identischen Ergebnissen führen

2. **Vollständige Logs**: Die vollständigen Logs im `logs/`-Verzeichnis dokumentieren jeden Verarbeitungsschritt chronologisch mit Zeitstempeln, Zwischenergebnissen und identifizierten Problemen

3. **Metadaten-Dokumentation**: Die Ausgabe-JSON-Dateien enthalten sämtliche Metadaten inklusive:
   - Confidence Scores
   - Verwendete Metriken (`overlap_ratio`, `jaccard_similarity`, `string_similarity`)
   - Gemeinsame Wortmengen
   - Jedes Match ist vollständig nachvollziehbar

4. **Versionskontrolle**: Die `requirements.txt` spezifiziert exakte Versionsnummern aller externen Abhängigkeiten zur Vermeidung von Versionsinkompatibilitäten

5. **Modulare Ausführbarkeit**: Der modulare Code ist dokumentiert und kann unabhängig von den Notebooks durch direkten Import der Parser- und Comparison-Module ausgeführt werden, was automatisierte Batch-Verarbeitung oder Integration in andere Workflows ermöglicht

Diese Dokumentationsebenen sichern die langfristige Nachvollziehbarkeit und ermöglichen die kritische Überprüfung der Ergebnisse durch Dritte.

## 14. Fazit und Bedeutung

Das Mongolian Dictionary Parser & Analyzer-System demonstriert, wie spezialisierte softwaretechnische Lösungen komplexe geisteswissenschaftliche Forschungsfragen operationalisieren können. Durch die Transformation historischer, unstrukturierter lexikographischer Ressourcen in maschinenlesbare, qualitätsvalidierte Datenbestände ermöglicht das System quantitative Analysen, die mit manuellen Methoden impraktikabel wären. Die systematische Verarbeitung von über 40.000 Wörterbucheinträgen, die präzise trilinguale Spracherkennung, die umfassende Qualitätsbewertung und der optimierte Cross-Dictionary-Vergleich stellen methodische Beiträge zur digitalen Lexikographie dar, die über das spezifische Anwendungsszenario hinaus Relevanz besitzen.

---

[^1]: Der Text wurde über aus dem Digitalisat des Wörterbuchs an der BSB München unter https://mdz-nbn-resolving.de/urn:nbn:de:bvb:12-bsb10691089-1 mittels von der BSB München angebotenen OCR-Pipeline (XY) am 12.07.2025 erstellt.
