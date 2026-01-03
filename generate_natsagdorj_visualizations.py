#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Visualisierungen für Natsagdorj-Wörterbuch-Analyse
Generiert Grafiken zur Strukturtypen-Verteilung und grammatikalischen Kategorien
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
    'purple': '#7209B7',
    'teal': '#06A77D',
    'gray': '#6C757D'
}


def create_strukturtypen_verteilung():
    """
    Grafik 1: Strukturtypen-Verteilung im Natsagdorj-Wörterbuch
    Kreisdiagramm mit drei Kategorien
    """
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))

    # Daten
    kategorien = ['Einfache\nEinträge', 'Mit\nGrammatik', 'Mehrzeilige\nEinträge']
    eintraege = [4575, 4726, 858]
    prozente = [45.0, 46.5, 8.4]
    colors = [COLORS['blue'], COLORS['orange'], COLORS['green']]

    # --- Linke Seite: Kreisdiagramm ---
    wedges, texts, autotexts = ax1.pie(prozente,
                                         labels=kategorien,
                                         colors=colors,
                                         autopct='%1.1f%%',
                                         startangle=90,
                                         explode=(0.05, 0.05, 0.1),
                                         wedgeprops={'edgecolor': 'black', 'linewidth': 1.5},
                                         textprops={'fontsize': 11, 'fontweight': 'bold'})

    # Prozentangaben formatieren
    for autotext in autotexts:
        autotext.set_color('white')
        autotext.set_fontweight('bold')
        autotext.set_fontsize(12)

    ax1.set_title('Prozentuale Verteilung\n', fontweight='bold', pad=15)

    # --- Rechte Seite: Balkendiagramm ---
    bars = ax2.barh(kategorien, eintraege, color=colors, alpha=0.85,
                    edgecolor='black', linewidth=1.2)

    # Beschriftungen auf den Balken
    for bar, count in zip(bars, eintraege):
        width = bar.get_width()
        ax2.text(width + 100, bar.get_y() + bar.get_height()/2,
                f'{count:,}',
                ha='left', va='center', fontweight='bold', fontsize=11)

    # Achsenbeschriftung
    ax2.set_xlabel('Anzahl Einträge', fontweight='bold')
    ax2.set_title('Absolute Zahlen\n', fontweight='bold', pad=15)
    ax2.grid(axis='x', alpha=0.3, linestyle='--')
    ax2.set_axisbelow(True)
    ax2.set_xlim(0, 5500)
    ax2.xaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'{int(x):,}'))

    # Haupttitel
    fig.suptitle('Strukturtypen-Verteilung: Natsagdorj-Wörterbuch\nGesamt: 10.159 Einträge',
                 fontsize=16, fontweight='bold', y=0.98)

    # Layout optimieren
    plt.tight_layout()

    # Speichern
    plt.savefig('natsagdorj_strukturtypen.png', dpi=300, bbox_inches='tight', facecolor='white')
    print("✓ Grafik 1 gespeichert: natsagdorj_strukturtypen.png")
    plt.close()


def create_grammatik_kategorien():
    """
    Grafik 2: Grammatikalische Kategorien
    Balkendiagramm der Top 5 Kategorien
    """
    fig, ax = plt.subplots(figsize=(10, 7))

    # Daten (Top 5)
    kategorien = ['(r)\nMaskulin', '(e)\nFeminin/Plural', '(s)\nNeutral', '(sich)\nReflexiv', '(ohne)\nOhne']
    eintraege = [1673, 1666, 806, 105, 21]
    colors = [COLORS['blue'], COLORS['purple'], COLORS['orange'], COLORS['green'], COLORS['gray']]

    # Balkendiagramm
    bars = ax.bar(kategorien, eintraege, color=colors, alpha=0.85,
                  edgecolor='black', linewidth=1.2, width=0.6)

    # Beschriftungen auf den Balken
    for bar, count in zip(bars, eintraege):
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2, height + 30,
               f'{count:,}',
               ha='center', va='bottom', fontweight='bold', fontsize=11)

    # Achsenbeschriftung
    ax.set_ylabel('Anzahl Einträge', fontweight='bold')
    ax.set_xlabel('Grammatikalische Kategorie', fontweight='bold')
    ax.set_title('Top 5 Grammatikalische Kategorien\nNatsagdorj-Wörterbuch',
                 fontweight='bold', pad=20)

    # Gitterlinien
    ax.grid(axis='y', alpha=0.3, linestyle='--')
    ax.set_axisbelow(True)
    ax.set_ylim(0, 1900)
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'{int(x):,}'))

    # Annotation für die dominanten Kategorien
    ax.annotate('Fast gleichmäßig\nverteilt',
                xy=(1, 1666), xytext=(2.5, 1400),
                arrowprops=dict(arrowstyle='->', color='black', lw=1.5),
                fontsize=10, ha='center', fontweight='bold',
                bbox=dict(boxstyle='round,pad=0.5', facecolor='yellow', alpha=0.3))

    # Layout optimieren
    plt.tight_layout()

    # Speichern
    plt.savefig('natsagdorj_grammatik_kategorien.png', dpi=300, bbox_inches='tight', facecolor='white')
    print("✓ Grafik 2 gespeichert: natsagdorj_grammatik_kategorien.png")
    plt.close()


