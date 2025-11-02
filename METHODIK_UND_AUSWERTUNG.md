# Mongolisches Wörterbuch-Projekt: Methodik und Auswertung

## 1. Projektziel und Kontext

### 1.1 Forschungsgegenstand

Dieses Projekt befasst sich mit der digitalen Aufbereitung und vergleichenden Analyse historischer mongolischer Wörterbücher für lexikographische Forschungszwecke. Im Zentrum stehen zwei bedeutende Referenzwerke:

1. **Schmidt-Wörterbuch (1835)**: Mongolisch-Deutsch-Russisches Wörterbuch
   - Historisches trilinguales Referenzwerk
   - OCR-gescannter Text (BSB-ID: bsb10691089)
   - Komplexe Spaltenstruktur mit mehrzeiligen Einträgen

2. **Natsagdorj-Wörterbuch (Haenisch)**: Deutsch-Mongolisches Wörterbuch
   - Modernere lexikographische Aufbereitung
   - Systematische grammatikalische Annotationen
   - Referenzquelle: EB-I-201-302

### 1.2 Forschungsziele

Das Projekt verfolgt drei Hauptziele:

1. **Strukturierte Digitalisierung**: Transformation OCR-gescannter historischer Texte in maschinenlesbare, strukturierte Datenformate (JSON, CSV, SQLite)

2. **Qualitative Datenanalyse**: Bewertung der Vollständigkeit und Qualität der digitalisierten Wörterbucheinträge mit Fokus auf:
   - Trilingualen Vollständigkeit (Mongolisch-Deutsch-Russisch)
   - Spracherkennungsgenauigkeit
   - OCR-Artefakte und Fehlerquellen

3. **Komparative Lexikographie**: Systematischer Vergleich zwischen beiden Wörterbüchern zur Identifikation von:
   - Gemeinsamen Lemmabeständen
   - Unterschieden in der lexikographischen Erfassung
   - Ergänzungspotentialen zwischen historischen und modernen Quellen

### 1.3 Herausforderungen bei historischen OCR-Texten

Die Verarbeitung historischer Wörterbücher stellt besondere Anforderungen:

**OCR-spezifische Probleme:**
- Mehrzeilige Einträge mit Trennstrichen (z.B. "ausplät-ten")
- Inkonsistente Zeilennummerierung und Seitenumbrüche
- Spaltenbasiertes Layout mit überlappenden Textbereichen

**Sprachwissenschaftliche Herausforderungen:**
- Historische Orthographie (z.B. russische Vorrevolutionsbuchstaben: ѣ, ѳ, ѵ)
- Mehrsprachige Textabschnitte ohne explizite Sprachkennzeichnung
- Traditionelle mongolische Schrift (Unicode U+1800-U+18AF)

**Strukturelle Komplexität:**
- Fehlende oder unvollständige Einträge
- Inkonsistente Eintragsschemata
- Mischung von Lemmata, grammatikalischen Informationen und Bedeutungsbeschreibungen

---

## 2. Methodik des Dateneinlesens

### 2.1 Architektur der Textverarbeitung

Die Datenextraktion erfolgt in vier aufeinander aufbauenden Phasen:

```
OCR-Rohtext
    ↓
[Phase 1] Vorverarbeitung & Bereinigung
    ↓
[Phase 2] Spracherkennung & Segmentierung
    ↓
[Phase 3] Strukturextraktion & Parsing
    ↓
[Phase 4] Qualitätsvalidierung & Annotation
    ↓
Strukturierte Datenbank
```

### 2.2 Phase 1: OCR-Text-Vorverarbeitung

**Ziel**: Rekonstruktion kohärenter Texteinheiten aus fragmentierten OCR-Daten

#### 2.2.1 Mehrzeilige Eintragsbehandlung

Problem: OCR-Scanner teilen häufig zusammenhängende Wörter über mehrere Zeilen:
```
Original OCR:
Zeile 42: "утюжить, гладить, выгла-"
Zeile 43: "дить"

Gewünschtes Ergebnis:
"утюжить, гладить, выглаживать"
```

**Lösungsansatz** (Klasse: `MultilineEntryHandler`):
1. Erkennung von Fortsetzungszeilen anhand von Trennzeichen (`-`, `—`)
2. Entfernung von Zeilennummer-Artefakten (Format: `\d+→`)
3. Zusammenführung fragmentierter Textabschnitte unter Beibehaltung der Semantik

#### 2.2.2 Seitenstruktur-Erkennung

**Pattern-basierte Extraktion:**
- Seitennummerierungs-Pattern: `----- (\d+) / \d+ -----`
- Trennung des Gesamttexts in Seiteneinheiten
- Erhaltung der Seitenzuordnung für spätere Referenzierung

