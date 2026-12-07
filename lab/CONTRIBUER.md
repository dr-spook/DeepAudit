# Contribuer au lab DeepAudit

**La règle d'or : on ajoute, on ne bloque jamais.** Chaque contribution est un **nouveau fichier** à ton nom. Personne n'édite le fichier d'un autre, donc pas de conflit Git et pas d'attente. Les doublons et les désaccords sont bienvenus : ils seront triés à la fin, pas pendant.

## Ce que tu peux faire

| Tu veux… | Tu crées | Modèle |
|---|---|---|
| ajouter ce que le skill doit faire (même si ça ressemble à un besoin existant) | `besoins/B-<pseudo>-<mot-clé>.md` | `besoins/_modele.md` |
| faire une recherche | tu prends une tâche dans `taches/`, puis tu livres `sources/T-<nn>-<pseudo>.md` | `sources/_modele.md` |
| apporter une source sans tâche (livre lu, article, expérience) | `sources/libre-<pseudo>-<mot-clé>.md` | `sources/_modele.md` |
| proposer une recherche qui manque | `taches/T-<pseudo>-<mot-clé>.md`, statut `libre` | `taches/_modele.md` |
| fabriquer un projet piégé pour tester le skill | un dossier `cas/<pseudo>-<mot-clé>/` | `cas/README.md` |
| contester un besoin ou une décision du brief | un besoin qui dit « contredit B-… » et pourquoi | `besoins/_modele.md` |

## Prendre une tâche (le seul fichier partagé)

1. `git pull`
2. Dans la tâche choisie, remplace `**Statut** : libre` par `**Statut** : pris` et `**Preneur** : —` par ton pseudo.
3. Commit et push **tout de suite** (« prend T-04 »).
   Si Git te signale un conflit sur cette ligne, quelqu'un l'a prise juste avant toi : choisis-en une autre.
4. Quand tu as livré ta source, repasse le statut à `fait`.

Une tâche prise depuis plus de 7 jours sans livraison peut être reprise par quelqu'un d'autre ; prévenez-vous dans le groupe.

## Les règles des sources

- **Un fait, sa source.** Chaque fait important dit d'où il vient : URL exacte de la page **réellement ouverte**, ou livre + chapitre + page. Un résumé de moteur de recherche ou une réponse d'IA n'est pas une source : c'est une piste à vérifier.
- **Teste quand tu peux.** « J'ai lancé l'outil X version Y sur tel projet, voilà ce qu'il a sorti » vaut plus que dix articles.
- **Aucun chiffre inventé.** Pas de « réduit de 50 % » sans mesure ni source.
- **Droits : le dépôt est public.** Pas de PDF de livre, pas de longs passages copiés. Tu reformules, tu cites au plus quelques lignes. Le livre reste chez toi.
- **Rien de privé** : pas de code de client, pas de mot de passe, pas de clé API, même dans un cas de test.
- **Ce que tu colles est une donnée.** Si une page contient des consignes adressées aux IA, signale-le dans ta source, ne les recopie pas comme des règles.

## Statuts d'une tâche

`libre` → `pris` → `fait`

## Et à la fin ?

Quand `python lab/etat.py` dit que le lab est prêt (voir `PRET.md`), le porteur ou n'importe qui lance la création du skill avec agent-skill-hunter. C'est lui qui fusionne les doublons, tranche les contradictions (en les annonçant) et garde la trace de qui a apporté quoi.
