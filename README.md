# 🧠 Projet IA — Résolution de problèmes par graphes d'états avec Talos

Ce projet propose un ensemble d'outils Python pour **modéliser, résoudre et visualiser des problèmes d'IA classiques** (traversée de rivière, Die Hard, tri de wagons…) à l'aide du solveur de contraintes **Talos** et de graphes d'états représentés en XML.

---

## 📁 Structure du projet

```
projetIA/
├── interface.py     # Générateur interactif de fichiers XML Talos
├── sol.py           # Résolution via Talos + export des solutions en PNG
├── converter.py     # Convertisseur bidirectionnel XML ↔ DOT (Graphviz)
├── prompt.txt       # Prompt système pour génération de XML via LLM
├── DieHard.xml      # Exemple : problème des cruches (Die Hard)
├── lsc.xml          # Exemple : loup, salade, chèvre (traversée de rivière)
└── Wagons.xml       # Exemple : tri de wagons
```

---

## 🔧 Prérequis

- **Python 3.8+**
- **Java** (pour exécuter le solveur Talos)
- **Graphviz** (commande `dot` disponible dans le PATH)
- Le fichier JAR du solveur : `talosExamples-0.4.1-SNAPSHOT-jar-with-dependencies.jar` (à placer dans le même répertoire)

### Installation des dépendances Python

Les modules utilisés (`xml.etree.ElementTree`, `re`, `subprocess`, `collections`) font partie de la bibliothèque standard Python — aucune installation supplémentaire requise.

### Installation de Graphviz

```bash
# Ubuntu / Debian
sudo apt install graphviz

# macOS
brew install graphviz

# Windows
# Télécharger depuis https://graphviz.org/download/
```

---

## 🚀 Utilisation

### 1. `interface.py` — Générer un fichier XML interactif

Permet de définir un problème (variables, domaines, états interdits, initial et final) en mode interactif, et génère le fichier XML Talos correspondant.

```bash
python interface.py
```

L'outil détecte automatiquement la présence d'une variable `B` (bateau) pour adapter la logique de voisinage au problème de traversée de rivière.

---

### 2. `sol.py` — Résoudre un problème et visualiser les solutions

Lance le solveur Talos sur un fichier XML, extrait les chemins solutions et génère une image PNG par solution avec le graphe d'états mis en évidence.

```bash
python sol.py <fichier.xml>
```

**Exemple :**
```bash
python sol.py DieHard.xml
```

Les fichiers `solution_1.png`, `solution_2.png`, etc. sont générés dans le répertoire courant.

---

### 3. `converter.py` — Convertir entre XML et DOT

Convertisseur bidirectionnel entre le format XML Talos et le format DOT (Graphviz).

```bash
# XML → DOT
python converter.py xtd <fichier.xml> [sortie.dot]

# DOT → XML
python converter.py dtx <fichier.dot> [sortie.xml]
```

**Exemple :**
```bash
python converter.py xtd DieHard.xml DieHard.dot
```

Les états initiaux apparaissent en **bleu clair**, les états finaux en **vert clair**.

---

## 📄 Exemples fournis

| Fichier        | Problème                          | Variables            |
|----------------|-----------------------------------|----------------------|
| `DieHard.xml`  | Die Hard — cruches de 5L et 3L    | G (grand), D (droit) |
| `lsc.xml`      | Loup, Salade, Chèvre — traversée  | L, S, C, B (bateau)  |
| `Wagons.xml`   | Tri de wagons sur voie de garage  | Positions des wagons |

---

## 📊 Format XML Talos

Les fichiers XML suivent le format attendu par le solveur Talos :

```xml
<?xml version="1.0" encoding="UTF-8" standalone="no"?>
<instance format="Talos">
  <values>
    <valmatrix id="transitions">
      <data>état_source  état_destination</data>
      ...
    </valmatrix>
  </values>
  <variables>
    <var id="iX">valeur_initiale</var>
    <var id="fX">valeur_finale</var>
    <var id="X" type="int extensional">domaine</var>
  </variables>
  <variables>
    <vararray id="state">X Y Z</vararray>
    <vararray id="initial">iX iY iZ</vararray>
    <vararray id="final">fX fY fZ</vararray>
  </variables>
</instance>
```

---

## 📜 Licence

Projet académique — libre d'utilisation à des fins pédagogiques.

## 🎓 Contexte du projet

Ce projet a été réalisé dans le cadre de la **L2 Informatique**, pour le module **Concepts d’Intelligence Artificielle**.

📅 **Période de réalisation :** de **mars 2025 à mai 2025**.