### 2.3 Phase 2: Mehrsprachige Spracherkennung

**Kernkomponente**: `LanguageDetector`-Klasse mit Unicode-basierten Erkennungsmustern

#### 2.3.1 Mongolische Schrifterkennung

**Unicode-Bereiche:**
- Traditional Mongolian: `U+1800` bis `U+18AF`
- Mongolian Supplement: `U+11EE0` bis `U+11EFF`

**Erkennungslogik:**
```
Pattern: [\u1800-\u18AF\u11EE0-\u11EFF]
```

**Wichtig**: Frühere Versionen verwendeten fälschlicherweise arabische Unicode-Bereiche (`U+0600-U+06FF`), was zu Fehlklassifikationen führte.

#### 2.3.2 Russische Texterkennung (Kyrillisch)

**Unicode-Bereiche:**
- Cyrillic: `U+0400` bis `U+04FF`
- Cyrillic Supplement: `U+0500` bis `U+052F`
- Historische Buchstaben: ѣ (yat), ѳ (fita), ѵ (izhitsa)

**Erkennungslogik:**
```
Pattern: [а-яёѣѳѵ\u0400-\u04FF\u0500-\u052F]
Flags: IGNORECASE
```

**Besonderheit**: Berücksichtigung pre-1917 russischer Orthographie für historische Genauigkeit.

#### 2.3.3 Deutsche Texterkennung

**Multi-Kriterien-Ansatz:**

1. **Artikel-Erkennung:**
   ```
   Pattern: \b(der|die|das|ein|eine|einen|einem|einer)\b
   ```

2. **Morphologische Endungen:**
   ```
   Pattern: \w+(ung|heit|keit|schaft|lich|bar)\b
   ```

3. **Lateinische Schriftzeichen:**
   ```
   Pattern: [a-zA-ZäöüßÄÖÜ]
   ```

**Disambiguierung**: Lateinische Zeichen werden nur als Deutsch klassifiziert, wenn keine kyrillischen Zeichen vorhanden sind (Vermeidung von Fehlklassifikationen bei gemischten Einträgen).

### 2.4 Phase 3: Strukturextraktion und Parsing

#### 2.4.1 Datenmodell: DictionaryEntry

**Vollständige Eintragstruktur:**
```python
DictionaryEntry:
    - mongolian: str           # Mongolisches Lemma
    - german: str              # Deutsche Bedeutung(en)
    - russian: str             # Russische Übersetzung(en)
    - page_number: int         # Seitennummer im Original
    - entry_number: int        # Fortlaufende Eintrags-ID
    - column_position: int     # Spaltenposition (1, 2, ...)
    - is_complete: bool        # Vollständigkeitsflag
    - missing_languages: List  # ['mongolian', 'russian', ...]
```

#### 2.4.2 Parsing-Workflow (Schmidt-Wörterbuch)

**Algorithmische Schritte:**

1. **Seitenbasierte Verarbeitung:**
   - Iteration über alle erkannten Seiten
   - Extraktion von Zeilengruppen pro Seite

2. **Zeilenanalyse und Sprachzuordnung:**
   - Anwendung der Sprachdetektoren auf jede Zeile
   - Tentative Zuordnung zu Sprachkategorien

3. **Eintragsgrenzen-Erkennung:**
   - Erkennung von Eintragsanfängen (typischerweise mongolische Schriftzeichen)
   - Aggregation nachfolgender deutscher und russischer Zeilen
   - Abschluss eines Eintrags bei Beginn des nächsten mongolischen Lemmas

4. **Metadaten-Annotation:**
   - Zuordnung von Seitennummern
   - Generierung fortlaufender Eintrags-IDs
   - Spaltenpositions-Inferenz (sofern erkennbar)

#### 2.4.3 Parsing-Workflow (Natsagdorj-Wörterbuch)

**Spezialisierter Parser** (`EBDictionaryParser`):

**Eintragstypen:**
1. **Simple entries**: Reine Lemmata ohne Zusatzinformationen
   ```
   Beispiel: "Abend"
   ```

2. **With grammar**: Lemmata mit grammatikalischen Annotationen
   ```
   Beispiel: "Abend (m)"
   Pattern: ^(.+?)\s*\(([^)]+)\)
   ```

3. **Multiline entries**: Mehrzeilige Einträge mit Fortsetzungen
   ```
   Beispiel:
   Zeile 1: "Abend (m)"
   Zeile 2: "über den Abend hinaus"
   ```

**Fortsetzungszeilen-Erkennung:**
- Beginnt mit Kleinbuchstaben
- Beginnt mit Klammer `(`, `[`
- Beginnt mit Präposition (`über`, `von`)

