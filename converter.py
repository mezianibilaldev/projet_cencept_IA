import xml.etree.ElementTree as ET  # pour parser et construire des arbres XML
import re  # pour les expressions régulières sur le contenu DOT
import sys  # pour accéder aux arguments en ligne de commande

class StateGraphConverter:
    def __init__(self):
        # Liste des noms de variables d'état (ex. ['L','C','S','B'])
        self.state_vars = []
        # Liste des transitions : chacun est un tuple (from_state, to_state)
        self.transitions = []
        # Dictionnaire des états rencontrés : clé = "0-1-1-0", valeur = ('0','1','1','0')
        self.states = {}
        # Tuples (valeurs) représentant l'état initial et l'état final
        self.initial_state = None
        self.final_state = None

    def load_xml(self, xml_file):
        """Charge le XML, extrait variables, états init/final et transitions"""
        tree = ET.parse(xml_file)        # Parse le fichier XML
        root = tree.getroot()            # Récupère l'élément racine
        
        # Recherche des variables d'état dans <vararray id="state">
        state_array = root.find(".//vararray[@id='state']")
        if state_array is not None:
            # Texte comme "L C S B", on split pour obtenir la liste
            self.state_vars = state_array.text.split()
        
        # Recherche des définitions d'état initial et final
        initial_array = root.find(".//vararray[@id='initial']")
        final_array   = root.find(".//vararray[@id='final']")
        
        if initial_array is not None and final_array is not None:
            # Récupère les IDs des variables initiales et finales
            initial_vars = initial_array.text.split()
            final_vars   = final_array.text.split()
            
            initial_values = []  # valeurs lues pour l'état initial
            final_values   = []  # valeurs lues pour l'état final
            
            # Pour chaque ID initial, lire <var id="iX"> et stocker la valeur
            for var in initial_vars:
                var_element = root.find(f".//var[@id='{var}']")
                if var_element is not None:
                    initial_values.append(var_element.text)
            # Même principe pour l'état final
            for var in final_vars:
                var_element = root.find(f".//var[@id='{var}']")
                if var_element is not None:
                    final_values.append(var_element.text)
            
            # Convertit en tuples pour faciliter les comparaisons
            self.initial_state = tuple(initial_values)
            self.final_state   = tuple(final_values)
        
        # Recherche de la matrice de transitions <valmatrix id="transitions">
        transitions_matrix = root.find(".//valmatrix[@id='transitions']")
        if transitions_matrix is not None:
            data_elements = transitions_matrix.findall("data")  # toutes les lignes
            
            # Parcourt chaque ligne de transition
            for data in data_elements:
                # Ex «1 0 1 1 0 1 0 0» ; split sur les espaces
                values = data.text.strip().split()
                # Vérifie que la ligne contient 2*N valeurs
                if len(values) == len(self.state_vars) * 2:
                    # Découpe en état "from" et état "to"
                    from_state = tuple(values[:len(self.state_vars)])
                    to_state   = tuple(values[len(self.state_vars):])
                    # Ajoute la transition
                    self.transitions.append((from_state, to_state))
                    # Enregistre les états dans le dictionnaire
                    key_from = "-".join(from_state)
                    key_to   = "-".join(to_state)
                    self.states[key_from] = from_state
                    self.states[key_to]   = to_state
        
        return self  # permet le chaînage

    def to_dot(self, output_file=None):
        """Génère le texte au format Graphviz DOT"""
        dot_content = ["digraph StateGraph {"]  # en-tête du graphe
        
        # Création des nœuds (états)
        for key, vals in self.states.items():
            # label du nœud : "L=0 C=1 S=1 B=0"
            label = " ".join([f"{var}={val}" for var, val in zip(self.state_vars, vals)])
            node_style = ""
            # Si état initial, on colore en bleu clair
            if vals == self.initial_state:
                node_style = ", style=filled, fillcolor=lightblue"
            # Si état final, on colore en vert clair
            elif vals == self.final_state:
                node_style = ", style=filled, fillcolor=lightgreen"
            # Ligne DOT : "clé" [label="...", style=..., fillcolor=...];
            dot_content.append(f'    "{key}" [label="{label}"{node_style}];')
        
        # Création des arêtes (transitions)
        for frm, to in self.transitions:
            kf = "-".join(frm)
            kt = "-".join(to)
            dot_content.append(f'    "{kf}" -> "{kt}";')
        
        dot_content.append("}")  # fin du graphe
        result = "\n".join(dot_content)
        
        # Écriture sur fichier si demandé
        if output_file:
            with open(output_file, 'w') as f:
                f.write(result)
        return result

    def load_dot(self, dot_file):
        """Lit un fichier DOT pour reconstituer l'objet interne"""
        with open(dot_file, 'r') as f:
            text = f.read()  # récupère tout le contenu
        # Réinitialise les listes et dictionnaires
        self.transitions = []
        self.states = {}
        self.state_vars = []
        
        # Extrait tous les labels "..." et récupère le premier pour les variables
        labels = re.findall(r'label="([^\"]+)"', text)
        if labels:
            first = labels[0]
            for part in first.split():
                var, _ = part.split('=')
                self.state_vars.append(var)
        
        # Extrait chaque définition de nœud : "clé" [attributs];
        node_pattern = r'"([^\"]+)"\s*\[([^\]]+)\];'
        for key, attrs in re.findall(node_pattern, text):
            # Trouve le label="..." dans attrs
            lm = re.search(r'label="([^\"]+)"', attrs)
            if not lm:
                continue
            lbl = lm.group(1)
            vals = []
            # pour chaque "VAR=VAL", récupère VAL
            for part in lbl.split():
                _, v = part.split('=')
                vals.append(v)
            state = tuple(vals)
            self.states[key] = state
            # Reconnaît état initial / final selon fillcolor
            if 'fillcolor=lightblue' in attrs:
                self.initial_state = state
            elif 'fillcolor=lightgreen' in attrs:
                self.final_state   = state
        
        # Extrait les transitions "X" -> "Y"
        for frm, to in re.findall(r'"([^\"]+)"\s*->\s*"([^\"]+)"', text):
            if frm in self.states and to in self.states:
                self.transitions.append((self.states[frm], self.states[to]))
        
        # Affiche un résumé pour vérification
        print(f"Parsed DOT with {len(self.states)} states, {len(self.transitions)} transitions")
        return self

    def to_xml(self, output_file=None):
        """Génère un XML Talos à partir des données internes"""
        root = ET.Element("instance", format="Talos")
        # Section <values><valmatrix id="transitions">...
        vals = ET.SubElement(root, "values")
        vm = ET.SubElement(vals, "valmatrix", id="transitions")
        for frm, to in self.transitions:
            data = ET.SubElement(vm, "data")
            data.text = " ".join(frm + to)
        # Premier bloc <variables> : vars init/final et domaines
        varblock = ET.SubElement(root, "variables")
        # Ajout vars initiales/finales
        if self.initial_state and self.final_state:
            for i, v in enumerate(self.state_vars):
                iv = ET.SubElement(varblock, "var", id=f"i{v}")
                iv.text = self.initial_state[i]
            for i, v in enumerate(self.state_vars):
                fv = ET.SubElement(varblock, "var", id=f"f{v}")
                fv.text = self.final_state[i]
        # Calcul dynamique des domaines
        domains = {}
        for state in self.states.values():
            for i, val in enumerate(state):
                var = self.state_vars[i]
                domains.setdefault(var, set()).add(val)
        for var in self.state_vars:
            dom = sorted(domains.get(var, {"0","1"}))
            dv = ET.SubElement(varblock, "var", id=var, type="int extensional")
            dv.text = " ".join(dom)
        # Second bloc <variables> : vararrays
        varblock2 = ET.SubElement(root, "variables")
        sa = ET.SubElement(varblock2, "vararray", id="state")
        sa.text = " ".join(self.state_vars)
        ia = ET.SubElement(varblock2, "vararray", id="initial")
        ia.text = " ".join(f"i{v}" for v in self.state_vars)
        fa = ET.SubElement(varblock2, "vararray", id="final")
        fa.text = " ".join(f"f{v}" for v in self.state_vars)
        # Bloc <constraints> générique
        cons = ET.SubElement(root, "constraints")
        tc = ET.SubElement(cons, "constraint", name="transition")
        sc = ET.SubElement(tc, "scope")
        sc.text = "state initial final transitions"
        # Sérialise en chaîne
        xml_str = '<?xml version="1.0" encoding="UTF-8" standalone="no"?>\n'
        xml_str += ET.tostring(root, encoding='unicode')
        # Écriture si demandé
        if output_file:
            with open(output_file, 'w') as f:
                f.write(xml_str)
        print(f"Generated XML with {len(self.transitions)} transitions and {len(self.state_vars)} variables")
        return xml_str

    def highlight_solution(self, dot_file, solution_path, output_file=None):
        """Surligne un chemin solution dans un fichier DOT existant"""
        # Lecture du DOT
        with open(dot_file, 'r') as f:
            dot_content = f.read()
        sol = set()
        # Construit l'ensemble des transitions du chemin solution
        for i in range(len(solution_path) - 1):
            sol.add((solution_path[i], solution_path[i+1]))
        # Pour chaque état du chemin, modifie l'attribut de nœud en gras et jaune
        for key, state in self.states.items():
            if state in solution_path:
                pattern = f'"{re.escape(key)}"\\s*\\[([^\\]]+)\\]'
                match = re.search(pattern, dot_content)
                if match:
                    attrs = match.group(1)
                    new_attrs = attrs
                    if 'style=' in attrs:
                        new_attrs = re.sub(r'style=[^,\\]]+', 'style=filled,bold', attrs)
                    else:
                        new_attrs += ', style=filled,bold'
                    if 'fillcolor=' not in attrs:
                        new_attrs += ', fillcolor=lightyellow'
                    dot_content = dot_content.replace(match.group(0), f'"{key}" [{new_attrs}]')
        # Pour chaque transition du chemin, modifie l'arête en gras et rouge
        for frm, to in sol:
            kf = "-".join(frm)
            kt = "-".join(to)
            edge_pat = f'"{re.escape(kf)}"\\s*->\\s*"{re.escape(kt)}"(\\s*\\[([^\\]]+)\\])?;'
            em = re.search(edge_pat, dot_content)
            if em:
                attrs = em.group(2) or ''
                if 'style=' in attrs:
                    new_attrs = re.sub(r'style=[^,\\]]+', 'style=bold', attrs)
                else:
                    new_attrs = attrs + ', style=bold'
                if 'color=' not in attrs:
                    new_attrs += ', color=red'
                replacement = f'"{kf}" -> "{kt}" [{new_attrs}];'
                dot_content = dot_content.replace(em.group(0), replacement)
        # Sauvegarde si demandé
        if output_file:
            with open(output_file, 'w') as f:
                f.write(dot_content)
        return dot_content

# Entrée du script lorsqu'il est appelé en ligne de commande
def main():
    if len(sys.argv) < 3:
        print("Usage: python converter.py <command> <input_file> [<output_file>]")
        sys.exit(1)
    command = sys.argv[1]  # 'xtd' ou 'dtx'
    input_file = sys.argv[2]
    output_file = sys.argv[3] if len(sys.argv) > 3 else None
    converter = StateGraphConverter()
    if command == "xtd":
        print(f"Converting {input_file} to DOT...")
        converter.load_xml(input_file).to_dot(output_file)
    elif command == "dtx":
        print(f"Converting {input_file} to XML...")
        converter.load_dot(input_file).to_xml(output_file)
    else:
        print("Unknown command. Use 'xtd' or 'dtx'")
        sys.exit(1)

if __name__ == "__main__":
    main()
