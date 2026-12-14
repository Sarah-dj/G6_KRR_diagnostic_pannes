# KRR — Projet G6 : système expert de diagnostic des pannes informatiques
# Rendu 4 (jalon de la séance 4) : prototype de raisonnement
#
# Membres : Mohamed JOURFI, Omar BOUCHENTOUF, Sarah DJEMOUAI, Aboubekrin MOHAMED SALEM
#
# Point de départ : KRR_S3_moteur_chainage_avant.py (Rim Mazhoud Khouaja).
# Ce que nous avons changé :
#   1. Les faits et les règles sont ceux de notre projet (18 règles Datalog).
#   2. Comparaisons numériques (>=, <=, <, !=) comme prédicats prédéfinis,
#      pour écrire des seuils (température >= 90, signal <= -75...).
#   3. Module d'explication : chaque fait déduit est affiché avec la règle
#      utilisée et les faits qui l'ont déclenchée.
#   4. Chaînage avant itération par itération, comme au § 2.2 du cours :
#      à chaque itération on n'utilise que les faits présents au début.
#   5. En plus : un chaînage arrière qui construit l'arbre de preuve d'un but.
#
# Pour lancer : python G6_moteur_chainage.py

# ---------------------------------------------------------------------------
# Base de faits : un cas concret (parc de 2 salles)
# Un fait = un tuple (prédicat, arguments...)
# ---------------------------------------------------------------------------
faits = {
    # Les objets
    ("Ordinateur", "pc1"), ("Ordinateur", "pc2"), ("Ordinateur", "pc3"),
    ("Ordinateur", "pc4"), ("Ordinateur", "pc5"), ("Ordinateur", "pc6"),
    ("Routeur", "routeur_salle1"), ("Routeur", "routeur_salle2"),

    # pc1 : aucune réaction, voyant éteint ; prise testée, voyant du chargeur éteint
    ("AppuiSansReaction", "pc1"), ("VoyantAlimEteint", "pc1"),
    ("PriseTesteeOK", "pc1"), ("VoyantChargeurEteint", "pc1"),
    # pc2 : aucune réaction, voyant éteint, mais voyant du chargeur allumé
    ("AppuiSansReaction", "pc2"), ("VoyantAlimEteint", "pc2"), ("VoyantChargeurAllume", "pc2"),
    # pc3 : autonomie de 8 min ; processeur à 95 °C et ventilateur à 0 tr/min
    ("FonctionneSurSecteur", "pc3"), ("AutonomieMinutes", "pc3", 8),
    ("TemperatureCPU", "pc3", 95), ("VentilateurRPM", "pc3", 0),
    # pc4 : 92 °C, ventilateur à 4800 tr/min, poussière, processeur à 97 %
    ("TemperatureCPU", "pc4", 92), ("VentilateurRPM", "pc4", 4800),
    ("PoussiereVisible", "pc4"), ("UsageCPU", "pc4", 97),
    # pc7 : chargeur à 68 °C, la charge se coupe 4 fois par heure (cas de test de A4)
    ("Ordinateur", "pc7"), ("TemperatureChargeur", "pc7", 68), ("CoupuresChargeParHeure", "pc7", 4),

    # Salle 1 : pc5 et pc6 sur routeur_salle1, imprimante derrière un switch
    ("ConnecteA", "pc5", "routeur_salle1"), ("ConnecteA", "pc6", "routeur_salle1"),
    ("ConnecteA", "switch1", "routeur_salle1"), ("ConnecteA", "imprimante1", "switch1"),
    ("PingEchoue", "pc5"), ("PingEchoue", "pc6"), ("VoyantInternetRouge", "routeur_salle1"),

    # Salle 2 : portable1 échoue au ping alors que tablette1 le réussit
    ("ConnecteA", "portable1", "routeur_salle2"), ("ConnecteA", "tablette1", "routeur_salle2"),
    ("PingEchoue", "portable1"), ("PingReussi", "tablette1"), ("ErreurCarteReseau", "portable1"),
    # tablette1 : signal de -82 dBm, 4 déconnexions par heure
    ("SignalWifiDBm", "tablette1", -82), ("DeconnexionsParHeure", "tablette1", 4),

    # Table des remèdes (connaissance du domaine, pas une observation)
    ("Remede", "chargeur_defectueux", "remplacer_chargeur"),
    ("Remede", "circuit_alim_interne", "intervention_technicien"),
    ("Remede", "batterie_usee", "remplacer_batterie"),
    ("Remede", "ventilateur_defaillant", "remplacer_ventilateur"),
    ("Remede", "encrassement", "nettoyer_aerations"),
    ("Remede", "surcharge_processeur", "fermer_applications_gourmandes"),
    ("Remede", "coupure_fai", "contacter_fai"),
    ("Remede", "pilote_wifi", "mettre_a_jour_pilote_wifi"),
    ("Remede", "signal_faible", "rapprocher_du_routeur"),
}
faits_initiaux = set(faits)