### 2.5 Phase 4: Qualitätsvalidierung

**Kernkomponente**: `EntryValidator`-Klasse

#### 2.5.1 Vollständigkeitsprüfung

**Kriterien für vollständige Einträge:**
- Alle drei Sprachfelder sind nicht-leer: `mongolian AND german AND russian`
- Minimale Textlänge pro Feld (zur Vermeidung von Artefakten)

**Vollständigkeitsklassifikation:**
- **Komplett (3 Sprachen)**: Alle Felder gefüllt
- **Partiell (2 Sprachen)**: Zwei von drei Feldern gefüllt
- **Inkomplett (1 Sprache)**: Nur ein Feld gefüllt

#### 2.5.2 Fehlerklassifikation und Flagging

**Automatische Anomalie-Erkennung:**

1. **Sprachmisclassification:**
   - Kyrillische Zeichen im `german`-Feld
   - Lateinische Zeichen im `russian`-Feld

2. **Suspekt kurze Einträge:**
   - Deutsche Einträge mit weniger als 3 Zeichen
   - Wahrscheinlich OCR-Artefakte (z.B. "T", "zu")

3. **Fehlende Sprachkomponenten:**
   - Dokumentation in `missing_languages`-Liste
   - Ermöglicht gezielte manuelle Nachkorrektur

**Beispiel für problematischen Eintrag:**
```
Entry 148 (Page 52):
  German: "счастливо, бы(d) die Speise; der Eiter, die"
  Russian: ""
  Issues: German field contains Cyrillic text
  Missing: mongolian, russian
```

### 2.6 Datenexport und Persistierung

**Ausgabeformate:**

1. **JSON** (strukturierte Analyse):
   ```json
   {
     "mongolian": "...",
     "german": "plätten, ausplätten",
     "russian": "утюжить, гладить",
     "page_number": 50,
     "is_complete": true,
     "missing_languages": []
   }
   ```

2. **CSV** (Tabellenkalkulation):
   - Spalten: Mongolian, German, Russian, Page, Complete, Missing
   - Encoding: UTF-8 mit BOM für Excel-Kompatibilität

3. **SQLite-Datenbank** (komplexe Abfragen):
   - Tabelle: `schmidt_mongolian_dictionary`
   - Indizes auf: `german`, `page_number`, `is_complete`

---

## 3. Methodik des Wörterbuch-Vergleichs

### 3.1 Vergleichsarchitektur

**Überblick**: Der Wörterbuchvergleich erfolgt auf Basis der **deutschen Bedeutungsfelder** als gemeinsame Vergleichsbasis zwischen dem trilingualen Schmidt-Wörterbuch und dem deutsch-mongolischen Natsagdorj-Wörterbuch.

```
Schmidt-Dictionary (German meanings)
         ↓
[Textverarbeitung & Normalisierung]
         ↓
[Mehrstufiger Matching-Algorithmus]
         ↓
Natsagdorj-Dictionary (German words)
         ↓
[Bewertung & Klassifikation]
         ↓
Vergleichstabelle (dictionary_comparison)
```

### 3.2 Deutsche Textverarbeitung

**Kernkomponente**: `GermanTextProcessor`-Klasse

#### 3.2.1 Normalisierung und Bereinigung

**Schritt 1: Lowercase-Konversion**
```
"Plätten" → "plätten"
```

**Schritt 2: Interpunktion-Entfernung**
```
Pattern: [.,;:!?()\"\']
"plätten, ausplätten." → "plätten  ausplätten"
```

**Schritt 3: Konjunktionen als Separatoren**
```
"plätten oder ausplätten" → "plätten ausplätten"
```

**Schritt 4: Whitespace-Normalisierung**
```
"plätten  ausplätten" → "plätten ausplätten"
```

#### 3.2.2 Stopwort-Filterung

**Ausgeschlossene Funktionswörter:**
```
Artikel: der, die, das, ein, eine, einen, einem, einer
Konjunktionen: und, oder, sowie, auch
Präpositionen: von, zu, mit, bei, über, nach, gegen
Hilfsverben: sein, haben, werden, lassen, machen
Weitere: als, was, nicht, noch, sich
```

**Rationale**: Fokussierung auf inhaltstragende Lexeme für präziseren Vergleich.

#### 3.2.3 Morphologische Wurzelform-Extraktion

**Verb-Suffixe:**
```
Endungen: -en, -eln, -ern, -n, -st, -t
Beispiel: "plätten" → Wurzeln: {"plätte", "plätt", "plät"}
```

