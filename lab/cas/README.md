# Cas de test

Un cas = un **petit projet piégé** dont on connaît les anomalies à l'avance. C'est avec eux qu'on prouvera que DeepAudit trouve les vrais bugs et n'en invente pas.

## Structure

```
cas/<pseudo>-<mot-clé>/
├── projet/        le mini-projet (quelques fichiers suffisent)
└── attendus.md    la liste des anomalies plantées
```

`attendus.md`, une ligne par anomalie :

| # | Fichier:ligne | Famille | Gravité | Ce que DeepAudit doit dire |
|---|---|---|---|---|
| 1 | `app/billing.py:42` | logique métier | critique | le calcul lit l'ancienne valeur de la puissance |

Ajoute aussi 1 ou 2 **pièges à faux positif** : du code qui a l'air mort ou faux mais qui est correct (une route appelée dynamiquement, par exemple). DeepAudit ne doit pas les signaler.

## Règles

- **Petit et réaliste** : 3 à 20 fichiers. Pas de code de client, pas de secret réel, même faux mais crédible : écris `CLE_FACTICE`.
- **Pendant un test, le skill ne voit jamais `attendus.md`.** On copie seulement `projet/` dans un dossier à part, on lance DeepAudit, puis on compare son rapport avec `attendus.md`.
- Varie les stacks : on vise au moins trois langages ou frameworks différents.
