"""Ontologie G6 — version projet complète (rendu séance 5), vérifiée avec HermiT."""
from owlready2 import *

IRI = "http://www.ece.fr/krr/g6/diagnostic.owl"
onto = get_ontology(IRI + "#")
fr = lambda t: [locstr(t, "fr")]

with onto:
    # ======================= TBox — hiérarchie (⊑) =======================
    class Equipement(Thing): comment = fr("Tout objet du parc informatique.")
    class Ordinateur(Equipement): pass
    class EquipementReseau(Equipement): pass
    class Routeur(EquipementReseau): pass
    class Switch(EquipementReseau): pass
    class Peripherique(Equipement): pass
    class Imprimante(Peripherique): pass
    class Tablette(Peripherique): pass

    class Panne(Thing): comment = fr("Cause d'un dysfonctionnement (conclusion Suspecte du prototype de règles).")
    class PanneAlimentation(Panne): pass
    class ChargeurDefectueux(PanneAlimentation): comment = fr("Règles A2 et A4.")
    class BatterieUsee(PanneAlimentation): comment = fr("Règle A5.")
    class CircuitAlimInterne(PanneAlimentation): comment = fr("Règle A3.")
    class PanneThermique(Panne): pass
    class VentilateurDefaillant(PanneThermique): comment = fr("Règle B2.")
    class Encrassement(PanneThermique): comment = fr("Règle B3.")
    class SurchargeProcesseur(PanneThermique): comment = fr("Règle B4.")
    class PanneReseau(Panne): pass
    class CoupureFAI(PanneReseau): comment = fr("Règle C2.")
    class PiloteWifi(PanneReseau): comment = fr("Règle C4.")
    class SignalFaible(PanneReseau): comment = fr("Règle C5.")

    class Action(Thing): comment = fr("Remède à une panne (conclusion Recommande du prototype de règles).")
    class Remplacement(Action): comment = fr("Remplacer une pièce : chargeur, batterie, ventilateur.")
    class Reglage(Action): comment = fr("Intervention légère : nettoyage, fermeture d'applications, pilote, déplacement.")
    class AppelExterieur(Action): comment = fr("Faire intervenir quelqu'un d'extérieur : technicien, fournisseur d'accès.")

    # ======================= Rôles =======================
    class aPourPanne(ObjectProperty):
        domain = [Equipement]; range = [Panne]
        comment = fr("Relie un équipement à la panne diagnostiquée (prédicat Suspecte du prototype).")
    class dependDe(ObjectProperty, TransitiveProperty):
        domain = [Equipement]; range = [Equipement]
        comment = fr("Rôle transitif : traduit la règle récursive D2 du prototype.")
    class connecteA(dependDe):
        domain = [Equipement]; range = [Equipement]
        comment = fr("Lien réseau direct ; sous-rôle de dependDe (règle D1).")
    class aPourRemede(ObjectProperty):
        domain = [Panne]; range = [Action]
        comment = fr("Relie une panne à son remède (table Remede du prototype).")

    # ======================= Classes disjointes (Disjoint With) =======================
    AllDisjoint([Equipement, Panne, Action])
    AllDisjoint([Ordinateur, EquipementReseau, Peripherique])
    AllDisjoint([Routeur, Switch]); AllDisjoint([Imprimante, Tablette])
    AllDisjoint([PanneAlimentation, PanneThermique, PanneReseau])
    AllDisjoint([ChargeurDefectueux, BatterieUsee, CircuitAlimInterne])
    AllDisjoint([VentilateurDefaillant, Encrassement, SurchargeProcesseur])
    AllDisjoint([CoupureFAI, PiloteWifi, SignalFaible])
    AllDisjoint([Remplacement, Reglage, AppelExterieur])

    # ======================= Contraintes (⊑ avec ∃ et ∀) =======================
    Panne.is_a.append(aPourRemede.some(Action))                       # K1 : toute panne a un remède
    for c in (ChargeurDefectueux, BatterieUsee, VentilateurDefaillant):
        c.is_a.append(aPourRemede.some(Remplacement))
    for c in (Encrassement, SurchargeProcesseur, PiloteWifi, SignalFaible):
        c.is_a.append(aPourRemede.some(Reglage))
    for c in (CircuitAlimInterne, CoupureFAI):
        c.is_a.append(aPourRemede.some(AppelExterieur))
    Routeur.is_a.append(aPourPanne.only(PanneReseau))                 # ∀ : un routeur n'a que des pannes réseau

    # ======================= Définitions (≡) =======================
    class EquipementEnPanne(Thing):
        equivalent_to = [Equipement & aPourPanne.some(Panne)]
        comment = fr("Q1 — un équipement qui a au moins une panne.")
    class InterventionSurPlace(Thing):
        equivalent_to = [Equipement & aPourPanne.some(PanneAlimentation | PanneThermique)]
        comment = fr("Un équipement dont une panne est matérielle (alimentation ou thermique).")
    class PieceARemplacer(Thing):
        equivalent_to = [Equipement & aPourPanne.some(aPourRemede.some(Remplacement))]
        comment = fr("Q2 — un équipement dont une panne se répare par un remplacement (étage recommandation, règle R1).")
    class BesoinIntervenant(Thing):
        equivalent_to = [Equipement & aPourPanne.some(aPourRemede.some(AppelExterieur))]
        comment = fr("Q5 — un équipement qui demande un technicien ou le fournisseur d'accès.")
    class EquipementImpacte(Thing):
        equivalent_to = [Equipement & dependDe.some(Routeur & aPourPanne.some(CoupureFAI))]
        comment = fr("Q4 — un équipement qui dépend, directement ou non, d'un routeur en coupure (règle D3).")

    # ======================= ABox — le cas concret du prototype =======================
    P = lambda cls, nom: cls(nom)
    routeur_salle1, routeur_salle2 = Routeur("routeur_salle1"), Routeur("routeur_salle2")
    switch1 = Switch("switch1")
    pannes = {
        "pc1": [P(ChargeurDefectueux, "panne_pc1")],
        "pc2": [P(CircuitAlimInterne, "panne_pc2")],
        "pc3": [P(BatterieUsee, "panne_pc3_batterie"), P(VentilateurDefaillant, "panne_pc3_ventilateur")],
        "pc4": [P(Encrassement, "panne_pc4_encrassement"), P(SurchargeProcesseur, "panne_pc4_surcharge")],
        "pc7": [P(ChargeurDefectueux, "panne_pc7")],
    }
    for nom in ["pc1", "pc2", "pc3", "pc4", "pc5", "pc6", "pc7"]:
        Ordinateur(nom, aPourPanne=pannes.get(nom, []))
    routeur_salle1.aPourPanne = [P(CoupureFAI, "panne_routeur1")]
    onto.pc5.connecteA = [routeur_salle1]; onto.pc6.connecteA = [routeur_salle1]
    switch1.connecteA = [routeur_salle1]
    Imprimante("imprimante1", connecteA=[switch1])
    Ordinateur("portable1", connecteA=[routeur_salle2], aPourPanne=[P(PiloteWifi, "panne_portable1")])
    Tablette("tablette1", connecteA=[routeur_salle2], aPourPanne=[P(SignalFaible, "panne_tablette1")])
    AllDifferent(list(onto.individuals()))

