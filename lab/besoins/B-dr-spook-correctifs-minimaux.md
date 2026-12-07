# DeepAudit doit proposer le plus petit correctif possible, sans rien modifier sans accord

- **Proposé par** : dr-spook
- **Date** : 2026-12-07
- **Type** : contrainte
- **Lien** : —

## Pourquoi

Un audit qui réécrit tout crée de nouveaux bugs. Principe repris de Ponytail : le meilleur code est celui qu'on n'écrit pas.

## Exemple concret

Pour un import inutile, le correctif proposé est « supprimer la ligne 3 », pas « refactoriser le module ».