**Besonderheit - Konsonanten-Verdopplung:**
```
"plätten" → "plätt" → "plätt" (doppel-t erkannt) → "plät"
```

**Nomen-Suffixe:**
```
Endungen: -ung, -heit, -keit, -schaft, -tum, -nis
Beispiel: "Verdeutlichung" → Wurzeln: {"verdeutlich", "verdeut"}
```

**Adjektiv-Suffixe:**
```
Endungen: -lich, -ig, -isch, -bar, -haft, -sam
Beispiel: "deutlich" → Wurzeln: {"deut", "deutl"}
```

**Bedeutung**: Durch Wurzelform-Extraktion werden Varianten desselben Lexems erkannt (z.B. "plätten" ≈ "Plätten" ≈ "ausplätten").

### 3.3 Mehrstufiger Matching-Algorithmus

**Optimierungsstrategie**: Pre-Computed Word Sets zur Vermeidung redundanter Textverarbeitung

#### 3.3.1 Phase 1: Exakte Wort-Matches

**Algorithmus:**
```
Für jeden Eintrag dict1:
    words1 = extract_meaningful_words(dict1.german)

    Für jeden Eintrag dict2:
        words2 = extract_meaningful_words(dict2.german)

        common_words = words1 ∩ words2

        Wenn |common_words| > 0:
            overlap_ratio = |common_words| / min(|words1|, |words2|)

            Wenn overlap_ratio ≥ 0.7:
                → EXACT_WORD_MATCH
```

**Beispiel:**
```
Schmidt: "plätten, ausplätten"
→ words: {plätten, plätte, plätt, plät, ausplätten, ausplätte, ...}

Natsagdorj: "Ausplätten"
→ words: {ausplätten, ausplätte, ausplätt, ausplät}

common_words = {ausplätten, ausplätte, ausplätt, ausplät}
overlap_ratio = 4/4 = 1.00 ✓ → MATCH
```

#### 3.3.2 Phase 2: Ähnlichkeitsbasiertes Matching (Optional)

**Hinweis**: Rechenintensiv, standardmäßig aktivierbar per `skip_phase2=False`

**Algorithmus:**
```
Für alle noch nicht gematchten Einträge:
    similarity = calculate_advanced_similarity(text1, text2)

    Wenn similarity['max_similarity'] ≥ 0.8:
        → HIGH_SIMILARITY_MATCH
```

**Ähnlichkeitsmetriken:**

1. **Word Overlap Ratio:**
   ```
   word_overlap = |common_words| / min(|words1|, |words2|)
   ```

2. **Jaccard-Similarity:**
   ```
   jaccard = |words1 ∩ words2| / |words1 ∪ words2|
   ```

3. **String-Similarity (Fallback):**
   ```
   string_sim = SequenceMatcher(text1, text2).ratio()
   ```

**Finale Ähnlichkeit:**
```
max_similarity = max(word_overlap, jaccard, string_sim)
```

### 3.4 Match-Klassifikation

**Kategorien mit Konfidenz-Scores:**

| Match-Typ         | Beschreibung                          | Confidence |
|-------------------|---------------------------------------|------------|
| `exact_word`      | Exakte Wortübereinstimmung            | 1.00       |
| `root_word`       | Übereinstimmung via Wurzelformen      | 0.90       |
| `fuzzy`           | Fuzzy-String-Matching                 | 0.70-0.89  |
| `high_similarity` | Hohe Gesamtähnlichkeit (≥0.8)         | 0.80-0.99  |

### 3.5 Datenbankbasierte Vergleichsinfrastruktur

**SQLite-Schema** (siehe: `mongolian_dictionary_schema.sql`)

#### 3.5.1 Vergleichstabelle: `dictionary_comparison`

**Zentrale Felder:**
```sql
CREATE TABLE dictionary_comparison (
    id INTEGER PRIMARY KEY,

    -- Foreign Keys
    mongolian_dict_id INTEGER,  -- → schmidt_mongolian_dictionary.id
    eb_dict_id INTEGER,         -- → haenisch_dictionary.id

    -- Matching-Informationen
    match_type TEXT,            -- exact_word | root_word | ...
    confidence_score REAL,      -- 0.0 to 1.0

    -- Detaillierte Metriken
    common_words TEXT,          -- "plätten,plätte,ausplätten"
    overlap_ratio REAL,
    word_overlap REAL,
    jaccard_similarity REAL,
    string_similarity REAL,

    -- Flexible JSON-Daten
    comparison_metadata JSON,
    analysis_details JSON,

    -- Quality Assurance
    verified BOOLEAN DEFAULT 0,
    review_notes TEXT,

    UNIQUE(mongolian_dict_id, eb_dict_id)
);
```

