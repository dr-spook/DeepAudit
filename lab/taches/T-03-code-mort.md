# T-03 · Détecter le code mort, par écosystème

- **Statut** : fait
- **Preneur** : Adama_traore
- **Priorité** : haute
- **Besoins liés** : B-dr-spook-code-mort, B-dr-spook-universel
- **Profil** : connaître un écosystème suffit, plusieurs personnes peuvent compléter

## La question

Quels outils détectent le code mort (fonctions, imports, routes, fichiers) dans les écosystèmes courants, et comment faire quand aucun outil n'est installé ?

## À livrer

`sources/T-03-<pseudo>.md` (modèle `sources/_modele.md`), avec :
- un tableau écosystème → outil → commande → ce qu'il trouve → ses faux positifs ;
- la méthode à la main (par recherche de références) quand l'outil manque ;
- le cas des routes déclarées mais jamais appelées.

## Pistes

- Python : vulture ; JS/TS : knip, ts-prune ; PHP, Go, Java : à chercher ;
- routes : Django `urls.py`, Laravel `routes/`, Express, Next.js (routage par dossiers) ;
- faux positifs : appels dynamiques, réflexion, points d'entrée appelés par un framework ou une tâche planifiée.
- Teste au moins un outil sur un vrai projet et note la version.

## Fini quand

- au moins 5 écosystèmes couverts ;
- au moins un outil testé pour de vrai.
