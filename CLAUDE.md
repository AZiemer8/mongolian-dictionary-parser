# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Digital humanities project for parsing and comparing historical Mongolian-German-Russian dictionaries:
- **Schmidt Dictionary (1835)**: 32,479 OCR-scanned entries from a trilingual dictionary
- **Natsagdorj Dictionary**: 10,159 entries from a modern German-Mongolian dictionary
- Goal: Find correspondences between historical and modern dictionary entries via German text matching

## Development Commands

```bash
# Install dependencies
pip install -r requirements.txt

# Run the analysis workflow (execute notebooks in order)
jupyter notebook loading_dictionaries.ipynb  # Phase 1: Parse dictionaries
jupyter notebook evaluate.ipynb              # Phase 2: Run matching algorithm
jupyter notebook analyse_exact_matches.ipynb # Phase 3: Analyze results

# Generate visualizations
python3 generate_schmidt_visualizations.py
python3 generate_natsagdorj_visualizations.py
```

## Architecture

### Processing Pipeline

```
OCR Text → Page Extraction → Error Correction → Language Detection → Parsing → Validation → Matching
```

### Core Modules

**processing/parser/dictionary_parser.py** - Schmidt dictionary (1835) parser
- `LanguageDetector`: Unicode-based identification of Mongolian, Russian, German
- `MultilineEntryHandler`: Recovers entries split across OCR lines
- `EntryValidator`: Quality assurance and anomaly detection
- `DictionaryParser`: Main orchestration, outputs `DictionaryEntry` dataclass

**processing/parser/eb_parser.py** - Natsagdorj dictionary parser
- `EBDictionaryParser`: Parses structured modern dictionary format
- Extracts grammatical info and classifies entry types
- Outputs `EBDictionaryEntry` dataclass

**processing/comparison.py** - Dictionary comparison engine
- `GermanTextProcessor`: Text normalization, stopword filtering, root extraction
- `find_exact_word_matches()`: Core matching algorithm with configurable threshold (default 0.7)
- Calculates overlap_ratio, jaccard_similarity, string_similarity metrics

### Language Detection

- **Mongolian**: Unicode U+1800-U+18AF (Traditional), U+11EE0-U+11EFF (Supplement)
- **Russian**: Cyrillic U+0400-U+04FF, U+0500-U+052F, plus historical chars (ѣ, ѳ, ѵ)
- **German**: Article patterns, morphological endings, Latin script

### Data Structures

```python
@dataclass
class DictionaryEntry:
    mongolian: str
    german: str
    russian: str
    page_number: int
    entry_number: int
    is_complete: bool
    missing_languages: List[str]

@dataclass
class EBDictionaryEntry:
    german_word: str
    grammatical_info: str
    line_number: int
    is_multiline: bool
    entry_type: str  # "simple", "with_grammar", "multiline"
    continuation_lines: List[str]
```

## Key Implementation Details

- UTF-8 encoding is critical throughout (historical Russian uses pre-reform characters)
- Matching threshold of 0.7 (70% word overlap) yields 8,704 matches
- Schmidt dictionary has low Mongolian OCR coverage (5.5%) due to script complexity
- Logs are written to `logs/` directory with timestamps
- Output files (JSON, XLSX) are gitignored

## Documentation

- **METHODIK_UND_AUSWERTUNG.md**: Comprehensive methodology and analysis results (German)
- **Dokumentation_Vergleichstool_Entwurf.md**: System design and architecture (German)