# ---------------------------------------------------------------------------
# Base de règles : (nom, conclusion, conditions). Majuscule = variable.
# Les conditions (">=", "T", 90) etc. sont des comparaisons prédéfinies.
# ---------------------------------------------------------------------------
regles = [
    # Domaine A — Alimentation
    ("A1", ("Suspecte", "X", "probleme_alimentation"),
           [("Ordinateur", "X"), ("AppuiSansReaction", "X"), ("VoyantAlimEteint", "X")]),
    ("A2", ("Suspecte", "X", "chargeur_defectueux"),
           [("Suspecte", "X", "probleme_alimentation"), ("PriseTesteeOK", "X"),
            ("VoyantChargeurEteint", "X")]),
    ("A3", ("Suspecte", "X", "circuit_alim_interne"),
           [("Suspecte", "X", "probleme_alimentation"), ("VoyantChargeurAllume", "X")]),
    ("A4", ("Suspecte", "X", "chargeur_defectueux"),
           [("Ordinateur", "X"), ("TemperatureChargeur", "X", "T"), (">=", "T", 60),
            ("CoupuresChargeParHeure", "X", "N"), (">=", "N", 3)]),
    ("A5", ("Suspecte", "X", "batterie_usee"),
           [("Ordinateur", "X"), ("FonctionneSurSecteur", "X"),
            ("AutonomieMinutes", "X", "M"), ("<", "M", 15)]),
    # Domaine B — Surchauffe
    ("B1", ("Suspecte", "X", "surchauffe"),
           [("Ordinateur", "X"), ("TemperatureCPU", "X", "T"), (">=", "T", 90)]),
    ("B2", ("Suspecte", "X", "ventilateur_defaillant"),
           [("Suspecte", "X", "surchauffe"), ("VentilateurRPM", "X", 0)]),
    ("B3", ("Suspecte", "X", "encrassement"),
           [("Suspecte", "X", "surchauffe"), ("VentilateurRPM", "X", "V"), (">=", "V", 4000),
            ("PoussiereVisible", "X")]),
    ("B4", ("Suspecte", "X", "surcharge_processeur"),
           [("Suspecte", "X", "surchauffe"), ("UsageCPU", "X", "U"), (">=", "U", 90)]),
    # Domaine C — Réseau et routeur (plusieurs objets)
    ("C1", ("Suspecte", "R", "panne_acces_internet"),
           [("Routeur", "R"), ("ConnecteA", "A", "R"), ("ConnecteA", "B", "R"), ("!=", "A", "B"),
            ("PingEchoue", "A"), ("PingEchoue", "B")]),
    ("C2", ("Suspecte", "R", "coupure_fai"),
           [("Suspecte", "R", "panne_acces_internet"), ("VoyantInternetRouge", "R")]),
    ("C3", ("Suspecte", "A", "config_reseau_locale"),
           [("ConnecteA", "A", "R"), ("PingEchoue", "A"), ("ConnecteA", "B", "R"),
            ("PingReussi", "B")]),
    ("C4", ("Suspecte", "A", "pilote_wifi"),
           [("Suspecte", "A", "config_reseau_locale"), ("ErreurCarteReseau", "A")]),
    ("C5", ("Suspecte", "A", "signal_faible"),
           [("SignalWifiDBm", "A", "S"), ("<=", "S", -75),
            ("DeconnexionsParHeure", "A", "N"), (">=", "N", 3)]),
    # Domaine D — Dépendances réseau (règle récursive) et impact
    ("D1", ("DependDe", "X", "Y"), [("ConnecteA", "X", "Y")]),
    ("D2", ("DependDe", "X", "Z"), [("ConnecteA", "X", "Y"), ("DependDe", "Y", "Z")]),
    ("D3", ("Impacte", "A", "R"), [("DependDe", "A", "R"), ("Suspecte", "R", "coupure_fai")]),
    # Étage recommandation (règle générique)
    ("R1", ("Recommande", "X", "Act"), [("Suspecte", "X", "C"), ("Remede", "C", "Act")]),
]

