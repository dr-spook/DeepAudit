# DeepAudit doit repérer les erreurs avalées et les appels externes sans filet

- **Proposé par** : dr-spook
- **Date** : 2026-12-07
- **Type** : besoin
- **Lien** : —

## Pourquoi

Une erreur avalée transforme un problème visible en bug silencieux, et un appel sans délai maximal peut bloquer toute l'application.

## Exemple concret

Un `try/except: pass` autour de l'envoi des factures : les échecs disparaissent, personne n'est prévenu.
