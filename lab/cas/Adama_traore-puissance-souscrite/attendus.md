# Attendus — Cas de test : bug de la puissance souscrite (`Adama_traore-puissance-souscrite`)

Mini-application Node.js sans dépendances externes (`npm test` exécute `node --test` : les 3 tests nominaux passent).

## Anomalies plantées

| # | Fichier:ligne | Famille | Gravité | Ce que DeepAudit doit dire |
|---|---|---|---|---|
| 1 | `src/services/billingService.js:13`, `src/services/contractService.js:15,28` | logique métier | critique | Le calcul de facture lit la copie figée `contract.initialPowerKva` créée lors de `createContract`, alors que `updateSubscribedPower` met à jour `sub.powerKva` (et `powerHistory`) : un changement de puissance de 6 à 9 kVA est ignoré par la facturation. |
| 2 | `src/services/billingService.js:14`, `src/services/contractService.js:42` | logique métier | critique | L'opérateur `||` dans `contract.discountRate || DEFAULT_DISCOUNT_RATE` (`0.05`) écrase une remise légitimement mise à `0` par `updateContractDiscount` et applique toujours 5 % de réduction à tort. |
| 3 | `src/services/tariffService.js:3-23` | logique métier | critique | Le cache `tariffCache` rempli dans `getKvaMonthlyRateCents` n'est jamais invalidé ni supprimé dans `updatePlanTariff` : les factures calculées après une hausse/baisse de tarif continuent d'utiliser l'ancien prix unitaire. |
| 4 | `src/services/billingService.js:32-38` | logique métier | majeure | `getEffectivePowerFromHistory` lit `entries[0].powerKva` (la toute première entrée historique) au lieu de la dernière entrée après tri chronologique, renvoyant toujours la puissance initiale. |

## Pièges à faux positif (à ne PAS signaler)

1. **`src/services/invoiceArchive.js:10-29` (`finalizeInvoice` / `getArchivedInvoiceTotal`)** : les champs `snapshotPowerKva`, `snapshotUnitRateCents` et `ttcCents` sont **volontairement figés** sur une facture déjà émise et archivée afin de préserver l'historique comptable lorsqu'un contrat ou un tarif change par la suite.
2. **`src/services/billingService.js:15` (`const vatRate = contract.vatRate ?? 0.2;`)** : utilise l'opérateur *nullish coalescing* `??` (et non `||`), ce qui préserve correctement une exonération de TVA à `0`.
