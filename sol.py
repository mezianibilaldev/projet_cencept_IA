#!/usr/bin/env python3
import subprocess
import re
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict

def run_talos(xml_file, n=10, print_level=1, crossing_river='false'):
    cmd = [
        'java', '-cp',
        'talosExamples-0.4.1-SNAPSHOT-jar-with-dependencies.jar',
        'StateGraph',
        '-n', str(n),
        '-print', str(print_level),
        '-crossingRiver', crossing_river,
        '-file', xml_file
    ]
    print(f"→ Lancement de Talos : {' '.join(cmd)}")
    r = subprocess.run(cmd, capture_output=True, text=True)
    print("=== SORTIE TALOS ===")
    print(r.stdout)
    if r.returncode != 0:
        print("Erreur Talos :", r.stderr)
        sys.exit(1)
    return r.stdout

def parse_solutions(output):
    """
    Extrait les solutions sous forme de listes d'états génériques.
    On repère le bloc après 'Number of Solutions:' puis chaque ligne
    contenant une suite de '(Var=val ... )' et on regroupe par ligne.
    """
    sols = []
    # On ne garde que les lignes qui commencent par '('
    in_block = False
    for line in output.splitlines():
        if line.strip().startswith("Number of Solutions"):
            in_block = True
            continue
        if in_block:
            line = line.strip()
            if not line:
                break  # fin du bloc
            # on récupère toutes les parenthèses d'une même ligne
            tuples = re.findall(r'\(([^)]+)\)', line)
            if not tuples:
                continue
            path = []
            for tup in tuples:
                # tup ex: "G=0 D=0" ou "L=1 C=0 S=1 B=0"
                state = {}
                for part in tup.split():
                    var, val = part.split('=')
                    state[var] = int(val)
                # on ordonne selon l'ordre d'apparition
                # et on convertit en tuple de valeurs
                ordered = tuple(state[v] for v in state)
                path.append(ordered)
            sols.append(path)
    print(f"→ {len(sols)} chemin(s) solutions détecté(s).")
    return sols

def load_transitions_from_xml(xml_file):
    """
    Lit la section <valmatrix id="transitions"> et reconstruit
    transitions[src] = [dst1, dst2, ...] sans connaissance préalable
    du nombre ou des noms de variables.
    """
    tree = ET.parse(xml_file)
    root = tree.getroot()
    transitions = defaultdict(list)
    for data in root.findall(".//valmatrix[@id='transitions']/data"):
        nums = list(map(int, data.text.strip().split()))
        n = len(nums)//2
        src = tuple(nums[:n])
        dst = tuple(nums[n:])
        transitions[src].append(dst)
    total = sum(len(d) for d in transitions.values())
    print(f"→ {total} transitions chargées.")
    return transitions

def write_dot(transitions, solution, dot_path):
    sol_nodes = set(solution)
    sol_edges = set(zip(solution, solution[1:]))
    with open(dot_path, 'w', encoding='utf-8') as f:
        f.write('digraph G {\n  rankdir=LR;\n')
        # nœuds
        for node in transitions:
            style = 'bold' if node in sol_nodes else 'solid'
            label = "[" + ",".join(map(str,node)) + "]"
            f.write(f'  "{node}" [label="{label}", style={style}];\n')
        # arêtes
        for src, dests in transitions.items():
            for dst in dests:
                if (src,dst) in sol_edges:
                    f.write(f'  "{src}" -> "{dst}" [style=bold, penwidth=2];\n')
                else:
                    f.write(f'  "{src}" -> "{dst}" [style=dashed, color=gray];\n')
        f.write('}\n')

def main(xml_file):
    raw = run_talos(xml_file)
    solutions = parse_solutions(raw)
    if not solutions:
        print("Aucune solution extraite : vérifiez -print ou le format de sortie.")
        return
    transitions = load_transitions_from_xml(xml_file)
    for i, sol in enumerate(solutions, start=1):
        dotf = f"solution_{i}.dot"
        pngf = f"solution_{i}.png"
        write_dot(transitions, sol, dotf)
        subprocess.run(['dot', '-Tpng', dotf, '-o', pngf], check=True)
        print(f"Généré : {pngf}")

if __name__=='__main__':
    if len(sys.argv)!=2:
        print("Usage: python sol.py <fichier.xml>")
        sys.exit(1)
    main(sys.argv[1])