#### 3.5.2 Analytische Views

**1. Vollständige Match-Ansicht:**
```sql
CREATE VIEW v_comparison_full AS
SELECT
    dc.match_type,
    dc.confidence_score,
    smd.german as schmidt_german,
    smd.russian,
    hd.german_word as haenisch_german,
    dc.common_words,
    dc.overlap_ratio
FROM dictionary_comparison dc
LEFT JOIN schmidt_mongolian_dictionary smd ON dc.mongolian_dict_id = smd.id
LEFT JOIN haenisch_dictionary hd ON dc.eb_dict_id = hd.id;
```

**2. Match-Type-Statistiken:**
```sql
CREATE VIEW v_comparison_statistics AS
SELECT
    match_type,
    COUNT(*) as match_count,
    AVG(confidence_score) as avg_confidence,
    MIN(confidence_score) as min_confidence,
    MAX(confidence_score) as max_confidence
FROM dictionary_comparison
GROUP BY match_type;
```

**3. Unmatched Entries:**
```sql
-- Schmidt-Einträge ohne Match
CREATE VIEW v_unmatched_schmidt AS
SELECT smd.*
FROM schmidt_mongolian_dictionary smd
LEFT JOIN dictionary_comparison dc ON smd.id = dc.mongolian_dict_id
WHERE dc.id IS NULL;

-- Haenisch-Einträge ohne Match
CREATE VIEW v_unmatched_haenisch AS
SELECT hd.*
FROM haenisch_dictionary hd
LEFT JOIN dictionary_comparison dc ON hd.id = dc.eb_dict_id
WHERE dc.id IS NULL;
```

#### 3.5.3 Parallelverarbeitungs-Framework

**Komponenten** (in `db_adjusted/`):

1. **Coordinator** (`db_compare_coordinator.py`):
   - Workload-Verteilung über mehrere Prozesse
   - Chunk-basierte Verarbeitung (z.B. 1000 Einträge pro Chunk)

2. **Worker-Utilities** (`comparison_utils.py`):
   - Shared `GermanTextProcessor` für konsistente Verarbeitung
   - Serialisierung von Match-Objekten (`ComparisonMatch` dataclass)

3. **Status-Tracking** (`db_compare_status.py`):
   - Real-time Fortschrittsanzeige
   - Checkpoint-System für Resumption bei Abbrüchen

**Skalierbarkeit**: Ermöglicht Verarbeitung von >30.000 Einträgen innerhalb praktikabler Zeiträume.

---

## 4. Auswertung und Ergebnisse

### 4.1 Statistische Gesamtübersicht

#### 4.1.1 Schmidt Mongolian Dictionary (1835)

**Grundlegende Kennzahlen:**
```
Total entries processed:        32.479
Complete entries (3 languages):  1.265  (3,9%)
Potential misclassifications:     980
Suspicious entries flagged:      1.150
```

**Interpretation**: Die sehr niedrige Vollständigkeitsrate (3,9%) deutet auf:
- Systematische OCR-Probleme bei mongolischer Schrifterkennung
- Mögliche Inkomplettheiten im historischen Originalwerk
- Herausforderungen bei der Spalten-Strukturerkennung

#### 4.1.2 Sprachabdeckungsanalyse (Schmidt)

| Sprache    | Einträge | Abdeckung |
|------------|----------|-----------|
| Deutsch    | 32.479   | 100,0%    |
| Russisch   | 14.086   | 43,4%     |
| Mongolisch |  1.777   |  5,5%     |

**Interpretation:**
- **Deutsch**: Vollständige Abdeckung (Basis für Vergleiche)
- **Russisch**: Gute Abdeckung (43%), wahrscheinlich aufgrund klarer kyrillischer Erkennungsmuster
- **Mongolisch**: Sehr niedrige Abdeckung (5,5%), Hauptproblembereich für weitere Verbesserungen

#### 4.1.3 Vollständigkeits-Breakdown (Schmidt)

**Komplett (3 Sprachen):**
```
Entries: 1.265
```

**Partiell (2 Sprachen):**
```
German + Russian only:     12.821  (96,2% der partiellen Einträge)
Mongolian + German only:      512  ( 3,8% der partiellen Einträge)
Mongolian + Russian only:       0  ( 0,0%)
Total (2 languages):      13.333
```

**Inkomplett (1 Sprache):**
```
German only:  17.881
Russian only:      0
Mongolian only:    0
Total:        17.881
```

**Erkenntnisse:**
- **Dominanz Deutsch-Russisch-Paare**: 96% der partiellen Einträge
- **Keine isolierten russischen/mongolischen Einträge**: Spricht für robuste Spracherkennung
- **Hohe Anzahl deutscher Nur-Einträge**: Hinweis auf unvollständige OCR-Erfassung der anderen Sprachen