COMPARAISONS = {
    ">=": lambda a, b: a >= b, "<=": lambda a, b: a <= b,
    "<": lambda a, b: a < b, ">": lambda a, b: a > b, "!=": lambda a, b: a != b,
}


def est_variable(t):
    return isinstance(t, str) and t[0].isupper()


# ---------------------------------------------------------------------------
# Unification (motif de règle contre fait clos) — comme dans le moteur fourni
# ---------------------------------------------------------------------------
def unifier(motif, fait, valeurs):
    if motif[0] != fait[0] or len(motif) != len(fait):
        return None
    valeurs = dict(valeurs)
    for m, f in zip(motif[1:], fait[1:]):
        if est_variable(m):                       # m est une variable
            if valeurs.setdefault(m, f) != f:
                return None
        elif m != f:                              # m est une constante
            return None
    return valeurs


def satisfaire(conds, valeurs, base, utilises=()):
    """Toutes les façons de satisfaire les conditions avec les faits de `base`.
    Renvoie aussi les faits utilisés (pour l'explication)."""
    if not conds:
        yield valeurs, list(utilises)
        return
    c = conds[0]
    if c[0] in COMPARAISONS:                      # comparaison prédéfinie
        a, b = (valeurs.get(t, t) for t in c[1:])
        if not (est_variable(a) or est_variable(b)) and COMPARAISONS[c[0]](a, b):
            yield from satisfaire(conds[1:], valeurs, base, utilises)
        return
    for fait in base:
        v2 = unifier(c, fait, valeurs)
        if v2 is not None:
            yield from satisfaire(conds[1:], v2, base, utilises + (fait,))


# ---------------------------------------------------------------------------
# Chaînage avant, avec explication
# ---------------------------------------------------------------------------
origine = {}        # fait déduit -> (règle, faits déclencheurs)
substitution = {}   # fait déduit -> (itération, valeurs des variables)


def chainage_avant(afficher=True):
    iteration = 0
    while True:
        iteration += 1
        base = sorted(faits, key=repr)            # faits présents au début de l'itération
        nouveaux = []
        for nom, concl, conds in regles:
            for valeurs, utilises in satisfaire(conds, {}, base):
                f = tuple(valeurs.get(t, t) for t in concl)
                if f not in faits and f not in [n[0] for n in nouveaux]:
                    nouveaux.append((f, nom, utilises, valeurs))
        if not nouveaux:
            if afficher:
                print(f"\nItération {iteration} : aucun fait nouveau — point fixe atteint.")
            return iteration
        if afficher:
            print(f"\n--- Itération {iteration} ---")
        for f, nom, utilises, valeurs in nouveaux:
            faits.add(f)
            origine[f] = (nom, utilises)
            substitution[f] = (iteration, valeurs)
            if afficher:
                print(f"Déduit : {f} — par {nom}, à partir de {utilises}")


def pourquoi(fait, niveau=0):
    """Module d'explication : remonte la chaîne des règles jusqu'aux faits observés."""
    retrait = "    " * niveau
    if fait in origine:
        nom, utilises = origine[fait]
        print(f"{retrait}{fait}  <- {nom}")
        for u in utilises:
            pourquoi(u, niveau + 1)
    else:
        print(f"{retrait}{fait}  (fait de la base)")


# ---------------------------------------------------------------------------
# Chaînage arrière : du but vers les faits, avec arbre de preuve
# (unification dans les deux sens, variables des règles renommées à chaque usage)
# ---------------------------------------------------------------------------
def valeur(t, s):
    while est_variable(t) and t in s:
        t = s[t]
    return t


def unifier2(a, b, s):
    if a[0] != b[0] or len(a) != len(b):
        return None
    s = dict(s)
    for x, y in zip(a[1:], b[1:]):
        x, y = valeur(x, s), valeur(y, s)
        if x == y:
            continue
        if est_variable(x):
            s[x] = y
        elif est_variable(y):
            s[y] = x
        else:
            return None
    return s


compteur = [0]


def renommer(regle):
    compteur[0] += 1
    k = compteur[0]
    r = lambda at: tuple([at[0]] + [f"{t}_{k}" if est_variable(t) else t for t in at[1:]])
    nom, concl, conds = regle
    return nom, r(concl), [r(c) for c in conds]


