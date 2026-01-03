#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Visualisierungen für Schmidt-Wörterbuch-Analyse
Generiert Grafiken zur Sprachabdeckung und Vollständigkeitsanalyse
"""

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np

# Deutschen Stil für bessere Lesbarkeit
plt.rcParams['font.size'] = 11
plt.rcParams['axes.labelsize'] = 12
plt.rcParams['axes.titlesize'] = 14
plt.rcParams['xtick.labelsize'] = 10
plt.rcParams['ytick.labelsize'] = 10
plt.rcParams['legend.fontsize'] = 10
plt.rcParams['figure.titlesize'] = 16

# Farbpalette (wissenschaftlich neutral)
COLORS = {
    'blue': '#2E86AB',
    'green': '#A23B72',
    'orange': '#F18F01',
    'red': '#C73E1D',
    'gray': '#6C757D'
}


def create_sprachabdeckung():
    """
    Grafik 1: Sprachabdeckung im Schmidt-Wörterbuch
    Balkendiagramm mit absoluten Zahlen und Prozentangaben
    """
    fig, ax = plt.subplots(figsize=(10, 6))

    # Daten
    sprachen = ['Deutsch', 'Russisch', 'Mongolisch']
    eintraege = [32479, 14086, 1777]
    prozente = [100.0, 43.4, 5.5]
    colors = [COLORS['blue'], COLORS['orange'], COLORS['green']]

    # Balkendiagramm
    bars = ax.barh(sprachen, eintraege, color=colors, alpha=0.85, edgecolor='black', linewidth=1.2)

    # Beschriftungen auf den Balken
    for i, (bar, count, pct) in enumerate(zip(bars, eintraege, prozente)):
        width = bar.get_width()
        ax.text(width + 800, bar.get_y() + bar.get_height()/2,
                f'{count:,} ({pct}%)',
                ha='left', va='center', fontweight='bold', fontsize=11)

    # Achsenbeschriftung
    ax.set_xlabel('Anzahl Einträge', fontweight='bold')
    ax.set_title('Sprachabdeckung im Schmidt-Wörterbuch (1835)\n32.479 Gesamteinträge',
                 fontweight='bold', pad=20)

    # Gitterlinien
    ax.grid(axis='x', alpha=0.3, linestyle='--')
    ax.set_axisbelow(True)

    # X-Achse formatieren
    ax.set_xlim(0, 35000)
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'{int(x):,}'))

    # Layout optimieren
    plt.tight_layout()

    # Speichern
    plt.savefig('schmidt_sprachabdeckung.png', dpi=300, bbox_inches='tight', facecolor='white')
    print("✓ Grafik 1 gespeichert: schmidt_sprachabdeckung.png")
    plt.close()


def create_vollstaendigkeitsanalyse():
    """
    Grafik 2: Vollständigkeitsanalyse
    Kombiniertes Balken- und Kreisdiagramm
    """
    fig = plt.figure(figsize=(14, 6))

    # --- Linke Seite: Balkendiagramm ---
    ax1 = plt.subplot(1, 2, 1)

    # Daten
    kategorien = ['3 Sprachen\n(Komplett)', '2 Sprachen\n(Partiell)', '1 Sprache\n(Inkomplett)']
    eintraege = [1265, 13333, 17881]
    prozente = [3.9, 41.0, 55.0]
    colors = [COLORS['green'], COLORS['orange'], COLORS['red']]

    # Balkendiagramm
    bars = ax1.bar(kategorien, eintraege, color=colors, alpha=0.85, edgecolor='black', linewidth=1.2)

    # Beschriftungen auf den Balken
    for bar, count, pct in zip(bars, eintraege, prozente):
        height = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width()/2, height + 500,
                f'{count:,}\n({pct}%)',
                ha='center', va='bottom', fontweight='bold', fontsize=10)

    # Achsenbeschriftung
    ax1.set_ylabel('Anzahl Einträge', fontweight='bold')
    ax1.set_title('Vollständigkeitsanalyse', fontweight='bold', pad=15)
    ax1.grid(axis='y', alpha=0.3, linestyle='--')
    ax1.set_axisbelow(True)
    ax1.set_ylim(0, 20000)
    ax1.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'{int(x):,}'))

    # --- Rechte Seite: Kreisdiagramm ---
    ax2 = plt.subplot(1, 2, 2)

    # Kreisdiagramm
    wedges, texts, autotexts = ax2.pie(prozente,
                                         labels=kategorien,
                                         colors=colors,
                                         autopct='%1.1f%%',
                                         startangle=90,
                                         explode=(0.05, 0, 0),
                                         wedgeprops={'edgecolor': 'black', 'linewidth': 1.2},
                                         textprops={'fontsize': 10})

    # Prozentangaben fett machen
    for autotext in autotexts:
        autotext.set_color('white')
        autotext.set_fontweight('bold')
        autotext.set_fontsize(11)

    ax2.set_title('Prozentuale Verteilung', fontweight='bold', pad=15)

    # Haupttitel
    fig.suptitle('Vollständigkeitsanalyse Schmidt-Wörterbuch',
                 fontsize=16, fontweight='bold', y=0.98)

    # Layout optimieren
    plt.tight_layout()

    # Speichern
    plt.savefig('schmidt_vollstaendigkeit.png', dpi=300, bbox_inches='tight', facecolor='white')
    print("✓ Grafik 2 gespeichert: schmidt_vollstaendigkeit.png")
    plt.close()


def create_partielle_eintraege_breakdown():
    """
    Bonus-Grafik 3: Breakdown der partiellen Einträge (2 Sprachen)
    Zeigt die Verteilung der Sprachkombinationen
    """
    fig, ax = plt.subplots(figsize=(10, 5))

    # Daten
    kombinationen = ['Deutsch +\nRussisch', 'Deutsch +\nMongolisch', 'Russisch +\nMongolisch']
    eintraege = [12821, 512, 0]
    colors = [COLORS['blue'], COLORS['green'], COLORS['gray']]

    # Balkendiagramm
    bars = ax.bar(kombinationen, eintraege, color=colors, alpha=0.85,
                  edgecolor='black', linewidth=1.2, width=0.6)

    # Beschriftungen
    for bar, count in zip(bars, eintraege):
        height = bar.get_height()
        if count > 0:
            ax.text(bar.get_x() + bar.get_width()/2, height + 200,
                   f'{count:,}',
                   ha='center', va='bottom', fontweight='bold', fontsize=11)

    # Achsenbeschriftung
    ax.set_ylabel('Anzahl Einträge', fontweight='bold')
    ax.set_title('Breakdown: Partielle Einträge (2 Sprachen)\nGesamt: 13.333 Einträge',
                 fontweight='bold', pad=20)
    ax.grid(axis='y', alpha=0.3, linestyle='--')
    ax.set_axisbelow(True)
    ax.set_ylim(0, 14000)
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'{int(x):,}'))

    # Annotation für dominante Kombination
    ax.annotate('96,2% aller\npartiellen Einträge',
                xy=(0, 12821), xytext=(0.5, 10000),
                arrowprops=dict(arrowstyle='->', color='black', lw=1.5),
                fontsize=10, ha='center', fontweight='bold',
                bbox=dict(boxstyle='round,pad=0.5', facecolor='yellow', alpha=0.3))

    # Layout optimieren
    plt.tight_layout()

    # Speichern
    plt.savefig('schmidt_partielle_breakdown.png', dpi=300, bbox_inches='tight', facecolor='white')
    print("✓ Bonus-Grafik gespeichert: schmidt_partielle_breakdown.png")
    plt.close()


if __name__ == '__main__':
    print("\n" + "="*60)
    print("Schmidt-Wörterbuch Visualisierungen")
    print("="*60 + "\n")

    print("Generiere Grafiken...\n")

    # Hauptgrafiken
    create_sprachabdeckung()
    create_vollstaendigkeitsanalyse()

    # Bonus-Grafik
    create_partielle_eintraege_breakdown()

    print("\n" + "="*60)
    print("✓ Alle Grafiken erfolgreich erstellt!")
    print("="*60)
    print("\nGenerierte Dateien:")
    print("  1. schmidt_sprachabdeckung.png")
    print("  2. schmidt_vollstaendigkeit.png")
    print("  3. schmidt_partielle_breakdown.png (Bonus)")
    print("\nDiese PNG-Dateien können direkt in Ihr Dokument eingefügt werden.")
    print("Auflösung: 300 DPI (druckqualität)\n")
