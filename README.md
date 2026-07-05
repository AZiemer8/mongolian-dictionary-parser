# Mongolian Dictionary Parser and Analyzer

A Digital Humanities tool for parsing and comparing historical Mongolian dictionaries.

## Overview

This project provides automated processing and comparative analysis of two historical dictionaries:

- **Schmidt Dictionary (1835)**: A Mongolian-German-Russian dictionary published in St. Petersburg by I. J. Schmidt. Contains 32,479 OCR-scanned entries.
- **Haenisch/Natsagdorj Register (1927)**: A German-Mongolian dictionary with 10,159 entries.

## Features

- **OCR Text Processing**: Handles fragmented entries, line breaks, and historical orthography
- **Multi-Script Language Detection**: Identifies Mongolian (Traditional script), Russian (including pre-reform characters), and German text via Unicode analysis
- **Cross-Dictionary Comparison**: Matches entries between dictionaries based on German meaning components using word stem extraction and overlap analysis
- **Quality Assessment**: Flags potential OCR errors and misclassifications

## Installation

```bash
# Clone the repository
git clone https://github.com/YOUR_USERNAME/mongolian-dictionary-parser.git
cd mongolian-dictionary-parser

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

## Usage

Run the analysis workflow using Jupyter notebooks in order:

```bash
# 1. Parse both dictionaries
jupyter notebook loading_dictionaries.ipynb

# 2. Run the matching algorithm
jupyter notebook evaluate.ipynb

# 3. Analyze results
jupyter notebook analyse_exact_matches.ipynb
```

## Project Structure

```
.
├── processing/
│   ├── comparison.py              # Cross-dictionary comparison engine
│   └── parser/
│       ├── dictionary_parser.py   # Schmidt dictionary parser
│       └── eb_parser.py           # Natsagdorj dictionary parser
├── dictionaries/                  # Source dictionary files (not included)
├── loading_dictionaries.ipynb     # Phase 1: Parse dictionaries
├── evaluate.ipynb                 # Phase 2: Run matching
├── analyse_exact_matches.ipynb    # Phase 3: Analyze results
└── requirements.txt
```

## Preliminary Results

- **81.75%** of Schmidt entries (26,553 of 32,479) have matches in the Natsagdorj register
- **86.00%** of Natsagdorj entries (8,737 of 10,159) have matches in the Schmidt dictionary
- **98.20%** of matches achieve perfect overlap (100% word stem agreement)

## Requirements

- Python 3.8+
- pandas, numpy, matplotlib, seaborn
- jupyter, openpyxl

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Citation

If you use this tool in your research, please cite:

```
Mongolian Dictionary Parser and Analyzer (2026)
https://github.com/YOUR_USERNAME/mongolian-dictionary-parser
```

## Contact

For questions or collaboration inquiries, please open an issue on GitHub.
