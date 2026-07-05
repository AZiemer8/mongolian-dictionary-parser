#!/usr/bin/env python3
"""
Dictionary Parser for Mongolian-German-Russian Dictionary (1835)
Converts the historical dictionary into structured format for comparison.
"""

import re
import json
import csv
from typing import List, Optional
from dataclasses import dataclass, asdict, field
import pandas as pd


@dataclass
class DictionaryEntry:
    """Enhanced structure for a dictionary entry"""
    mongolian: str = ""
    german: str = ""
    russian: str = ""
    page_number: Optional[int] = None
    entry_number: Optional[int] = None
    column_position: Optional[int] = None
    is_complete: bool = False
    missing_languages: List[str] = field(default_factory=list)


class LanguageDetector:
    """Enhanced language detection with correct Unicode ranges"""
    
    def detect_mongolian(self, text: str) -> bool:
        """Detect Mongolian text using correct Unicode ranges"""
        # Traditional Mongolian and Mongolian Supplement
        mongolian_script = r'[\u1800-\u18AF\u11EE0-\u11EFF]'
        return bool(re.search(mongolian_script, text))
    
    def detect_russian(self, text: str) -> bool:
        """Detect Russian/Cyrillic text including historical characters"""
        # Cyrillic including old Russian letters like ѣѳѵ
        cyrillic_script = r'[а-яёѣѳѵ\u0400-\u04FF\u0500-\u052F]'
        return bool(re.search(cyrillic_script, text, re.IGNORECASE))
    
    def detect_german(self, text: str) -> bool:
        """Detect German text with improved patterns"""
        # German articles and common patterns
        german_articles = r'\b(der|die|das|ein|eine|einen|einem|einer)\b'
        german_endings = r'\w+(ung|heit|keit|schaft|lich|bar)\b'
        latin_script = r'[a-zA-ZäöüßÄÖÜ]'
        
        if re.search(german_articles, text, re.IGNORECASE):
            return True
        if re.search(german_endings, text, re.IGNORECASE):
            return True
        # Only consider Latin script German if it's not Russian
        return bool(re.search(latin_script, text)) and not self.detect_russian(text)


class MultilineEntryHandler:
    """Handle multiline dictionary entries"""
    
    def merge_broken_entries(self, lines: List[str]) -> List[str]:
        """Merge lines that are broken across multiple lines"""
        merged = []
        current_line = ""
        
        for line in lines:
            clean_line = re.sub(r'^\s*\d+→', '', line).strip()
            
            if not clean_line:
                if current_line:
                    merged.append(current_line)
                    current_line = ""
                continue
            
            # Check if previous line ended with hyphen (continuation)
            if current_line and (current_line.endswith('-') or current_line.endswith('—')):
                # Remove hyphen and continue
                current_line = current_line.rstrip('-—') + clean_line
            else:
                if current_line:
                    merged.append(current_line)
                current_line = clean_line
        
        if current_line:
            merged.append(current_line)
        
        return merged
    
    def detect_continuation(self, line: str) -> bool:
        """Detect if line is continuation of previous entry"""
        return line.strip().endswith(('-', '—'))


class EntryValidator:
    """Validate and assess quality of dictionary entries"""
    
    def __init__(self):
        self.language_detector = LanguageDetector()
    
    def validate_entry_completeness(self, entry: DictionaryEntry) -> bool:
        """Check if entry has all three languages"""
        return bool(entry.mongolian and entry.german and entry.russian)
    
    def detect_missing_languages(self, entry: DictionaryEntry) -> List[str]:
        """Identify missing languages in an entry"""
        missing = []
        if not entry.mongolian.strip():
            missing.append("mongolian")
        if not entry.german.strip():
            missing.append("german")
        if not entry.russian.strip():
            missing.append("russian")
        return missing
    
    def flag_suspicious_entries(self, entry: DictionaryEntry) -> List[str]:
        """Flag potentially problematic entries"""
        warnings = []
        
        # Check for language misclassification
        if entry.german and self.language_detector.detect_russian(entry.german):
            warnings.append("German field contains Cyrillic text")
        if entry.russian and self.language_detector.detect_german(entry.russian):
            warnings.append("Russian field contains Latin text")
        
        # Check for very short entries
        if entry.german and len(entry.german.strip()) < 3:
            warnings.append("Very short German entry")
        
        return warnings


