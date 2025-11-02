#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Dictionary Comparison Module
Implements exact word matching with German text preprocessing.
"""

import re
import pandas as pd
import logging
import os
from typing import Set, Dict, Tuple
from difflib import SequenceMatcher
from datetime import datetime


def setup_logger(log_file: str = None) -> logging.Logger:
    """Setup logging configuration

    Args:
        log_file: Optional path to log file. If None, uses default:
                  logs/comparison_YYYYMMDD_HHMMSS.log

    Returns:
        Configured logger instance
    """
    if log_file is None:
        os.makedirs('logs', exist_ok=True)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        log_file = f'logs/comparison_{timestamp}.log'
    else:
        # Ensure directory exists for custom log file
        log_dir = os.path.dirname(log_file)
        if log_dir:
            os.makedirs(log_dir, exist_ok=True)

    # Create logger
    logger = logging.getLogger('dictionary_comparison')
    logger.setLevel(logging.DEBUG)

    # Remove existing handlers to avoid duplicates
    logger.handlers.clear()

    # File handler (detailed logging)
    file_handler = logging.FileHandler(log_file, encoding='utf-8')
    file_handler.setLevel(logging.DEBUG)
    file_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    file_handler.setFormatter(file_formatter)

    # Console handler (less verbose)
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_formatter = logging.Formatter('%(levelname)s: %(message)s')
    console_handler.setFormatter(console_formatter)

    # Add handlers
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    logger.info(f"Logging initialized. Log file: {log_file}")
    return logger


class GermanTextProcessor:
    """Advanced processing for German dictionary entries"""

    def __init__(self):
        self.logger = logging.getLogger('dictionary_comparison.processor')

        # Common German stopwords to filter out
        self.stopwords = {
            'der', 'die', 'das', 'ein', 'eine', 'einen', 'einem', 'einer',
            'und', 'oder', 'sowie', 'auch', 'von', 'zu', 'mit', 'bei',
            'lassen', 'werden', 'sein', 'haben', 'machen', 'als', 'was',
            'nicht', 'noch', 'sich', 'ueber', 'nach', 'gegen'
        }

        # Verb endings for root extraction
        self.verb_endings = ['en', 'eln', 'ern', 'n', 'st', 't']

        # Noun endings
        self.noun_endings = ['ung', 'heit', 'keit', 'schaft', 'tum', 'nis']

        # Adjective endings
        self.adj_endings = ['lich', 'ig', 'isch', 'bar', 'haft', 'sam']

        self.logger.debug("GermanTextProcessor initialized with %d stopwords", len(self.stopwords))

    def extract_meaningful_words(self, text: str) -> Set[str]:
        """Extract meaningful German words from text entry

        Args:
            text: German text to process

        Returns:
            Set of meaningful words including root forms
        """
        if not text or pd.isna(text):
            self.logger.debug("Empty or NaN text provided")
            return set()

        # Clean and normalize text
        clean_text = self._clean_text(text)
        words = clean_text.split()

        meaningful_words = set()

        for word in words:
            if len(word) < 3 or word in self.stopwords:
                continue

            # Add original word
            meaningful_words.add(word)

            # Add root forms
            roots = self._extract_word_roots(word)
            meaningful_words.update(roots)

        self.logger.debug("Extracted %d meaningful words from '%s'", len(meaningful_words), text[:50])
        return meaningful_words

    def _clean_text(self, text: str) -> str:
        """Clean and normalize German text

        Steps:
        1. Convert to lowercase
        2. Remove punctuation
        3. Replace conjunctions with spaces
        4. Normalize whitespace
        """
        # Convert to lowercase
        text = text.lower()

        # Remove punctuation but keep spaces
        text = re.sub(r'[.,;:!?()\"\']', ' ', text)

        # Handle special cases like "plaetten, ausplaetten" -> extract both
        text = re.sub(r'\s*,\s*', ' ', text)  # Replace commas with spaces
        text = re.sub(r'\s*oder\s*', ' ', text)  # Replace "oder" with space

        # Normalize whitespace
        text = re.sub(r'\s+', ' ', text.strip())

        return text

    def _extract_word_roots(self, word: str) -> Set[str]:
        """Extract potential root forms of a German word

        Handles:
        - Verb suffixes: -en, -eln, -ern, -n, -st, -t
        - Noun suffixes: -ung, -heit, -keit, -schaft, -tum, -nis
        - Adjective suffixes: -lich, -ig, -isch, -bar, -haft, -sam
        - Consonant doubling: "plaetten" -> "plaett" -> "plaet"
        """
        roots = set()

        # Try removing verb endings
        for ending in sorted(self.verb_endings, key=len, reverse=True):
            if word.endswith(ending) and len(word) > len(ending) + 2:
                root = word[:-len(ending)]
                roots.add(root)

                # Handle doubled consonants (e.g., "plaetten" -> "plaett" -> "plaet")
                if len(root) > 2 and root[-1] == root[-2]:
                    roots.add(root[:-1])

        # Try removing noun endings
        for ending in sorted(self.noun_endings, key=len, reverse=True):
            if word.endswith(ending) and len(word) > len(ending) + 2:
                roots.add(word[:-len(ending)])

        # Try removing adjective endings
        for ending in sorted(self.adj_endings, key=len, reverse=True):
            if word.endswith(ending) and len(word) > len(ending) + 2:
                roots.add(word[:-len(ending)])

        return roots

    def calculate_word_similarity(self, text1: str, text2: str) -> Dict:
        """Calculate advanced similarity between two German text entries

        Metrics:
        - word_overlap: |common_words| / min(|words1|, |words2|)
        - jaccard_similarity: |common_words| / |words1 union words2|
        - string_similarity: SequenceMatcher ratio (fallback)

        Returns:
            Dictionary with similarity metrics
        """
        words1 = self.extract_meaningful_words(text1)
        words2 = self.extract_meaningful_words(text2)

        if not words1 or not words2:
            self.logger.warning("No meaningful words found for similarity calculation: '%s' vs '%s'",
                              text1[:30], text2[:30])
            string_sim = SequenceMatcher(None, str(text1).lower(), str(text2).lower()).ratio()
            return {
                'word_overlap': 0.0,
                'common_words': set(),
                'jaccard_similarity': 0.0,
                'string_similarity': string_sim,
                'max_similarity': string_sim
            }

        # Find common words
        common_words = words1.intersection(words2)

        # Calculate Jaccard similarity (intersection over union)
        jaccard = len(common_words) / len(words1.union(words2))

        # Calculate word overlap percentage
        word_overlap = len(common_words) / min(len(words1), len(words2))

        # String similarity as fallback
        string_sim = SequenceMatcher(None, str(text1).lower(), str(text2).lower()).ratio()

        max_similarity = max(word_overlap, jaccard, string_sim)

        self.logger.debug("Similarity metrics: word_overlap=%.3f, jaccard=%.3f, string=%.3f",
                         word_overlap, jaccard, string_sim)

        return {
            'word_overlap': word_overlap,
            'common_words': common_words,
            'jaccard_similarity': jaccard,
            'string_similarity': string_sim,
            'max_similarity': max_similarity
        }


def find_exact_word_matches(
    schmidt_df: pd.DataFrame,
    natsagdorj_df: pd.DataFrame,
    overlap_threshold: float = 0.7,
    log_file: str = None
) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Find exact word matches between two dictionary DataFrames

    Algorithm:
    1. Extract meaningful words from both dictionaries (preprocessing)
    2. For each pair of entries, calculate word overlap
    3. If overlap_ratio >= threshold: record as exact match
    4. Return updated DataFrames with match status + mapping DataFrame

    Args:
        schmidt_df: DataFrame with 'entry_number' and 'german' columns
        natsagdorj_df: DataFrame with 'line_number' and 'german_word' columns
        overlap_threshold: Minimum overlap ratio for exact match (default: 0.7)
        log_file: Optional path to log file. If None, auto-generates timestamp-based name

    Returns:
        Tuple of (schmidt_df_updated, natsagdorj_df_updated, matches_df)
        - schmidt_df_updated: Original + 'has_exact_match' column
        - natsagdorj_df_updated: Original + 'has_exact_match' column
        - matches_df: DataFrame with match mappings and metrics
    """
    # Setup logger
    logger = setup_logger(log_file)

    logger.info("=" * 80)
    logger.info("EXACT WORD MATCHING - PHASE 1")
    logger.info("=" * 80)
    logger.info("Input parameters:")
    logger.info("  Schmidt entries: %d", len(schmidt_df))
    logger.info("  Natsagdorj entries: %d", len(natsagdorj_df))
    logger.info("  Overlap threshold: %.2f", overlap_threshold)
    logger.info("  Total comparisons to perform: %d", len(schmidt_df) * len(natsagdorj_df))

    # Initialize text processor
    processor = GermanTextProcessor()
    logger.info("GermanTextProcessor initialized")

    # Step 1: Pre-process both dictionaries (extract meaningful words)
    logger.info("")
    logger.info("[1/4] Pre-processing Schmidt-Woerterbuch...")
    schmidt_words = {}
    empty_count = 0
    word_counts = []

    for idx, row in schmidt_df.iterrows():
        entry_num = row['entry_number']
        german_text = row['german']
        words = processor.extract_meaningful_words(german_text)
        schmidt_words[entry_num] = words

        if not words:
            empty_count += 1
            if empty_count <= 10:  # Log first 10 empty entries
                logger.warning("Schmidt entry #%d has no meaningful words: '%s'", entry_num, german_text[:50])
        else:
            word_counts.append(len(words))

        # Log progress every 1000 entries
        if (idx + 1) % 1000 == 0:
            logger.debug("Processed %d/%d Schmidt entries", idx + 1, len(schmidt_df))

    avg_words = sum(word_counts) / len(word_counts) if word_counts else 0
    logger.info("      ✓ %d entries processed", len(schmidt_words))
    logger.info("      - Empty entries: %d (%.1f%%)", empty_count, empty_count/len(schmidt_df)*100)
    logger.info("      - Average words per entry: %.1f", avg_words)

    logger.info("")
    logger.info("[2/4] Pre-processing Natsagdorj-Woerterbuch...")
    natsagdorj_words = {}
    empty_count = 0
    word_counts = []

    for idx, row in natsagdorj_df.iterrows():
        line_num = row['line_number']
        german_text = row['german_word']
        words = processor.extract_meaningful_words(german_text)
        natsagdorj_words[line_num] = words

        if not words:
            empty_count += 1
            if empty_count <= 10:  # Log first 10 empty entries
                logger.warning("Natsagdorj entry #%d has no meaningful words: '%s'", line_num, german_text[:50])
        else:
            word_counts.append(len(words))

        # Log progress every 1000 entries
        if (idx + 1) % 1000 == 0:
            logger.debug("Processed %d/%d Natsagdorj entries", idx + 1, len(natsagdorj_df))

    avg_words = sum(word_counts) / len(word_counts) if word_counts else 0
    logger.info("      ✓ %d entries processed", len(natsagdorj_words))
    logger.info("      - Empty entries: %d (%.1f%%)", empty_count, empty_count/len(natsagdorj_df)*100)
    logger.info("      - Average words per entry: %.1f", avg_words)

    # Step 2: Matching loop
    logger.info("")
    logger.info("[3/4] Finding exact word matches (threshold: %.2f)...", overlap_threshold)
    matches = []

    total_comparisons = len(schmidt_df) * len(natsagdorj_df)
    comparison_count = 0
    progress_step = total_comparisons // 20  # Update every 5%
    skipped_schmidt = 0
    skipped_natsagdorj = 0

    logger.info("  Starting comparison loop...")
    logger.debug("  Total comparisons: %d", total_comparisons)

    for schmidt_idx, schmidt_row in schmidt_df.iterrows():
        schmidt_entry_num = schmidt_row['entry_number']
        schmidt_german = schmidt_row['german']
        words1 = schmidt_words[schmidt_entry_num]

        # Skip if no meaningful words extracted
        if not words1:
            comparison_count += len(natsagdorj_df)
            skipped_schmidt += 1
            continue

        for natsagdorj_idx, natsagdorj_row in natsagdorj_df.iterrows():
            comparison_count += 1

            # Progress update
            if comparison_count % progress_step == 0:
                progress = (comparison_count / total_comparisons) * 100
                logger.info("      Progress: %.0f%% (%d matches found so far)", progress, len(matches))

            natsagdorj_line_num = natsagdorj_row['line_number']
            natsagdorj_german = natsagdorj_row['german_word']
            words2 = natsagdorj_words[natsagdorj_line_num]

            # Skip if no meaningful words extracted
            if not words2:
                skipped_natsagdorj += 1
                continue

            # Find common words
            common_words = words1.intersection(words2)

            # Check if we have overlap
            if len(common_words) > 0:
                # Calculate overlap ratio
                overlap_ratio = len(common_words) / min(len(words1), len(words2))

                # Check if it meets threshold for exact match
                if overlap_ratio >= overlap_threshold:
                    # Calculate detailed similarity metrics
                    similarity = processor.calculate_word_similarity(schmidt_german, natsagdorj_german)

                    # Create match record
                    match = {
                        'schmidt_entry_number': schmidt_entry_num,
                        'natsagdorj_line_number': natsagdorj_line_num,
                        'match_type': 'exact_word',
                        'confidence_score': 1.00,
                        'schmidt_german': schmidt_german,
                        'natsagdorj_german': natsagdorj_german,
                        'common_words': ','.join(sorted(common_words)),
                        'overlap_ratio': overlap_ratio,
                        'word_overlap': similarity['word_overlap'],
                        'jaccard_similarity': similarity['jaccard_similarity'],
                        'string_similarity': similarity['string_similarity']
                    }
                    matches.append(match)

                    # Log first 10 matches in detail
                    if len(matches) <= 10:
                        logger.debug("MATCH #%d: Schmidt #%d '%s' <-> Natsagdorj #%d '%s' (overlap: %.3f, common: %s)",
                                   len(matches), schmidt_entry_num, schmidt_german[:30],
                                   natsagdorj_line_num, natsagdorj_german[:30],
                                   overlap_ratio, ','.join(list(common_words)[:3]))

    logger.info("      ✓ %d exact matches found!", len(matches))
    logger.info("      - Skipped Schmidt entries (no words): %d", skipped_schmidt)
    logger.info("      - Skipped Natsagdorj comparisons (no words): %d", skipped_natsagdorj)

    # Step 3: Create matches DataFrame
    logger.info("")
    logger.info("[4/4] Creating output DataFrames...")
    matches_df = pd.DataFrame(matches)
    logger.info("  Matches DataFrame created with %d rows", len(matches_df))

    # Step 4: Update original DataFrames with match status
    if len(matches_df) > 0:
        matched_schmidt_ids = set(matches_df['schmidt_entry_number'])
        matched_natsagdorj_ids = set(matches_df['natsagdorj_line_number'])
    else:
        matched_schmidt_ids = set()
        matched_natsagdorj_ids = set()

    # Create copies to avoid modifying originals
    schmidt_df_updated = schmidt_df.copy()
    natsagdorj_df_updated = natsagdorj_df.copy()

    schmidt_df_updated['has_exact_match'] = schmidt_df_updated['entry_number'].isin(matched_schmidt_ids)
    natsagdorj_df_updated['has_exact_match'] = natsagdorj_df_updated['line_number'].isin(matched_natsagdorj_ids)

    logger.info("  Original DataFrames updated with 'has_exact_match' column")

    # Print and log statistics
    logger.info("")
    logger.info("=" * 80)
    logger.info("MATCHING STATISTICS")
    logger.info("=" * 80)
    logger.info("Total Schmidt entries:        %8d", len(schmidt_df))
    logger.info("Schmidt entries with match:   %8d (%5.1f%%)",
                len(matched_schmidt_ids), len(matched_schmidt_ids)/len(schmidt_df)*100)
    logger.info("")
    logger.info("Total Natsagdorj entries:     %8d", len(natsagdorj_df))
    logger.info("Natsagdorj entries with match:%8d (%5.1f%%)",
                len(matched_natsagdorj_ids), len(matched_natsagdorj_ids)/len(natsagdorj_df)*100)
    logger.info("")
    logger.info("Total exact matches found:    %8d", len(matches_df))

    if len(matches_df) > 0:
        avg_overlap = matches_df['overlap_ratio'].mean()
        median_overlap = matches_df['overlap_ratio'].median()
        logger.info("Average overlap ratio:        %8.3f", avg_overlap)
        logger.info("Median overlap ratio:         %8.3f", median_overlap)
        logger.info("Average confidence score:     %8.3f", matches_df['confidence_score'].mean())

        # Overlap ratio distribution
        logger.info("")
        logger.info("Overlap ratio distribution:")
        perfect = len(matches_df[matches_df['overlap_ratio'] == 1.0])
        high = len(matches_df[(matches_df['overlap_ratio'] >= 0.9) & (matches_df['overlap_ratio'] < 1.0)])
        good = len(matches_df[(matches_df['overlap_ratio'] >= 0.8) & (matches_df['overlap_ratio'] < 0.9)])
        borderline = len(matches_df[(matches_df['overlap_ratio'] >= 0.7) & (matches_df['overlap_ratio'] < 0.8)])

        logger.info("  Perfect (1.0):          %8d (%5.1f%%)", perfect, perfect/len(matches_df)*100)
        logger.info("  Very good (0.9-1.0):    %8d (%5.1f%%)", high, high/len(matches_df)*100)
        logger.info("  Good (0.8-0.9):         %8d (%5.1f%%)", good, good/len(matches_df)*100)
        logger.info("  Borderline (0.7-0.8):   %8d (%5.1f%%)", borderline, borderline/len(matches_df)*100)

        # Top 5 matches
        logger.info("")
        logger.info("Top 5 matches by overlap ratio:")
        top_matches = matches_df.nlargest(5, 'overlap_ratio')
        for idx, match in top_matches.iterrows():
            logger.info("  #%d: Schmidt #%d '%s' <-> Natsagdorj #%d '%s' (overlap: %.3f)",
                       idx+1, match['schmidt_entry_number'], match['schmidt_german'][:30],
                       match['natsagdorj_line_number'], match['natsagdorj_german'][:30],
                       match['overlap_ratio'])

    logger.info("=" * 80)
    logger.info("Matching completed successfully!")

    return schmidt_df_updated, natsagdorj_df_updated, matches_df