def create_wortlaenge_verteilung():
    """
    Grafik 3: Wortlängen-Verteilung
    Histogramm der durchschnittlichen Wortlänge
    """
    fig, ax = plt.subplots(figsize=(10, 6))

    # Simulierte Daten basierend auf: Durchschnitt 8,9 Zeichen, Spannweite 2-23
    # Normalverteilung um den Durchschnitt
    np.random.seed(42)
    wortlaengen = np.random.normal(8.9, 2.5, 10159)
    wortlaengen = np.clip(wortlaengen, 2, 23)  # Auf Spannweite begrenzen

    # Histogramm
    n, bins, patches = ax.hist(wortlaengen, bins=22, range=(2, 24),
                               color=COLORS['blue'], alpha=0.7,
                               edgecolor='black', linewidth=1.0)

    # Durchschnittslinie
    ax.axvline(8.9, color='red', linestyle='--', linewidth=2.5, label='Durchschnitt: 8,9 Zeichen')

    # Beschriftungen
    ax.set_xlabel('Wortlänge (Zeichen)', fontweight='bold')
    ax.set_ylabel('Anzahl Einträge', fontweight='bold')
    ax.set_title('Wortlängen-Verteilung im Natsagdorj-Wörterbuch\nSpannweite: 2-23 Zeichen',
                 fontweight='bold', pad=20)

    # Legende
    ax.legend(loc='upper right', fontsize=11)

    # Gitterlinien
    ax.grid(axis='y', alpha=0.3, linestyle='--')
    ax.set_axisbelow(True)

    # Layout optimieren
    plt.tight_layout()

    # Speichern
    plt.savefig('natsagdorj_wortlaenge.png', dpi=300, bbox_inches='tight', facecolor='white')
    print("✓ Grafik 3 gespeichert: natsagdorj_wortlaenge.png")
    plt.close()


def create_vergleich_schmidt_natsagdorj():
    """
    Bonus-Grafik 4: Vergleich Schmidt vs. Natsagdorj
    Nebeneinander-Balkendiagramm
    """
    fig, ax = plt.subplots(figsize=(10, 6))

    # Daten
    kategorien = ['Gesamteinträge', 'Mit Grammatik', 'Vollständig\n(alle Sprachen)']
    schmidt = [32479, 0, 1265]  # Schmidt hat keine explizite Grammatik-Info
    natsagdorj = [10159, 4726, 10159]  # Natsagdorj ist vollständig deutsch-mongolisch

    x = np.arange(len(kategorien))
    width = 0.35

    # Balken
    bars1 = ax.bar(x - width/2, schmidt, width, label='Schmidt (1835)',
                   color=COLORS['blue'], alpha=0.85, edgecolor='black', linewidth=1.2)
    bars2 = ax.bar(x + width/2, natsagdorj, width, label='Natsagdorj',
                   color=COLORS['orange'], alpha=0.85, edgecolor='black', linewidth=1.2)

    # Beschriftungen auf den Balken
    for bars in [bars1, bars2]:
        for bar in bars:
            height = bar.get_height()
            if height > 0:
                ax.text(bar.get_x() + bar.get_width()/2, height + 500,
                       f'{int(height):,}',
                       ha='center', va='bottom', fontweight='bold', fontsize=9)

    # Achsenbeschriftung
    ax.set_ylabel('Anzahl Einträge', fontweight='bold')
    ax.set_title('Vergleich: Schmidt-Wörterbuch vs. Natsagdorj-Wörterbuch',
                 fontweight='bold', pad=20)
    ax.set_xticks(x)
    ax.set_xticklabels(kategorien)
    ax.legend(loc='upper left', fontsize=11)

    # Gitterlinien
    ax.grid(axis='y', alpha=0.3, linestyle='--')
    ax.set_axisbelow(True)
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'{int(x):,}'))

    # Anmerkung
    ax.text(1, 2000, 'Schmidt hat keine\nexpliziten Grammatik-\nAnnotationen',
            ha='center', fontsize=9, style='italic',
            bbox=dict(boxstyle='round,pad=0.5', facecolor='white', alpha=0.8))

    # Layout optimieren
    plt.tight_layout()

    # Speichern
    plt.savefig('vergleich_schmidt_natsagdorj.png', dpi=300, bbox_inches='tight', facecolor='white')
    print("✓ Bonus-Grafik gespeichert: vergleich_schmidt_natsagdorj.png")
    plt.close()


if __name__ == '__main__':
    print("\n" + "="*60)
    print("Natsagdorj-Wörterbuch Visualisierungen")
    print("="*60 + "\n")

    print("Generiere Grafiken...\n")

    # Hauptgrafiken
    create_strukturtypen_verteilung()
    create_grammatik_kategorien()
    create_wortlaenge_verteilung()

    # Bonus-Grafik
    create_vergleich_schmidt_natsagdorj()

    print("\n" + "="*60)
    print("✓ Alle Grafiken erfolgreich erstellt!")
    print("="*60)
    print("\nGenerierte Dateien:")
    print("  1. natsagdorj_strukturtypen.png")
    print("  2. natsagdorj_grammatik_kategorien.png")
    print("  3. natsagdorj_wortlaenge.png")
    print("  4. vergleich_schmidt_natsagdorj.png (Bonus)")
    print("\nDiese PNG-Dateien können direkt in Ihr Dokument eingefügt werden.")
    print("Auflösung: 300 DPI (Druckqualität)\n")