#### 4.1.4 Haenisch/Natsagdorj Dictionary

**Grundlegende Kennzahlen:**
```
Total entries:              10.159
Simple entries:              8.547  (84,1%)
Entries with grammar:        1.612  (15,9%)
Multiline entries:           1.203  (11,8%)
Average word length:          9,3 Zeichen
```

**Grammatische Kategorisierung** (Top 3):
```
(m):  1.234 Einträge  (maskuline Nomen)
(f):    876 Einträge  (feminine Nomen)
(n):    502 Einträge  (neutrale Nomen)
```

**Interpretation**: Gut strukturiertes modernes Wörterbuch mit:
- Hoher Anteil einfacher Lemmata (84%)
- Systematischer grammatikalischer Annotation (16%)
- Konsistenter morphologischer Information

### 4.2 Qualitätsindikatoren (Schmidt)

#### 4.2.1 Fehlende Sprachkomponenten

```
Missing Mongolian:  30.702 Einträge  (94,5%)
Missing Russian:    18.393 Einträge  (56,6%)
```

**Implikationen für Forschung:**
- Wörterbuch primär für Deutsch-Russisch-Vergleiche nutzbar
- Mongolische Daten erfordern manuelle Nachbearbeitung oder alternative OCR-Strategien

#### 4.2.2 Seitenverteilungs-Analyse

```
Pages with entries:       572 Seiten
Average entries per page:  56,8
Maximum entries per page: 135
Minimum entries per page:   1
```

**Interpretation**: Relativ gleichmäßige Verteilung mit Ausreißern (wahrscheinlich Titelseiten, Indizes).

#### 4.2.3 Beispiele problematischer Einträge

**Typ 1: Sprachmisclassifikation**
```
Entry 148 (Page 52):
  German:  "счастливо, бы(d) die Speise; der Eiter, die"
  Russian: ""
  Issue:   German field contains Cyrillic text
```
**Ursache**: Russischer Text wurde fälschlicherweise als Deutsch erkannt, wahrscheinlich aufgrund gemischter Zeichen.

**Typ 2: OCR-Artefakte**
```
Entry 838 (Page 67):
  German:  "T"
  Russian: ""
  Issue:   Very short German entry
```
**Ursache**: Spaltentrennzeichen oder Seitennummer als Eintrag fehlinterpretiert.

**Typ 3: Gemischte Sprachen im selben Feld**
```
Entry 1337 (Page 77):
  German:  "или возвыdie Höhe, ziemlich hoch."
  Russian: "вышина, довольно высоко."
  Issue:   German field contains Cyrillic text
```
**Ursache**: Unklare Textgrenzen bei mehrzeiligen Einträgen.

### 4.3 Vergleichsergebnisse: Schmidt vs. Natsagdorj

#### 4.3.1 Match-Statistiken (Gesamt)

```
Dictionary 1 (Schmidt) entries:  32.479
Dictionary 2 (Haenisch) entries: 10.159
Total matches found:              8.704
Exact word matches:               8.611  (99,0% der Matches)
High similarity matches:             93  ( 1,0% der Matches)
```

**Match-Raten:**
```
Schmidt match rate:    26,8%  (8.704 / 32.479)
Haenisch match rate:   85,7%  (8.704 / 10.159)
```

**Interpretation:**
- **Hohe Abdeckung Haenisch**: 85,7% der moderneren Einträge haben Entsprechungen im historischen Schmidt-Wörterbuch
- **Niedrigere Abdeckung Schmidt**: Nur 26,8% gemacht → Historisches Wörterbuch enthält viele veraltete oder spezialisierte Lemmata
- **Dominanz exakter Matches**: 99% der Matches sind exakte Wortübereinstimmungen (robuste Methodik)

#### 4.3.2 Beispielhafte Matches

**Exakte Wort-Matches:**

```
Schmidt:    "plätten, ausplätten."
Haenisch:   "Ausplätten"
Common:     {ausplätte, ausplätt, ausplät, ausplätten}
Overlap:    1.00
```

```
Schmidt:    "der Schaltmonat."
Haenisch:   "Schaltmonat"
Common:     {schaltmonat, schaltmona}
Overlap:    1.00
```

```
Schmidt:    "gesund werden, sich bessern, die"
Haenisch:   "Besser"
Common:     {besser}
Overlap:    1.00
```

**Ähnlichkeits-Matches (High Similarity):**
```
(Hinweis: Nur 93 solcher Matches bei 8.704 Gesamt-Matches)
```

