# T-01 · Classer les anomalies et leur gravité

- **Statut** : libre
- **Preneur** : —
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
- partir des trois familles du brief et voir ce qui manque.

## Fini quand

- chaque besoin du brief entre dans une famille ;
- l'échelle de gravité tient en 5 lignes.
