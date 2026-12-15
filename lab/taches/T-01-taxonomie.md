# T-01 · Classer les anomalies et leur gravité

- **Statut** : fait
- **Preneur** : Adama_traore
- **Priorité** : haute
- **Besoins liés** : tous
- **Profil** : débutant ok

## La question

Quelles familles d'anomalies DeepAudit doit-il chercher, et comment fixer la gravité de chacune (critique, majeure, mineure, nettoyage) de façon que deux audits du même projet donnent le même classement ?

## À livrer

`sources/T-01-<pseudo>.md` (modèle `sources/_modele.md`), avec :
- une liste de familles, chacune avec une définition d'une ligne et deux exemples ;
- une échelle de gravité avec un critère clair par niveau.

## Pistes

- classifications de défauts publiées (IEEE 1044, Orthogonal Defect Classification d'IBM), catégories de SonarQube, CWE pour la partie sécurité ;
- partir des 14 familles du brief : les confirmer, les compléter, les fusionner si besoin.

## Fini quand

- chaque besoin du lab entre dans une famille ;
- l'échelle de gravité tient en 5 lignes.
