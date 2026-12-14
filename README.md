# Système expert de diagnostic des pannes informatiques — Groupe G6

Projet du module **Knowledge Representation and Reasoning** (MSc 2 IA, ECE Paris, 2026-2027).

**Groupe G6 :** Mohamed JOURFI, Omar BOUCHENTOUF, Sarah DJEMOUAI, Aboubekrin MOHAMED SALEM

Le système diagnostique les pannes d'un parc informatique (ordinateurs, routeurs, switch, périphériques) à partir de faits observés : voyants, mesures, tests ping. Il suspecte une cause, puis recommande une action. La même connaissance est représentée de trois façons, chacune avec son mécanisme d'inférence :

| Dossier | Formalisme | Raisonnement |
|---|---|---|
| `01_regles/` | 18 règles Datalog (logique du premier ordre) | chaînage avant et chaînage arrière en Python |
| `02_ontologie/` | ontologie OWL 2 DL (Description Logics, famille SH) | classification par HermiT (Protégé) |
| `03_sparql/` | graphe RDF (Turtle) | requêtes SPARQL, inférence RDFS / OWL RL, validation SHACL |

## Questions auxquelles le système répond

| | Question | Règles | Ontologie | SPARQL |
|---|---|---|---|---|
| Q1 | Quels équipements sont en panne, et pourquoi ? | `Suspecte(x, cause)` | `EquipementEnPanne` | `02_Q1_…rq` |
| Q2 | Quelle action recommander ? | `Recommande(x, action)` | `PieceARemplacer` | — |
| Q3 | Faut-il intervenir sur place ? | règles A et B | `InterventionSurPlace` | `03_Q3_…rq` |
| Q4 | Quels équipements sont touchés par une coupure du fournisseur ? | D1–D3 (récursive) | `EquipementImpacte` | `04_Q4_…rq` |
| Q5 | Faut-il un technicien ou le fournisseur d'accès ? | `Recommande(x, intervention_technicien)` | `BesoinIntervenant` | — |

Dépôt GitHub : https://github.com/Sarah-dj/G6_KRR_diagnostic_pannes

Rapport final : [`rapport/G6_Rapport_Final_KRR.pdf`](rapport/G6_Rapport_Final_KRR.pdf)

## Lancer le projet

```bash
pip install rdflib owlrl pyshacl          # owlready2 seulement pour reconstruire l'ontologie

# 1. Règles : chaînage avant, explication, chaînage arrière
python 01_regles/moteur_chainage.py

# 2. Ontologie : ouvrir 02_ontologie/G6_diagnostic_pannes.owl dans Protégé 5.6,
#    puis Reasoner > HermiT > Start reasoner (voir captures_protege/)

# 3. SPARQL : toutes les requêtes, sans inférence, RDFS puis OWL RL
python 03_sparql/lancer_requetes.py
```

Le notebook `03_sparql/G6_SPARQL_inference.ipynb` fait la même démonstration dans Google Colab : **Exécution > Tout exécuter**, puis choisir `G6_diagnostic_pannes.ttl`. Il est enregistré avec ses résultats.

## Résultats clés

- **Règles :** 49 faits de départ, 37 faits déduits en 3 itérations. Chaque déduction est affichée avec sa règle et ses faits déclencheurs.
- **Ontologie :** HermiT trouve l'ontologie cohérente et classe 23 individus. Par exemple, `imprimante1` est classée `EquipementImpacte` alors qu'elle n'est reliée qu'au switch (rôle transitif `dependDe`).
- **Inférence en SPARQL :** « toutes les pannes thermiques » renvoie 0 ligne sans inférence et 3 avec RDFS. Q4 renvoie 0, puis 3 (RDFS), puis 4 (OWL RL, transitivité).

## Contenu

```
01_regles/
  moteur_chainage.py        moteur (à partir du moteur fourni en séance 3) + faits + 18 règles
  base_regles.dl            les règles en notation Datalog
  sortie_execution.txt      trace complète d'une exécution
02_ontologie/
  G6_diagnostic_pannes.owl  ontologie OWL (RDF/XML), à ouvrir dans Protégé
  G6_diagnostic_pannes.ttl  la même en Turtle
  construire_ontologie.py   script owlready2 qui génère l'ontologie et la vérifie avec HermiT
03_sparql/
  G6_SPARQL_inference.ipynb notebook Colab (requêtes, inférence, SHACL)
  requetes/*.rq             les requêtes SPARQL
  lancer_requetes.py        exécute toutes les requêtes sans / avec inférence
  resultats_requetes.txt    résultats obtenus
captures_protege/           captures Protégé + HermiT (inférences en jaune, explication)
rapport/                    rapport final (PDF et Word)
```