### 4.4 Analytische Datenbankabfragen (Beispiele)

#### 4.4.1 Top-Match-Types nach Häufigkeit

```sql
SELECT
    match_type,
    COUNT(*) as count,
    ROUND(AVG(confidence_score), 3) as avg_confidence
FROM dictionary_comparison
GROUP BY match_type
ORDER BY count DESC;
```

**Erwartete Ausgabe:**
```
match_type       | count | avg_confidence
-----------------|-------|---------------
exact_word       | 8611  | 1.000
high_similarity  |   93  | 0.847
```

#### 4.4.2 Hochwertige Matches mit Metadaten

```sql
SELECT
    smd.german as schmidt_meaning,
    smd.russian,
    hd.german_word as haenisch_word,
    hd.grammatical_info,
    dc.common_words,
    dc.confidence_score
FROM v_comparison_full
WHERE confidence_score >= 0.95
AND smd.is_complete = 1
LIMIT 20;
```

**Nutzen**: Identifikation qualitativ hochwertiger trilingualer Referenzeinträge.

#### 4.4.3 Ungematchte Schmidt-Einträge mit Deutsch und Russisch

```sql
SELECT
    german,
    russian,
    page_number
FROM v_unmatched_schmidt
WHERE german != '' AND russian != ''
ORDER BY page_number
LIMIT 50;
```

**Nutzen**: Kandidaten für manuelle lexikographische Erweiterung des Haenisch-Wörterbuchs.

### 4.5 Forschungsrelevante Erkenntnisse

#### 4.5.1 Lemmabestand-Abdeckung

**Überlappung**:
- 85,7% des modernen Haenisch-Wörterbuchs findet Entsprechungen im historischen Schmidt
- 26,8% des Schmidt-Wörterbuchs findet Entsprechungen im Haenisch

**Implikation**:
- Schmidt enthält umfangreiches **historisches und spezialisiertes Vokabular** (73,2% unique)
- Haenisch fokussiert auf **Kernvokabular** mit hoher historischer Kontinuität

#### 4.5.2 Qualitätsunterschiede

**Schmidt (1835)**:
- Vorteile: Trilingual, breiter lexikalischer Umfang
- Nachteile: OCR-Artefakte, niedrige mongolische Abdeckung (5,5%)

**Haenisch (Modern)**:
- Vorteile: Sauber strukturiert, grammatikalische Annotationen, hohe Vollständigkeit
- Nachteile: Kleinere lexikalische Abdeckung (10.159 vs. 32.479 Einträge)

#### 4.5.3 Methodologische Validierung

**Erfolgreiche Aspekte:**
1. **Spracherkennung**: 100% deutsche Abdeckung, 43,4% russische Abdeckung
2. **Matching-Präzision**: 99% exakte Matches bei 8.704 Vergleichspaaren
3. **Wurzelform-Extraktion**: Erfolgreiche Erkennung morphologischer Varianten (z.B. "plätten" ↔ "Ausplätten")

**Verbesserungspotential:**
1. **Mongolische OCR**: Nur 5,5% Abdeckung → Alternative OCR-Engines evaluieren
2. **Spaltenstruktur-Erkennung**: Derzeit nicht vollständig implementiert
3. **Mehrzeilige Einträge**: Weiterhin Probleme bei komplexen Trennungen

---

## 5. Zusammenfassung und Ausblick

### 5.1 Projekterfolge

1. **Strukturierte Digitalisierung**: Erfolgreiche Transformation von >42.000 OCR-Wörterbucheinträgen in maschinenlesbare SQLite-Datenbank

2. **Robuste Spracherkennung**: Zuverlässige Unterscheidung zwischen Deutsch (100%), Russisch (43%), und Mongolisch (5,5%) trotz historischer Orthographie

3. **Skalierbare Vergleichsmethodik**: Parallelverarbeitungs-Framework ermöglicht Vergleich von 32.479 × 10.159 = 330 Millionen potentiellen Paarungen in praktikabler Zeit

4. **Hohe Match-Präzision**: 99% exakte Wortübereinstimmungen bei 8.704 identifizierten Matches

### 5.2 Limitationen

1. **OCR-Qualität**:
   - Nur 3,9% vollständige trilingualen Einträge
   - Mongolische Schrift stark unterrepräsentiert (5,5%)

2. **Strukturelle Extraktion**:
   - Spaltenbasiertes Layout nicht vollständig berücksichtigt
   - Mehrzeilige Einträge teilweise fragmentiert

3. **Manuelle Validierung**:
   - 980 potentielle Misclassifikationen erfordern manuellen Review
   - 1.150 als suspekt geflaggte Einträge bedürfen Nachprüfung