class DictionaryParser:
    """Enhanced parser for the Mongolian-German-Russian dictionary"""
    
    def __init__(self, filename: str):
        self.filename = filename
        self.entries: List[DictionaryEntry] = []
        self.language_detector = LanguageDetector()
        self.multiline_handler = MultilineEntryHandler()
        self.validator = EntryValidator()
        
    def parse_file(self) -> List[DictionaryEntry]:
        """Parse the dictionary file and extract entries and returns Dataframe with entries"""
        with open(self.filename, 'r', encoding='utf-8') as file:
            content = file.read()
        
        # Split into pages using the page markers
        page_pattern = r'----- (\d+) / \d+ -----'
        pages = re.split(page_pattern, content)
        
        entry_counter = 0
        
        for i in range(1, len(pages), 2):
            if i + 1 < len(pages):
                page_num = int(pages[i])
                page_content = pages[i + 1]
                
                # Skip header pages (usually first ~50 pages contain preface)
                if page_num < 50:
                    continue
                
                entries_on_page = self._extract_entries_from_page(page_content, page_num)
                for entry in entries_on_page:
                    entry_counter += 1
                    entry.entry_number = entry_counter
                    self.entries.append(entry)

        self.entry_df = pd.DataFrame([
            {
                'mongolian': e.mongolian,
                'german': e.german,
                'russian': e.russian,
                'page_number': e.page_number,
                'entry_number': e.entry_number,
                'is_complete': e.is_complete,
                'missing_languages': ','.join(e.missing_languages) if e.missing_languages else ''
            }
            for e in self.entries
        ])        
        return self.entry_df
    
    def _extract_entries_from_page(self, page_content: str, page_num: int) -> List[DictionaryEntry]:
        """Extract dictionary entries from a single page with enhanced processing"""
        entries = []
        lines = page_content.strip().split('\n')
        
        # First, merge broken multiline entries
        merged_lines = self.multiline_handler.merge_broken_entries(lines)
        
        current_entry = DictionaryEntry(page_number=page_num)
        
        for line in merged_lines:
            if not line or line.startswith('-----'):
                continue
            
            # Detect language of current line
            if self.language_detector.detect_german(line):
                # Save previous entry if it exists
                if current_entry.german or current_entry.russian or current_entry.mongolian:
                    self._finalize_entry(current_entry, entries)
                
                # Start new entry
                current_entry = DictionaryEntry(
                    german=line.strip(),
                    page_number=page_num
                )
            
            elif self.language_detector.detect_russian(line):
                current_entry.russian = line.strip()
            
            elif self.language_detector.detect_mongolian(line):
                current_entry.mongolian = line.strip()
        
        # Don't forget the last entry on the page
        if current_entry.german or current_entry.russian or current_entry.mongolian:
            self._finalize_entry(current_entry, entries)
        
        return entries
    
    def _finalize_entry(self, entry: DictionaryEntry, entries: List[DictionaryEntry]):
        """Finalize and validate an entry before adding to collection"""
        # Validate completeness
        entry.is_complete = self.validator.validate_entry_completeness(entry)
        entry.missing_languages = self.validator.detect_missing_languages(entry)
        
        # Only add entries that have at least German translation
        if entry.german.strip():
            entries.append(entry)
    
    def get_comprehensive_statistics(self) -> dict:
        """Get comprehensive parsing statistics with detailed language breakdown"""
        total = len(self.entries)
        
        # Language presence statistics
        has_mongolian = sum(1 for e in self.entries if e.mongolian.strip())
        has_german = sum(1 for e in self.entries if e.german.strip())
        has_russian = sum(1 for e in self.entries if e.russian.strip())
        
        # Completeness statistics
        complete_all_three = sum(1 for e in self.entries if e.is_complete)
        
        # Partial completeness (combinations of 2 languages)
        german_russian_only = sum(1 for e in self.entries 
                                 if e.german.strip() and e.russian.strip() and not e.mongolian.strip())
        mongolian_german_only = sum(1 for e in self.entries 
                                   if e.mongolian.strip() and e.german.strip() and not e.russian.strip())
        mongolian_russian_only = sum(1 for e in self.entries 
                                    if e.mongolian.strip() and e.russian.strip() and not e.german.strip())
        
        # Single language entries
        german_only = sum(1 for e in self.entries 
                         if e.german.strip() and not e.russian.strip() and not e.mongolian.strip())
        russian_only = sum(1 for e in self.entries 
                          if e.russian.strip() and not e.german.strip() and not e.mongolian.strip())
        mongolian_only = sum(1 for e in self.entries 
                            if e.mongolian.strip() and not e.german.strip() and not e.russian.strip())
        
        # Quality metrics
        missing_stats = {}
        suspicious_entries = 0
        
        for entry in self.entries:
            for lang in entry.missing_languages:
                missing_stats[lang] = missing_stats.get(lang, 0) + 1
            
            # Count suspicious entries
            warnings = self.validator.flag_suspicious_entries(entry)
            if warnings:
                suspicious_entries += 1
        
        # Page distribution
        page_stats = {}
        for entry in self.entries:
            if entry.page_number:
                page_stats[entry.page_number] = page_stats.get(entry.page_number, 0) + 1
        
        # Language detection accuracy metrics
        potential_misclassifications = 0
        for entry in self.entries:
            if entry.german and self.language_detector.detect_russian(entry.german):
                potential_misclassifications += 1
            if entry.russian and self.language_detector.detect_german(entry.russian):
                potential_misclassifications += 1
        
        return {
            'overview': {
                'total_entries': total,
                'complete_entries_all_three': complete_all_three,
                'completeness_rate_all_three': complete_all_three / total if total > 0 else 0,
                'potential_misclassifications': potential_misclassifications,
                'suspicious_entries': suspicious_entries
            },
            'language_presence': {
                'has_mongolian': has_mongolian,
                'has_german': has_german,
                'has_russian': has_russian,
                'mongolian_coverage': has_mongolian / total if total > 0 else 0,
                'german_coverage': has_german / total if total > 0 else 0,
                'russian_coverage': has_russian / total if total > 0 else 0
            },
            'completeness_breakdown': {
                'all_three_languages': complete_all_three,
                'two_languages': {
                    'german_russian_only': german_russian_only,
                    'mongolian_german_only': mongolian_german_only,
                    'mongolian_russian_only': mongolian_russian_only,
                    'total_two_languages': german_russian_only + mongolian_german_only + mongolian_russian_only
                },
                'single_language': {
                    'german_only': german_only,
                    'russian_only': russian_only,
                    'mongolian_only': mongolian_only,
                    'total_single_language': german_only + russian_only + mongolian_only
                }
            },
            'missing_languages': missing_stats,
            'page_distribution': {
                'pages_with_entries': len(page_stats),
                'entries_per_page': page_stats,
                'avg_entries_per_page': sum(page_stats.values()) / len(page_stats) if page_stats else 0,
                'max_entries_per_page': max(page_stats.values()) if page_stats else 0,
                'min_entries_per_page': min(page_stats.values()) if page_stats else 0
            }
        }
    
    def generate_detailed_report(self, output_file: str = 'parsing_analysis_report.txt'):
        """Generate a comprehensive analysis report"""
        stats = self.get_comprehensive_statistics()
        
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write("MONGOLIAN DICTIONARY PARSING ANALYSIS REPORT\n")
            f.write("=" * 60 + "\n\n")
            
            # Overview
            f.write("OVERVIEW\n")
            f.write("-" * 20 + "\n")
            f.write(f"Total entries processed: {stats['overview']['total_entries']}\n")
            f.write(f"Complete entries (all 3 languages): {stats['overview']['complete_entries_all_three']}\n")
            f.write(f"Overall completeness rate: {stats['overview']['completeness_rate_all_three']:.1%}\n")
            f.write(f"Potential misclassifications: {stats['overview']['potential_misclassifications']}\n")
            f.write(f"Suspicious entries flagged: {stats['overview']['suspicious_entries']}\n\n")
            
            # Language coverage
            f.write("LANGUAGE COVERAGE ANALYSIS\n")
            f.write("-" * 30 + "\n")
            f.write(f"Mongolian text found: {stats['language_presence']['has_mongolian']} entries ({stats['language_presence']['mongolian_coverage']:.1%})\n")
            f.write(f"German text found: {stats['language_presence']['has_german']} entries ({stats['language_presence']['german_coverage']:.1%})\n")
            f.write(f"Russian text found: {stats['language_presence']['has_russian']} entries ({stats['language_presence']['russian_coverage']:.1%})\n\n")
            
            # Completeness breakdown
            f.write("COMPLETENESS BREAKDOWN\n")
            f.write("-" * 25 + "\n")
            f.write(f"Complete entries (3 languages): {stats['completeness_breakdown']['all_three_languages']}\n")
            f.write("\nPartial entries (2 languages):\n")
            f.write(f"  German + Russian only: {stats['completeness_breakdown']['two_languages']['german_russian_only']}\n")
            f.write(f"  Mongolian + German only: {stats['completeness_breakdown']['two_languages']['mongolian_german_only']}\n")
            f.write(f"  Mongolian + Russian only: {stats['completeness_breakdown']['two_languages']['mongolian_russian_only']}\n")
            f.write(f"  Total (2 languages): {stats['completeness_breakdown']['two_languages']['total_two_languages']}\n")
            f.write("\nIncomplete entries (1 language):\n")
            f.write(f"  German only: {stats['completeness_breakdown']['single_language']['german_only']}\n")
            f.write(f"  Russian only: {stats['completeness_breakdown']['single_language']['russian_only']}\n")
            f.write(f"  Mongolian only: {stats['completeness_breakdown']['single_language']['mongolian_only']}\n")
            f.write(f"  Total (1 language): {stats['completeness_breakdown']['single_language']['total_single_language']}\n\n")
            
            # Missing languages
            if stats['missing_languages']:
                f.write("MISSING LANGUAGES FREQUENCY\n")
                f.write("-" * 30 + "\n")
                for lang, count in sorted(stats['missing_languages'].items(), key=lambda x: x[1], reverse=True):
                    percentage = count / stats['overview']['total_entries'] * 100
                    f.write(f"Missing {lang}: {count} entries ({percentage:.1f}%)\n")
                f.write("\n")
            
            # Page distribution
            f.write("PAGE DISTRIBUTION ANALYSIS\n")
            f.write("-" * 28 + "\n")
            f.write(f"Pages with entries: {stats['page_distribution']['pages_with_entries']}\n")
            f.write(f"Average entries per page: {stats['page_distribution']['avg_entries_per_page']:.1f}\n")
            f.write(f"Maximum entries per page: {stats['page_distribution']['max_entries_per_page']}\n")
            f.write(f"Minimum entries per page: {stats['page_distribution']['min_entries_per_page']}\n\n")
            
            # Sample problematic entries
            f.write("SAMPLE PROBLEMATIC ENTRIES\n")
            f.write("-" * 30 + "\n")
            
            problem_count = 0
            for i, entry in enumerate(self.entries):
                if problem_count >= 10:  # Limit to 10 examples
                    break
                    
                warnings = self.validator.flag_suspicious_entries(entry)
                if warnings:
                    f.write(f"Entry {i+1} (Page {entry.page_number}):\n")
                    f.write(f"  German: {entry.german[:100]}{'...' if len(entry.german) > 100 else ''}\n")
                    f.write(f"  Russian: {entry.russian[:100]}{'...' if len(entry.russian) > 100 else ''}\n")
                    f.write(f"  Issues: {', '.join(warnings)}\n")
                    f.write(f"  Missing: {', '.join(entry.missing_languages) if entry.missing_languages else 'None'}\n\n")
                    problem_count += 1
        
        return output_file
    
    def save_to_json(self, output_file: str):
        """Save entries to JSON format"""
        data = [asdict(entry) for entry in self.entries]
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    
    def save_to_csv(self, output_file: str):
        """Save entries to CSV format with enhanced metadata"""
        with open(output_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow([
                'Entry_Number', 'Mongolian', 'German', 'Russian', 'Page',
                'Is_Complete', 'Missing_Languages', 'Column_Position'
            ])
            
            for entry in self.entries:
                writer.writerow([
                    entry.entry_number,
                    entry.mongolian,
                    entry.german,
                    entry.russian,
                    entry.page_number,
                    entry.is_complete,
                    ';'.join(entry.missing_languages) if entry.missing_languages else '',
                    entry.column_position
                ])
    
    def get_german_meanings(self) -> List[str]:
        """Extract just the German meanings for comparison"""
        return [entry.german for entry in self.entries if entry.german]
    
    def search_by_german(self, search_term: str) -> List[DictionaryEntry]:
        """Search entries by German meaning"""
        results = []
        for entry in self.entries:
            if search_term.lower() in entry.german.lower():
                results.append(entry)
        return results


def main():
    """Enhanced main function with comprehensive analysis"""
    import sys
    from pathlib import Path
    
    # Get the dictionary file path relative to project root
    project_root = Path(__file__).parent.parent.parent
    dictionary_file = project_root / "dictionaries" / "bsb10691089.txt"
    
    parser = DictionaryParser(str(dictionary_file))
    
    print("Parsing dictionary with enhanced language detection...")
    entries = parser.parse_file()
    
    # Get comprehensive statistics
    stats = parser.get_comprehensive_statistics()
    
    print(f"\n{'='*60}")
    print("COMPREHENSIVE PARSING ANALYSIS")
    print(f"{'='*60}")
    
    # Overview
    print(f"\nOVERVIEW:")
    print(f"Total entries: {stats['overview']['total_entries']}")
    print(f"Complete entries (all 3 languages): {stats['overview']['complete_entries_all_three']}")
    print(f"Overall completeness rate: {stats['overview']['completeness_rate_all_three']:.1%}")
    print(f"Potential misclassifications: {stats['overview']['potential_misclassifications']}")
    print(f"Suspicious entries: {stats['overview']['suspicious_entries']}")
    
    # Language coverage
    print(f"\nLANGUAGE COVERAGE:")
    print(f"Mongolian text found: {stats['language_presence']['has_mongolian']} entries ({stats['language_presence']['mongolian_coverage']:.1%})")
    print(f"German text found: {stats['language_presence']['has_german']} entries ({stats['language_presence']['german_coverage']:.1%})")
    print(f"Russian text found: {stats['language_presence']['has_russian']} entries ({stats['language_presence']['russian_coverage']:.1%})")
    
    # Detailed breakdown
    print(f"\nCOMPLETENESS BREAKDOWN:")
    print(f"Complete (3 languages): {stats['completeness_breakdown']['all_three_languages']}")
    print(f"Partial (2 languages): {stats['completeness_breakdown']['two_languages']['total_two_languages']}")
    print(f"  ├─ German + Russian: {stats['completeness_breakdown']['two_languages']['german_russian_only']}")
    print(f"  ├─ Mongolian + German: {stats['completeness_breakdown']['two_languages']['mongolian_german_only']}")
    print(f"  └─ Mongolian + Russian: {stats['completeness_breakdown']['two_languages']['mongolian_russian_only']}")
    print(f"Incomplete (1 language): {stats['completeness_breakdown']['single_language']['total_single_language']}")
    print(f"  ├─ German only: {stats['completeness_breakdown']['single_language']['german_only']}")
    print(f"  ├─ Russian only: {stats['completeness_breakdown']['single_language']['russian_only']}")
    print(f"  └─ Mongolian only: {stats['completeness_breakdown']['single_language']['mongolian_only']}")
    
    # Missing languages frequency
    if stats['missing_languages']:
        print(f"\nMISSING LANGUAGES (most to least frequent):")
        for lang, count in sorted(stats['missing_languages'].items(), key=lambda x: x[1], reverse=True):
            percentage = count / stats['overview']['total_entries'] * 100
            print(f"  {lang.capitalize()}: {count} entries ({percentage:.1f}%)")
    
    # Page distribution
    print(f"\nPAGE DISTRIBUTION:")
    print(f"Pages with entries: {stats['page_distribution']['pages_with_entries']}")
    print(f"Average entries per page: {stats['page_distribution']['avg_entries_per_page']:.1f}")
    print(f"Range: {stats['page_distribution']['min_entries_per_page']}-{stats['page_distribution']['max_entries_per_page']} entries per page")
    
    # Save files with output directory
    output_dir = project_root / "output"
    output_dir.mkdir(exist_ok=True)
    
    parser.save_to_json(str(output_dir / 'mongolian_dictionary.json'))
    parser.save_to_csv(str(output_dir / 'mongolian_dictionary.csv'))
    report_file = parser.generate_detailed_report(str(output_dir / 'parsing_analysis_report.txt'))
    
    print(f"\nFILES GENERATED:")
    print(f"├─ mongolian_dictionary.json (structured data)")
    print(f"├─ mongolian_dictionary.csv (spreadsheet format)")
    print(f"└─ {report_file} (detailed analysis)")
    
    # Show sample entries by category
    print(f"\nSAMPLE ENTRIES BY CATEGORY:")
    
    # Complete entries
    complete_entries = [e for e in entries if e.is_complete]
    if complete_entries:
        print(f"\n1. COMPLETE ENTRIES (showing 3 of {len(complete_entries)}):")
        for i, entry in enumerate(complete_entries[:3]):
            print(f"   {i+1}. German: {entry.german[:60]}{'...' if len(entry.german) > 60 else ''}")
            print(f"      Russian: {entry.russian[:60]}{'...' if len(entry.russian) > 60 else ''}")
            print(f"      Mongolian: {entry.mongolian[:40]}{'...' if len(entry.mongolian) > 40 else '[present]' if entry.mongolian else ''}")
            print(f"      Page: {entry.page_number}")
    
    # German+Russian only
    german_russian = [e for e in entries if e.german.strip() and e.russian.strip() and not e.mongolian.strip()]
    if german_russian:
        print(f"\n2. GERMAN+RUSSIAN ONLY (showing 2 of {len(german_russian)}):")
        for i, entry in enumerate(german_russian[:2]):
            print(f"   {i+1}. German: {entry.german[:60]}{'...' if len(entry.german) > 60 else ''}")
            print(f"      Russian: {entry.russian[:60]}{'...' if len(entry.russian) > 60 else ''}")
            print(f"      Page: {entry.page_number}")
    
    # German only
    german_only = [e for e in entries if e.german.strip() and not e.russian.strip() and not e.mongolian.strip()]
    if german_only:
        print(f"\n3. GERMAN ONLY (showing 2 of {len(german_only)}):")
        for i, entry in enumerate(german_only[:2]):
            print(f"   {i+1}. German: {entry.german[:80]}{'...' if len(entry.german) > 80 else ''}")
            print(f"      Page: {entry.page_number}")
    
    print(f"\n{'='*60}")
    print(f"Analysis complete. See {report_file} for full details.")


if __name__ == "__main__":
    main()