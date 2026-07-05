#!/usr/bin/env python3
"""
EB-I-201-302 Dictionary Parser
Specialized parser for the EB-I-201-302 German dictionary text file.
"""

import re
import json
import csv
from typing import List, Optional, Dict
from dataclasses import dataclass, asdict, field
from pathlib import Path
import pandas as pd


@dataclass
class EBDictionaryEntry:
    """Structure for EB dictionary entry"""
    german_word: str = ""
    grammatical_info: str = ""
    line_number: Optional[int] = None
    is_multiline: bool = False
    continuation_lines: List[str] = field(default_factory=list)
    entry_type: str = ""  # 'simple', 'with_grammar', 'multiline'


class EBDictionaryParser:
    """Parser for EB-I-201-302 German dictionary"""
    
    def __init__(self, filename: str):
        self.filename = filename
        self.entries: List[EBDictionaryEntry] = []
        
    def parse_file(self) -> List[EBDictionaryEntry]:
        """Parse the EB dictionary file and returns Dataframe with entries"""
        with open(self.filename, 'r', encoding='utf-8') as file:
            lines = file.readlines()
        
        current_entry = None
        entry_counter = 0
        
        for line_num, line in enumerate(lines, 1):
            clean_line = line.strip()
            
            # Skip empty lines
            if not clean_line:
                continue
            
            # Check if line is a continuation (starts with lowercase or special chars)
            if self._is_continuation_line(clean_line) and current_entry:
                current_entry.continuation_lines.append(clean_line)
                current_entry.is_multiline = True
                current_entry.entry_type = "multiline"
                continue
            
            # If we have a previous entry, save it
            if current_entry:
                self.entries.append(current_entry)
                entry_counter += 1
            
            # Parse new entry
            current_entry = self._parse_entry_line(clean_line, line_num)
        
        # Don't forget the last entry
        if current_entry:
            self.entries.append(current_entry)

        self.entry_df = pd.DataFrame([
            {
                'german_word': e.german_word,
                'grammatical_info': e.grammatical_info,
                'line_number': e.line_number,
                'is_multiline': e.is_multiline,
                'entry_type': e.entry_type,
                'continuation_lines': ' | '.join(e.continuation_lines) if e.continuation_lines else ''
            }
            for e in self.entries
        ])

        return self.entry_df
    
    def _is_continuation_line(self, line: str) -> bool:
        """Check if line is continuation of previous entry"""
        # Continuation lines typically start with:
        # - Lowercase letter
        # - Opening parenthesis
        # - Special characters
        if not line:
            return False
        
        first_char = line[0]
        return (first_char.islower() or 
                first_char in '([]' or
                line.startswith('über') or
                line.startswith('von'))
    
    def _parse_entry_line(self, line: str, line_num: int) -> EBDictionaryEntry:
        """Parse a single entry line"""
        entry = EBDictionaryEntry(line_number=line_num)
        
        # Pattern for entries with grammatical information: "Word (info)"
        grammar_pattern = r'^(.+?)\s*\(([^)]+)\)\s*(.*)$'
        match = re.match(grammar_pattern, line)
        
        if match:
            entry.german_word = match.group(1).strip()
            entry.grammatical_info = match.group(2).strip()
            entry.entry_type = "with_grammar"
            
            # Check for additional text after parentheses
            additional = match.group(3).strip()
            if additional:
                entry.continuation_lines.append(additional)
        else:
            # Simple entry without grammatical info
            entry.german_word = line.strip()
            entry.entry_type = "simple"
        
        return entry
    
    def get_statistics(self) -> Dict:
        """Get comprehensive statistics for EB dictionary"""
        total = len(self.entries)
        
        # Entry type statistics
        simple_entries = sum(1 for e in self.entries if e.entry_type == "simple")
        grammar_entries = sum(1 for e in self.entries if e.entry_type == "with_grammar")
        multiline_entries = sum(1 for e in self.entries if e.entry_type == "multiline")
        
        # Grammatical information analysis
        grammar_types = {}
        for entry in self.entries:
            if entry.grammatical_info:
                grammar = entry.grammatical_info.lower()
                grammar_types[grammar] = grammar_types.get(grammar, 0) + 1
        
        # Word length analysis
        word_lengths = [len(entry.german_word) for entry in self.entries if entry.german_word]
        avg_word_length = sum(word_lengths) / len(word_lengths) if word_lengths else 0
        
        return {
            'overview': {
                'total_entries': total,
                'simple_entries': simple_entries,
                'entries_with_grammar': grammar_entries,
                'multiline_entries': multiline_entries,
                'average_word_length': avg_word_length
            },
            'entry_types': {
                'simple': simple_entries,
                'with_grammar': grammar_entries,
                'multiline': multiline_entries
            },
            'grammar_distribution': dict(sorted(grammar_types.items(), key=lambda x: x[1], reverse=True)),
            'word_statistics': {
                'shortest_word': min(word_lengths) if word_lengths else 0,
                'longest_word': max(word_lengths) if word_lengths else 0,
                'average_length': avg_word_length
            }
        }
    
    def save_to_json(self, output_file: str):
        """Save entries to JSON format"""
        data = [asdict(entry) for entry in self.entries]
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    
    def save_to_csv(self, output_file: str):
        """Save entries to CSV format"""
        with open(output_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow([
                'Line_Number', 'German_Word', 'Grammatical_Info', 
                'Entry_Type', 'Is_Multiline', 'Continuation_Lines'
            ])
            
            for entry in self.entries:
                writer.writerow([
                    entry.line_number,
                    entry.german_word,
                    entry.grammatical_info,
                    entry.entry_type,
                    entry.is_multiline,
                    '; '.join(entry.continuation_lines) if entry.continuation_lines else ''
                ])
    
    def generate_report(self, output_file: str = 'eb_analysis_report.txt'):
        """Generate comprehensive analysis report"""
        stats = self.get_statistics()
        
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write("EB-I-201-302 DICTIONARY ANALYSIS REPORT\n")
            f.write("=" * 50 + "\n\n")
            
            # Overview
            f.write("OVERVIEW\n")
            f.write("-" * 20 + "\n")
            f.write(f"Total entries: {stats['overview']['total_entries']}\n")
            f.write(f"Simple entries: {stats['overview']['simple_entries']}\n")
            f.write(f"Entries with grammar: {stats['overview']['entries_with_grammar']}\n")
            f.write(f"Multiline entries: {stats['overview']['multiline_entries']}\n")
            f.write(f"Average word length: {stats['overview']['average_word_length']:.1f} characters\n\n")
            
            # Entry type breakdown
            f.write("ENTRY TYPE DISTRIBUTION\n")
            f.write("-" * 25 + "\n")
            for entry_type, count in stats['entry_types'].items():
                percentage = count / stats['overview']['total_entries'] * 100
                f.write(f"{entry_type.capitalize()}: {count} ({percentage:.1f}%)\n")
            f.write("\n")
            
            # Grammar information
            f.write("GRAMMATICAL INFORMATION FREQUENCY\n")
            f.write("-" * 35 + "\n")
            for grammar, count in list(stats['grammar_distribution'].items())[:20]:  # Top 20
                f.write(f"({grammar}): {count} entries\n")
            f.write("\n")
            
            # Word statistics
            f.write("WORD LENGTH STATISTICS\n")
            f.write("-" * 22 + "\n")
            f.write(f"Shortest word: {stats['word_statistics']['shortest_word']} characters\n")
            f.write(f"Longest word: {stats['word_statistics']['longest_word']} characters\n")
            f.write(f"Average length: {stats['word_statistics']['average_length']:.1f} characters\n\n")
            
            # Sample entries
            f.write("SAMPLE ENTRIES BY TYPE\n")
            f.write("-" * 22 + "\n")
            
            # Simple entries
            simple_entries = [e for e in self.entries if e.entry_type == "simple"][:5]
            if simple_entries:
                f.write("Simple entries:\n")
                for entry in simple_entries:
                    f.write(f"  {entry.german_word}\n")
                f.write("\n")
            
            # Grammar entries
            grammar_entries = [e for e in self.entries if e.entry_type == "with_grammar"][:5]
            if grammar_entries:
                f.write("Entries with grammatical information:\n")
                for entry in grammar_entries:
                    f.write(f"  {entry.german_word} ({entry.grammatical_info})\n")
                f.write("\n")
            
            # Multiline entries
            multiline_entries = [e for e in self.entries if e.entry_type == "multiline"][:3]
            if multiline_entries:
                f.write("Multiline entries:\n")
                for entry in multiline_entries:
                    f.write(f"  {entry.german_word}")
                    if entry.grammatical_info:
                        f.write(f" ({entry.grammatical_info})")
                    f.write("\n")
                    for cont in entry.continuation_lines:
                        f.write(f"    {cont}\n")
                    f.write("\n")
        
        return output_file
    
    def get_german_words_list(self) -> List[str]:
        """Extract just the German words for comparison"""
        return [entry.german_word for entry in self.entries if entry.german_word]
    
    def search_by_word(self, search_term: str) -> List[EBDictionaryEntry]:
        """Search entries by German word"""
        results = []
        for entry in self.entries:
            if search_term.lower() in entry.german_word.lower():
                results.append(entry)
        return results


def main():
    """Main function for EB dictionary parsing"""
    import sys
    from pathlib import Path
    
    # Get paths relative to project root
    project_root = Path(__file__).parent.parent.parent
    dictionary_file = project_root / "dictionaries" / "EB-I-201-302.txt"
    output_dir = project_root / "output"
    
    if not dictionary_file.exists():
        print(f"Error: EB dictionary file not found at {dictionary_file}")
        return
    
    output_dir.mkdir(exist_ok=True)
    
    print("EB-I-201-302 Dictionary Parser")
    print("=" * 40)
    print(f"Processing: {dictionary_file.name}")
    print()
    
    # Parse the dictionary
    parser = EBDictionaryParser(str(dictionary_file))
    entries = parser.parse_file()
    
    # Get statistics
    stats = parser.get_statistics()
    
    # Display results
    print("PARSING RESULTS:")
    print(f"Total entries: {stats['overview']['total_entries']}")
    print(f"Simple entries: {stats['overview']['simple_entries']}")
    print(f"Entries with grammar info: {stats['overview']['entries_with_grammar']}")
    print(f"Multiline entries: {stats['overview']['multiline_entries']}")
    print(f"Average word length: {stats['overview']['average_word_length']:.1f} characters")
    print()
    
    # Top grammatical categories
    print("TOP GRAMMATICAL CATEGORIES:")
    for grammar, count in list(stats['grammar_distribution'].items())[:10]:
        print(f"  ({grammar}): {count} entries")
    print()
    
    # Save output files
    json_file = output_dir / "eb_dictionary.json"
    csv_file = output_dir / "eb_dictionary.csv"
    report_file = output_dir / "eb_analysis_report.txt"
    
    parser.save_to_json(str(json_file))
    parser.save_to_csv(str(csv_file))
    parser.generate_report(str(report_file))
    
    print("FILES GENERATED:")
    print(f"├─ {json_file.name}")
    print(f"├─ {csv_file.name}")
    print(f"└─ {report_file.name}")
    print()
    
    # Show sample entries
    print("SAMPLE ENTRIES:")
    for i, entry in enumerate(entries[:10]):
        print(f"{i+1}. {entry.german_word}", end="")
        if entry.grammatical_info:
            print(f" ({entry.grammatical_info})", end="")
        if entry.continuation_lines:
            print(f" + {len(entry.continuation_lines)} continuation(s)")
        else:
            print()


if __name__ == "__main__":
    main()