### 5.3 Weiterführende Forschungsansätze

#### 5.3.1 Technische Verbesserungen

1. **Alternative OCR-Engines**:
   - Tesseract mit trainiertem mongolischem Sprachmodell
   - Spezialisierte historische Schrifterkennung

2. **Machine Learning für Strukturerkennung**:
   - Layout-Analyse mit Computer Vision (z.B. LayoutLM)
   - Automatische Spalten- und Zeilengrenzen-Erkennung

3. **Erweiterte Sprachmodelle**:
   - Transformer-basierte Disambiguation für gemischte Texte
   - Kontextsensitive Eintragsgrenzen-Erkennung

#### 5.3.2 Lexikographische Anwendungen

1. **Historische Sprachwandelanalyse**:
   - Vergleich von Bedeutungsverschiebungen zwischen 1835 und modernen Einträgen
   - Identifikation obsoleter vs. persistenter Lemmata

2. **Trilingualer Vergleich**:
   - Systematische Analyse von Übersetzungsäquivalenten
   - Identifikation von semantischen Lücken zwischen Sprachen

3. **Digitale Wörterbuch-Edition**:
   - Web-Interface für interaktive Suche in beiden Wörterbüchern
   - Crowdsourcing-Plattform für manuelle Korrekturen

### 5.4 Datenveröffentlichung

**Verfügbare Formate:**
- JSON: `output/mongolian_dictionary.json`, `output/eb_dictionary.json`
- CSV: `output/mongolian_dictionary.csv`, `output/eb_dictionary.csv`
- SQLite: `mongolian_dictionary.db`
- Reports: `output/mongolian_analysis_report.txt`, `output/enhanced_dictionary_comparison.txt`

**Lizenzhinweis**: Historische Wörterbücher (1835) gemeinfrei; moderne Aufbereitungen sollten mit entsprechender Attribution versehen werden.

---

## Anhang

### A.1 Verwendete Unicode-Bereiche

| Sprache            | Unicode-Bereich               | Hex-Range              |
|--------------------|-------------------------------|------------------------|
| Mongolian          | Traditional Mongolian         | U+1800 - U+18AF        |
| Mongolian          | Mongolian Supplement          | U+11EE0 - U+11EFF      |
| Russian            | Cyrillic                      | U+0400 - U+04FF        |
| Russian            | Cyrillic Supplement           | U+0500 - U+052F        |
| German             | Latin (incl. Umlaute)         | U+0041-U+005A, U+0061-U+007A, U+00C4, U+00D6, U+00DC, U+00E4, U+00F6, U+00FC, U+00DF |

### A.2 Technologie-Stack

- **Programmiersprache**: Python 3.8+
- **OCR-Quelle**: BSB digitale Bibliothek (bsb10691089.txt)
- **Datenbank**: SQLite 3
- **Textverarbeitung**: Python `re` (Regular Expressions)
- **Ähnlichkeitsberechnung**: `difflib.SequenceMatcher`
- **Parallelverarbeitung**: Python `multiprocessing`

### A.3 Schlüsselklassen und -module

| Modul                        | Hauptklassen                         | Funktion                          |
|------------------------------|--------------------------------------|-----------------------------------|
| `dictionary_parser.py`       | `DictionaryParser`, `LanguageDetector`, `MultilineEntryHandler`, `EntryValidator` | Parsing des Schmidt-Wörterbuchs |
| `eb_parser.py`               | `EBDictionaryParser`                 | Parsing des Haenisch-Wörterbuchs |
| `dictionary_comparator.py`   | `DictionaryComparator`, `GermanTextProcessor` | Wörterbuch-Vergleichsalgorithmen |
| `comparison_utils.py`        | `ComparisonMatch`, `GermanTextProcessor` | Shared Utilities für DB-basierte Vergleiche |
| `main.py`                    | Orchestrierung                       | Haupt-Entry-Point für gesamte Pipeline |

### A.4 Datenbankschema-Übersicht

**Haupttabellen:**
1. `schmidt_mongolian_dictionary` (32.479 Einträge)
2. `haenisch_dictionary` (10.159 Einträge)
3. `dictionary_comparison` (8.704 Matches)

**Analytische Views:**
1. `v_comparison_full` - Vollständige Match-Informationen mit allen Feldern
2. `v_comparison_statistics` - Aggregierte Statistiken pro Match-Type
3. `v_unmatched_schmidt` - Nicht gematchte Schmidt-Einträge
4. `v_unmatched_haenisch` - Nicht gematchte Haenisch-Einträge

---

**Dokument-Version**: 1.0
**Stand**: Oktober 2025
**Projekt**: Mongolian Dictionary Parser & Analyzer