consultes = set()


def prouver(buts, s, profondeur=0):
    """Génère (substitution, arbres de preuve) pour la liste de buts."""
    if not buts:
        yield s, []
        return
    if profondeur > 30:
        return
    but, reste = buts[0], buts[1:]
    if but[0] in COMPARAISONS:
        a, b = valeur(but[1], s), valeur(but[2], s)
        if not (est_variable(a) or est_variable(b)) and COMPARAISONS[but[0]](a, b):
            for s2, arbres in prouver(reste, s, profondeur):
                yield s2, [(but, "comparaison", [])] + arbres
        return
    for f in sorted(faits_initiaux, key=repr):    # 1) le but est-il un fait connu ?
        s1 = unifier2(but, f, s)
        if s1 is not None:
            consultes.add(f)
            for s2, arbres in prouver(reste, s1, profondeur):
                yield s2, [(but, "fait connu", [])] + arbres
    for regle in regles:                          # 2) une règle conclut-elle le but ?
        nom, concl, conds = renommer(regle)
        s1 = unifier2(but, concl, s)
        if s1 is not None:
            for s2, sous_arbres in prouver(conds, s1, profondeur + 1):
                for s3, arbres in prouver(reste, s2, profondeur):
                    yield s3, [(but, nom, sous_arbres)] + arbres


def clos(at, s):
    return tuple([at[0]] + [valeur(t, s) for t in at[1:]])


def afficher_arbre(arbre, s, niveau=0):
    but, comment, enfants = arbre
    texte = f"{comment} s'applique" if comment not in ("fait connu", "comparaison") else comment + " ✓"
    print(f"  {niveau:<7} {'  ' * niveau}{clos(but, s)}   — {texte}")
    for e in enfants:
        afficher_arbre(e, s, niveau + 1)


def chainage_arriere(but):
    print(f"\nBut : {but} ?")
    consultes.clear()
    for s, arbres in prouver([but], {}):
        print(f"  Niveau  Sous-but   — comment on l'établit")
        afficher_arbre(arbres[0], s)
        print(f"  Le but est démontré : {clos(but, s)}")
        print(f"  Faits de la base consultés : {len(consultes)} sur {len(faits_initiaux)}")
        return clos(but, s)
    print("  Échec : le but n'est pas déductible (ce qui ne veut pas dire qu'il est faux).")
    return None


# ---------------------------------------------------------------------------
# Programme principal
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    print("=" * 78)
    print(f"CHAÎNAGE AVANT — {len(faits_initiaux)} faits de départ, {len(regles)} règles")
    print("=" * 78)
    n = chainage_avant()
    deduits = len(faits) - len(faits_initiaux)
    print(f"\nTotal : {len(faits_initiaux)} faits de départ + {deduits} faits déduits "
          f"= {len(faits)} faits, en {n - 1} itérations utiles.")

    print("\n" + "=" * 78)
    print("Q1 — Cause probable de la panne de chaque appareil")
    print("=" * 78)
    for f in sorted(f for f in faits if f[0] == "Suspecte"):
        print("  ", f)

    print("\n" + "=" * 78)
    print("Q2 — Actions recommandées")
    print("=" * 78)
    for f in sorted(f for f in faits if f[0] == "Recommande"):
        print("  ", f)

    print("\n" + "=" * 78)
    print("Q3 — Pourquoi ? (module d'explication)")
    print("=" * 78)
    pourquoi(("Recommande", "pc1", "remplacer_chargeur"))
    print()
    pourquoi(("Impacte", "imprimante1", "routeur_salle1"))

    print("\n" + "=" * 78)
    print("Q4 — Appareils touchés par la coupure du fournisseur (règle récursive D2)")
    print("=" * 78)
    for f in sorted(f for f in faits if f[0] == "Impacte"):
        print("  ", f)

    print("\n" + "=" * 78)
    print("Q5 — Équipements qui nécessitent un technicien")
    print("=" * 78)
    for f in sorted(f for f in faits if f[0] == "Recommande" and f[2] == "intervention_technicien"):
        print("  ", f[1])

    print("\n" + "=" * 78)
    print("CHAÎNAGE ARRIÈRE — arbre de preuve")
    print("=" * 78)
    chainage_arriere(("Recommande", "pc1", "Act"))
    chainage_arriere(("Impacte", "imprimante1", "routeur_salle1"))
    chainage_arriere(("Recommande", "routeur_salle2", "Act"))
