"""Lance toutes les requêtes du dossier requetes/ sur l'ontologie,
sans inférence, avec inférence RDFS, puis avec inférence OWL RL.
Usage : pip install rdflib owlrl   puis   python lancer_requetes.py"""
from pathlib import Path
from rdflib import Graph
import owlrl

ICI = Path(__file__).parent
TTL = ICI.parent / "02_ontologie" / "G6_diagnostic_pannes.ttl"
court = lambda x: str(x).split("#")[-1] if x is not None else "(vide)"

def charger(semantique=None):
    g = Graph().parse(TTL, format="turtle")
    if semantique:
        owlrl.DeductiveClosure(semantique).expand(g)
    return g

graphes = {"sans inférence": charger(),
           "RDFS": charger(owlrl.RDFS_Semantics),
           "OWL RL": charger(owlrl.OWLRL_Semantics)}
for nom, g in graphes.items():
    print(f"Graphe {nom} : {len(g)} triplets")

for rq in sorted((ICI / "requetes").glob("*.rq")):
    texte = rq.read_text(encoding="utf-8")
    print("\n" + "=" * 70 + f"\n{rq.name} — {texte.splitlines()[0].lstrip('# ')}\n" + "=" * 70)
    for nom, g in graphes.items():
        lignes = sorted({" | ".join(court(v) for v in l) for l in g.query(texte)})
        print(f"  [{nom}] {len(lignes)} ligne(s)" + (" : " + " ; ".join(lignes) if lignes else ""))
