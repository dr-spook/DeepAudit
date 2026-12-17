# T-29 · Verdict de livraison et audit de suivi

- **Statut** : pris
- **Preneur** : FranckAlain00
- **Priorité** : normale
- **Besoins liés** : B-dr-spook-verdict, B-dr-spook-audit-suivi
- **Profil** : débutant ok

## La question

Comment passer d'une liste d'anomalies à un verdict (livrable, avec réserves, pas livrable), et comment comparer deux audits du même projet ?

## À livrer

`sources/T-29-<pseudo>.md` (modèle `sources/_modele.md`), avec :
- des règles de verdict simples et reproductibles (par exemple : une anomalie critique certaine = pas livrable) ;
- une façon d'identifier une anomalie d'un audit à l'autre (même si les numéros de ligne changent) ;
- le format du rapport de suivi : réglé, restant, nouveau.

## Pistes

- « quality gates » de SonarQube ;
- comparaison de résultats SARIF.

## Fini quand

- règles de verdict en 5 lignes ;
- méthode de comparaison décrite.