onto.metadata.comment = fr("Projet KRR — groupe G6 (Mohamed JOURFI, Omar BOUCHENTOUF, Sarah DJEMOUAI, "
                           "Aboubekrin MOHAMED SALEM). Ontologie du système expert de diagnostic des pannes "
                           "informatiques : équipements, pannes, remèdes. Rendu de la séance 5.")
onto.save(file="G6_diagnostic_pannes.owl", format="rdfxml")
print("Individus :", len(list(onto.individuals())), "| Classes :", len(list(onto.classes())))

# ======================= Vérification avec HermiT =======================
asserted = {i.name: {c.name for c in i.is_a} for i in onto.individuals()}
with onto:
    sync_reasoner_hermit(infer_property_values=True, debug=0)
print("Cohérente.\nClassements déduits :")
for c in [EquipementEnPanne, InterventionSurPlace, PieceARemplacer, BesoinIntervenant, EquipementImpacte]:
    print(f"  {c.name:22}: {sorted(i.name for i in c.instances())}")
print("Inclusions des concepts définis :")
for c in [InterventionSurPlace, PieceARemplacer, BesoinIntervenant, EquipementImpacte]:
    print(f"  {c.name:22} ⊑ {[x.name for x in c.is_a if isinstance(x, ThingClass)]}")
print("imprimante1 dependDe :", [x.name for x in onto.imprimante1.dependDe])
