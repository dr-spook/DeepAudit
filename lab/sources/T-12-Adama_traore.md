# Prouver une anomalie et éviter les faux positifs

- **Tâche** : T-12 | fait
- **Auteur** : Adama_traore
- **Date** : 2026-12-18
- **Type** : doc officielle + test perso
- **Référence** : pages consultées le 2026-12-18.
  - Google Engineering Practices, *What to look for in a code review* : https://google.github.io/eng-practices/review/reviewer/looking-for.html
  - Google Engineering Practices, *The Standard of Code Review* : https://google.github.io/eng-practices/review/reviewer/standard.html
  - CodeQL, *Metadata for CodeQL queries* (`@precision`) : https://codeql.github.com/docs/writing-codeql-queries/metadata-for-codeql-queries/
  - Bandit, *CLI confidence levels* (`LOW`, `MEDIUM`, `HIGH`) : https://bandit.readthedocs.io/en/latest/man/bandit.html
  - SonarSource, *Managing Security Hotspots* (revue humaine vs vulnérabilité confirmée) : https://docs.sonarsource.com/sonarqube-server/user-guide/security-hotspots.md

## Ce qu'il faut retenir

### 1. Les règles de preuve (7 règles, en moins de 10 lignes)

1. **Citer le code exact** : aucune anomalie sans `fichier:ligne` et extrait réellement lu (jamais de mémoire ni d'après un simple nom de fichier).
2. **Suivre le chemin d'exécution** : remonter de l'entrée (route, formulaire, cron) jusqu'au calcul ou à la requête finale avant de conclure.
3. **Chercher le contre-exemple** : vérifier les helpers appelés, middlewares, validations amont, workflows CI et appels dynamiques qui pourraient rendre le code sain.
4. **Ne pas généraliser un motif** : un motif suspect trouvé dans un fichier (ex. `|| défaut`) doit être vérifié occurrence par occurrence.
5. **Distinguer code mort et entrée invisible** : avant de dire « inutilisé », chercher `crontab`, `.github/workflows/`, webhooks, réflexion et concaténations de noms (voir T-03).
6. **Séparer gravité et confiance** : l'impact potentiel (T-01) ne doit jamais gonfler le niveau de certitude, ni l'inverse.
7. **Silence sur le non-lu** : ce qui n'a pas été ouvert ou vérifié va dans la couverture (« non vérifié »), jamais dans les anomalies.

### 2. Échelle de confiance à 3 niveaux (avec critère vérifiable)

Les analyseurs statiques sérieux séparent la gravité de la précision ou confiance — par exemple `@precision` (`very-high`, `high`, `medium`, `low`) dans CodeQL *(source : CodeQL docs)*, `--confidence-level` (`HIGH`, `MEDIUM`, `LOW`) dans Bandit *(source : Bandit CLI)*, et les points à confirmer (*Security Hotspots*) distincts des vulnérabilités dans SonarQube *(source : SonarSource)*. DeepAudit retient 3 niveaux vérifiables :

| Niveau | Critère vérifiable obligatoire | Traitement dans le rapport |
|---|---|---|
| **Certain** | Chemin complet lu de bout en bout sans garde ni contre-exemple possible **OU** reproduit par exécution (test/script affichant l'écart attendu vs observé). | Signalé comme fait prouvé ; compte directement dans le verdict de livraison (T-29). |
| **Probable** | Preuve statique directe (`fichier:ligne`) d'un défaut ou d'une absence de référence, mais un facteur non observable en statique subsiste (appel dynamique possible, config externe absente, environnement non lancé). | Signalé avec la raison exacte du doute et comment lever l'ambiguïté (comme exigé dans `B-dr-spook-preuves-confiance`). |
| **À vérifier** | Indice indirect seulement (alerte d'outil à faible précision, chaîne d'appel interrompue par un appel opaque ou une dépendance non lue, cas limite plausible non tracé). | Signalé à part comme point de contrôle humain ; ne bloque pas seul un verdict sans confirmation. |

### 3. Quand et comment confirmer par les tests ou un petit script

En revue de code, Google recommande de vérifier le comportement réel dès que la lecture seule laisse un doute, notamment sur les effets visibles ou les cas limites *(source : Google Engineering Practices, looking-for)*.

- **Quand exécuter :** uniquement si la lecture statique laisse l'anomalie à **Probable** ou **À vérifier** (bug de calcul silencieux, race condition, route/requête SQL douteuse, test vert suspect). Inutile pour un secret commité en dur ou une balise HTML manifestement non fermée.
- **Comment confirmer en 3 étapes :**
  1. **Lire puis lancer les tests existants** : si la suite passe alors que le bug existe, vérifier les assertions (test creux, T-25) avant de conclure.
  2. **Écrire un mini-script jetable hors du projet** : charger uniquement le module ciblé avec des données fictives en mémoire et afficher `attendu` vs `observé` (le code de sortie ou la sortie console sert de preuve pour passer à **Certain**).
  3. **Respecter les 10 règles d'isolation de T-31** : demander l'accord utilisateur sur la commande exacte, ne jamais charger le `.env` réel ni toucher à la production, couper le réseau (`--network none` sous Docker), puis supprimer le script temporaire.

## Ce que j'ai testé moi-même

- **Date** : 2026-12-18 sur le cas `lab/cas/Adama_traore-securite/projet/` (`T-32`).
- **Preuve vs contre-exemple en Python (lecture + mini-script en mémoire `:memory:`)** :
  - *Piège à faux positif (`/summary`, `handlers/invoices.py:19-29`)* : sans suivre l'appel dans `db.py:65-73`, l'endpoint ressemble à une lecture par `id`. Le suivi de flux puis l'appel direct `db.get_invoice_for_owner(conn, 101, 2)` (utilisateur 2 demandant la facture 101 de l'utilisateur 1) retourne `None` → **faux positif éliminé**.
  - *Vrai positif (`GET /api/invoices/<id>`, `handlers/invoices.py:9-16`)* : la requête sans `owner_id` exécutée en mémoire retourne `{'id': 101, 'owner_id': 1, 'reference': 'FAC-2026-001', 'amount_cents': 4900}` → anomalie promue de **Probable** à **Certain**.

## Doutes et limites

- **Équilibre faux positifs / faux négatifs** : exiger un niveau *Certain* pour tout signalement ferait rater les défauts dynamiques ou multi-services ; l'échelle à 3 niveaux évite ce biais à condition de ne jamais compter *À vérifier* comme bug avéré.
- **Temps d'exécution des preuves** : un mini-script isolé n'est pertinent que sur les anomalies majeures ou critiques restées *Probable* après lecture.

## Droits

Reformulé à partir des documentations officielles citées (citations courtes uniquement), complété par essai local en mémoire sur un cas du dépôt.
- Google Engineering Practices : licence CC-BY 3.0 (dépôt `google/eng-practices`).
- CodeQL docs / Bandit / SonarQube docs : documentations publiques consultées en ligne.
