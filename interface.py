#!/usr/bin/env python3
from itertools import product
from collections import deque, defaultdict

def get_int(msg):
    while True:
        try:
            return int(input(msg).strip())
        except ValueError:
            print("→ veuillez entrer un entier valide")

def get_str(msg):
    return input(msg).strip()

def get_list_int(msg):
    while True:
        try:
            return [int(x) for x in input(msg).split()]
        except ValueError:
            print("→ veuillez entrer des entiers séparés par espaces")


def definir_probleme():
    nom = get_str("\nNom du problème (sans .xml) : ")
    n = get_int("Nombre de variables d'état : ")
    var_names = []
    domaines = {}
    for i in range(n):
        vn = get_str(f"  Nom de la variable #{i+1} : ")
        var_names.append(vn)
        domaines[vn] = get_list_int(f"    Domaine de {vn} (ex: 0 1 2) : ")

    # Détection automatique du bateau si une variable s'appelle 'B'
    bateau = 'B' if 'B' in var_names else None

    print("\n-- État initial --")
    initial = { v: get_int(f"    {v} = ") for v in var_names }
    print("-- État final --")
    final   = { v: get_int(f"    {v} = ") for v in var_names }

    interdits = set()
    if get_str("\nVoulez-vous spécifier des états interdits ? (O/N) : ").upper() == 'O':
        m = get_int("Nombre d'états interdits : ")
        for j in range(m):
            st = tuple(get_int(f"    {vn} = ") for vn in var_names)
            interdits.add(st)

    # Génération du voisinage
    def voisins(etat):
        if bateau:
            # traversée vide
            s = etat.copy()
            s[bateau] = 1 - s[bateau]
            yield s
            # traversée avec un passager
            for var in var_names:
                if var == bateau:
                    continue
                if etat[var] == etat[bateau]:
                    t = etat.copy()
                    t[bateau] = 1 - t[bateau]
                    t[var]    = 1 - t[var]
                    yield t
        else:
            # modification d'une variable à la fois
            for var in var_names:
                for val in domaines[var]:
                    if etat[var] == val:
                        continue
                    t = etat.copy()
                    t[var] = val
                    yield t

    # Construction de la table de transitions
    table = defaultdict(list)
    vu = set()
    cle_init = tuple(initial[v] for v in var_names)
    vu.add(cle_init)
    file = deque([initial])

    while file:
        s = file.popleft()
        src = tuple(s[v] for v in var_names)
        for nb in voisins(s):
            dst = tuple(nb[v] for v in var_names)
            if dst in interdits:
                continue
            table[src].append(dst)
            if dst not in vu:
                vu.add(dst)
                file.append(nb)

    # Écriture du XML Talos
    fichier = f"{nom}.xml"
    with open(fichier, 'w', encoding='utf-8') as f:
        f.write('<?xml version="1.0" encoding="UTF-8" standalone="no"?>\n')
        f.write('<instance format="Talos">\n')
        f.write('  <values>\n')
        f.write('    <valmatrix id="transitions">\n')
        for src, dests in table.items():
            for dst in dests:
                ligne = ' '.join(map(str, src)) + '  ' + ' '.join(map(str, dst))
                f.write(f"      <data>{ligne}</data>\n")
        f.write('    </valmatrix>\n')
        f.write('  </values>\n\n')
        f.write('  <variables>\n')
        for vn in var_names:
            f.write(f'    <var id="i{vn}">{initial[vn]}</var>\n')
        for vn in var_names:
            f.write(f'    <var id="f{vn}">{final[vn]}</var>\n')
        for vn in var_names:
            vals = ' '.join(map(str, domaines[vn]))
            f.write(f'    <var id="{vn}" type="int extensional">{vals}</var>\n')
        f.write('  </variables>\n\n')
        f.write('  <variables>\n')
        f.write('    <vararray id="state">' + ' '.join(var_names) + '</vararray>\n')
        f.write('    <vararray id="initial">' + ' '.join('i'+vn for vn in var_names) + '</vararray>\n')
        f.write('    <vararray id="final">'   + ' '.join('f'+vn for vn in var_names) + '</vararray>\n')
        f.write('  </variables>\n')
        f.write('</instance>\n')

    print(f"\nFichier généré : {fichier}")


def main():
    print("=== Générateur de transitions Talos générique ===")
    while True:
        definir_probleme()
        if get_str("\nAutre problème ? (O/N) : ").upper() != 'O':
            print("Fin.")
            break

if __name__ == '__main__':
    main()
