# Contrats entre front, back et API externes : méthode de croisement pas à pas

- **Tâche** : T-21 | fait
- **Auteur** : dr-spook
- **Date** : 2026-12-17
- **Type** : doc officielle + test perso
- **Référence** : pages consultées le 2026-12-17.
  - OpenAPI :
    - https://schemathesis.readthedocs.io/en/stable/
    - https://github.com/schemathesis/schemathesis
    - https://github.com/apiaryio/dredd (archivé)
    - https://github.com/stoplightio/prism
    - https://github.com/stoplightio/spectral
    - https://redocly.com/docs/cli/commands/lint
    - https://www.oasdiff.com/docs/breaking-changes
    - https://github.com/OpenAPITools/openapi-diff
    - https://openapi-ts.dev/introduction
    - https://github.com/openapi-ts/openapi-typescript/issues/2874 (annonce du 19 sept. 2026)
    - https://orval.dev/
  - GraphQL :
    - https://the-guild.dev/graphql/inspector/docs
    - https://the-guild.dev/graphql/codegen/docs/getting-started
    - https://the-guild.dev/graphql/codegen/docs/config-reference/codegen-config
  - Tests de contrat et types partagés :
    - https://docs.pact.io/
    - https://docs.pact.io/getting_started/what_is_pact_good_for
    - https://docs.pact.io/pact_broker/can_i_deploy
    - https://trpc.io/docs
    - https://ts-rest.com/
  - Lister les routes :
    - https://github.com/AlbertoFdzM/express-list-endpoints
    - https://fastapi.tiangolo.com/how-to/extending-openapi/
    - https://django-extensions.readthedocs.io/en/latest/command_extensions.html
    - https://laravel.com/docs/12.x/routing
    - https://guides.rubyonrails.org/routing.html
    - https://nextjs.org/docs/app/api-reference/file-conventions/route
  - Appels externes :
    - https://developer.mozilla.org/en-US/docs/Web/API/Window/fetch
    - https://developer.mozilla.org/en-US/docs/Web/API/AbortSignal/timeout_static
    - https://github.com/nodejs/undici/blob/main/docs/docs/api/Client.md
    - https://github.com/axios/axios
    - https://requests.readthedocs.io/en/latest/user/advanced/
    - https://www.python-httpx.org/advanced/timeouts/
    - https://docs.stripe.com/api/idempotent_requests
    - https://docs.stripe.com/error-low-level
    - https://docs.stripe.com/api/versioning
    - https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Status/429
    - https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Retry-After
    - https://www.rfc-editor.org/rfc/rfc9745.html
    - https://www.rfc-editor.org/rfc/rfc8594.html
    - https://docs.github.com/en/rest/about-the-rest-api/api-versions
  - Études :
    - [Revue] Wittern et al., ICSE 2017 : https://arxiv.org/abs/1702.03906
    - [Revue] Serbout et Pautasso, ICWE 2024 : https://design.inf.usi.ch/node/405
    - [Revue] Li et al., ICWS 2013 : https://ieeexplore.ieee.org/abstract/document/6649592 (lu via le résumé indexé)
    - [Préprint] Hatfield-Dodds et Dygalo : https://arxiv.org/abs/2112.10328
    - [Rapport technique] Espinha et al. : https://arxiv.org/abs/1407.4266

## Ce qu'il faut retenir

### 1. Pourquoi c'est un bug silencieux

Un contrat cassé ne fait souvent **aucune erreur visible** :
- `fetch` ne rejette pas sa promesse sur une 404 ou une 500 *(MDN)* ;
- un champ absent de la réponse donne `undefined`, que le front affiche ou ignore ;
- un champ mal nommé dans la requête est ignoré par le back.

Dans mon test, le front « change » la puissance souscrite d'un client avec `PUT`, alors que le back n'accepte que `PATCH`. Le back répond 404, le front ne vérifie pas la réponse, et **la puissance reste à 6 kVA sans que personne le voie**. C'est le bug de la puissance souscrite du porteur (T-16), avec une cause différente.

Les API évoluent souvent sans prévenir. Sur 3 075 API web, 1 970 ont livré au moins un changement cassant dans une version mineure ou un correctif *(Serbout et Pautasso, ICWE 2024, [Revue])*.

### 2. La méthode de croisement, pas à pas

**Étape 1 : lister les routes du back** (méthode + chemin + champs lus + champs renvoyés).
- Par la **lecture du code**, sans rien exécuter :
  - Express : `app|router.(get|post|put|patch|delete)("chemin")` ;
  - Next.js App Router : fichiers `app/**/route.(js|ts)` et leurs exports `GET`, `POST`… ;
  - FastAPI : décorateurs `@app.get(...)`.
  - Pour chaque route, noter les champs lus (`req.body.X`, `request.json()["X"]`, modèle Pydantic) et les clés renvoyées.
- Par les **outils du framework** quand on peut charger l'appli (avec accord) :
  - `express-list-endpoints` : Express 4 seulement, pas encore compatible avec Express 5 ;
  - FastAPI `app.openapi()` ;
  - Django `manage.py show_urls` (django-extensions) ;
  - Laravel `php artisan route:list` ;
  - Rails `bin/rails routes`.

**Étape 2 : lister les appels du front** (méthode + chemin + champs envoyés + champs lus dans la réponse + gestion d'erreur).
- Chercher `fetch(`, `axios.get|post|…(`, `$http`, `ky`, `useFetch`, `HttpClient`, ainsi que les clients générés.
- Pour `fetch`, la méthode est dans l'option `method:` ; par défaut, c'est GET.

**Étape 3 : normaliser les chemins.**
- `/api/clients/${id}`, `/api/clients/:id` et `/api/clients/{id}` deviennent tous `/api/clients/{}`.
- Retirer la query string et le préfixe de base (`baseURL`, variable `API_URL`).
- **Sans cette étape, chaque URL avec un paramètre devient un faux positif.**

**Étape 4 : croiser et classer.**

| Constat | Ce qu'il signifie | Gravité par défaut |
|---|---|---|
| Appel du front sans route au back | Route absente ou **renommée** : chercher une route au nom proche (`/api/tarifs` face à `/api/v2/tarifs`) | majeure (la fonction ne marche pas) |
| Même chemin, **méthode différente** | PUT d'un côté, PATCH de l'autre : 404 ou 405 | majeure, **critique** si l'échec est silencieux sur une donnée métier |
| Champ envoyé jamais lu, ou champ lu jamais envoyé | Nom divergent (`montant` face à `montantCentimes`, `puissanceKva` face à `puissance_kva`) | majeure |
| Champ lu dans la réponse et absent de la réponse | `data.items` alors que le back renvoie `results` : affiche `undefined` ou une liste vide | majeure |
| Réponse jamais vérifiée | Ni `res.ok` / `status`, ni `try/catch` : les erreurs 4xx et 5xx passent en silence | majeure sur une écriture, mineure sur une lecture |
| Route du back jamais appelée | Code mort, ou **route sensible oubliée** (`/api/admin/export` sans contrôle d'accès : voir T-15) | mineure, critique si la route expose des données |

**Étape 5 : comparer à la spec quand elle existe** (OpenAPI, GraphQL).
- Il faut comparer **trois sources** : le front, le back et la spec. **Ne jamais supposer que le back a raison.** Dans mon test, la spec était d'accord avec le front et c'est le back qui avait évolué. DeepAudit signale la divergence et demande **laquelle fait foi**.
- Outils :
  - **Spectral** ou **Redocly CLI** pour vérifier que la spec est valide ;
  - **oasdiff** pour comparer deux versions de la spec. J'ai lancé la v1.46.0 en conteneur : `oasdiff checks changelog` liste 815 règles, dont 375 de niveau `error`, c'est-à-dire cassantes. **openapi-diff** ne gère que OpenAPI 3.0 d'après son README ; la prise en charge de 3.1 est en cours, avec des tickets ouverts n° 947 à 953 ;
  - **GraphQL Inspector** : `validate` vérifie les requêtes du front contre le schéma sans rien exécuter, `diff` classe les changements cassants.

**Étape 6 : prouver par exécution** (avec accord, voir T-31).
- Démarrer le back, puis **rejouer chaque appel du front tel quel** : même méthode, même chemin, même corps. Noter le code HTTP et les clés réellement présentes dans la réponse.
- **Schemathesis** génère des requêtes à partir de la spec et trouve les 500, les réponses hors schéma et les accès aux objets d'autrui. Il **crée, modifie et supprime des données** : jamais en production.
- **Prism** en mode `proxy` vérifie chaque échange contre la spec.
- **À ne plus recommander** :
  - Dredd, archivé depuis novembre 2024 ;
  - ts-rest, archivé en octobre 2026, dernière version stable 3.52.1 de mars 2025 ;
  - openapi-typescript, **figé depuis le 19 septembre 2026, correctifs de sécurité compris**. Le mainteneur demande de migrer, sans nommer de remplaçant (ticket n° 2874).

**Étape 7 : la prévention, à recommander dans le rapport.**
- Générer des clients typés à partir de la spec avec un générateur maintenu, comme Orval ou partager les types (tRPC) : un écart devient une **erreur de compilation**.
- Les tests de contrat **Pact** conviennent quand les deux côtés sont maîtrisés. Ils ne conviennent pas aux API publiques.

### 3. Les appels aux API externes

| Contrôle | Pourquoi | Recette |
|---|---|---|
| **Délai d'attente** | axios a un timeout de `0` par défaut, c'est-à-dire infini ; Python `requests` n'a « pas de timeout par défaut » et peut bloquer « for minutes or more » ; httpx coupe après 5 s. Pour `fetch`, aucun délai standard dans le navigateur ; sous Node, undici coupe la connexion après 10 s, puis attend jusqu'à 300 s les en-têtes et 300 s entre deux morceaux du corps. Toujours passer `AbortSignal.timeout(ms)` | Chercher les appels vers une URL absolue (`https://`) sans `timeout`, `AbortSignal` ni `signal:`. ruff `S113` le fait en Python (voir T-11) |
| **Codes d'erreur** | `fetch` ne rejette pas sur 4xx et 5xx | Exiger un test de `res.ok` ou de `status` |
| **429 et Retry-After** | Dépassement de débit : attendre la durée indiquée | Chercher la gestion de 429 et de `Retry-After` ; sinon, signaler un risque de blocage en charge |
| **Nouvel essai et idempotence** | Réessayer un POST de paiement peut le faire deux fois | Un POST vers un service de paiement doit porter une clé d'idempotence (`Idempotency-Key` chez Stripe). Après une 500, l'issue est indéterminée : réconcilier avant de réessayer |
| **Version d'API figée** | Une API qui évolue peut casser le client | Chercher une version figée (`Stripe-Version`, `X-GitHub-Api-Version`, `/v1/` dans l'URL). GitHub renvoie **410 Gone** pour une version qui n'est plus supportée |
| **Signaux de dépréciation** | L'API prévient avant de couper | Les en-têtes `Deprecation` (RFC 9745) et `Sunset` (RFC 8594) peuvent être lus dans les réponses pendant un essai réel ; le code les ignore presque toujours |

## Ce que j'ai testé moi-même

Le 2026-12-17, sous Windows 11, avec Node 24.18 et Express 4. J'ai construit un **petit projet piégé** de facturation : un back Express de 6 routes, un front de 8 fonctions (`fetch` et `axios`) et une spec OpenAPI. Il contient **10 incohérences plantées** et **un piège à faux positif** : les URL avec paramètre (`${id}` face à `:id`).

J'ai écrit un **script de croisement** de 118 lignes en Python, qui suit les étapes 1 à 4 par simple lecture du code (expressions régulières, sans rien exécuter), puis un **script de rejeu** qui démarre le back et rejoue chaque appel du front (étape 6).

| # | Incohérence plantée | Croisement par lecture | Rejeu réel |
|---|---|---|---|
| 1 | Front lit `data.items`, back renvoie `results` | ✅ | ✅ 200 mais `items` absent |
| 2 | Front lit `client.puissance`, back renvoie `puissanceKva` | ⚠️ signalé **pour une mauvaise raison** : le back fait `res.json(c)`, une variable, donc la lecture ne voit que l'objet d'erreur 404 | ✅ 200 mais `puissance` absent |
| 3 | Front en PUT, back en PATCH | ✅ « la route existe mais en GET, PATCH » | ✅ **404, et la puissance reste à 6** |
| 4 | Front envoie `puissanceKva`, back lit `puissance_kva` | ✅ (et **1 faux positif** : `kva`, une valeur prise pour un nom de champ) | — (masqué par le 404) |
| 5 | Front envoie `montant`, back exige `montantCentimes` | ✅ | ✅ **422** « clientId et montantCentimes requis » |
| 6 | Erreur 422 non gérée par le front | ✅ | ✅ |
| 7 | `/api/tarifs` renommée `/api/v2/tarifs` | ✅ « route proche, renommée ? » | ✅ 404 |
| 8 | Route `/api/admin/export` jamais appelée et sans contrôle d'accès | ✅ route orpheline | — |
| 9 | Appel externe `fetch` sans timeout ni test de statut | ✅ | — (non appelé) |
| 10 | Appel externe `axios` sans timeout (défaut 0 = infini) | ✅ | — (non appelé) |
| piège | `/api/clients/${id}` face à `/api/clients/:id` | ✅ **pas de faux positif** grâce à la normalisation | ✅ |
| spec | La spec documente `PUT`, `/api/tarifs` et `items` | — | ✅ comparaison spec/back : 2 opérations de la spec absentes du back, 4 routes du back absentes de la spec. **La spec est d'accord avec le front, pas avec le back** |

**Résultat** :
- la lecture seule trouve les 10 incohérences, dont **1 pour une mauvaise raison**, et produit **1 faux positif** ;
- le rejeu confirme chaque cas qu'il peut atteindre et **donne la vraie cause**. Par exemple, l'`id` absent après la création de facture vient du 422, pas d'une clé mal nommée.
- `express-list-endpoints`, en chargeant l'appli, liste **les mêmes 6 routes** que la lecture : pour Express 4, la lecture des routes est fiable.

**Leçon pour DeepAudit** : la lecture suffit à **trouver** les pistes. Pour les **champs de réponse**, elle se trompe dès que le back renvoie une variable plutôt qu'un objet écrit en dur. Le rejeu des appels, ou à défaut la lecture du modèle de données, est nécessaire avant d'affirmer.

### Le script de croisement (annexe, pour la création du skill)

Les extraits clés, en Python. Ce sont des heuristiques : à adapter par framework.

```python
# Routes du back (Express)
re.finditer(r"\b(?:app|router)\.(get|post|put|patch|delete)\(\s*[\"'`]([^\"'`]+)[\"'`]", src)
# Appels du front (fetch / axios)
re.finditer(r"\b(fetch|axios\.(get|post|put|patch|delete))\(\s*[\"'`]([^\"'`]+)[\"'`]", src)
# Normalisation des chemins : ${id}, :id et {id} deviennent {}
def norm(c):
    c = c.split("?")[0]
    c = re.sub(r"\$\{[^}]+\}", "{}", c)
    c = re.sub(r":[A-Za-z_]\w*", "{}", c)
    c = re.sub(r"\{[^}]+\}", "{}", c)
    return c.rstrip("/") or "/"
# Champs lus par le back, gestion d'erreur et timeout côté front
re.findall(r"req\.body\.(\w+)", corps_du_handler)
re.search(r"\.ok\b|\.status\b|catch\s*\(|try\s*\{", corps_de_la_fonction)
re.search(r"timeout|AbortSignal|signal:", corps_de_la_fonction)
```

## Doutes et limites

- Le test ne porte que sur **Express + fetch/axios**. Les recettes pour FastAPI, Django, Laravel, Rails, Next.js et GraphQL viennent de la doc et n'ont pas été lancées ici.
- Mon script repose sur des **expressions régulières**. Il ne voit pas :
  - les URL construites dans des variables (`API_URL + "/clients"`) ;
  - les clients générés ;
  - les routeurs montés sur un préfixe (`app.use("/api", router)`) ;
  - les corps de requête construits en plusieurs étapes.
  
  Sur un vrai projet, il faut résoudre le préfixe de base et lire les cas restants.
- La **méthode de rejeu** exécute le back. Elle doit tourner sur une base de test, jamais sur des données réelles, et seulement avec accord (T-31). Schemathesis prévient lui-même qu'il crée et supprime des données.
- Non vérifié sur la page officielle ⚠️ :
  - la validation par défaut dans GraphQL Code Generator.
- Vérifié après une relecture croisée par une autre IA :
  - les délais d'undici dans sa doc officielle ;
  - l'option `--json` de `route:list` ;
  - l'archivage de ts-rest ;
  - l'annonce d'openapi-typescript.
  
  Deux affirmations de cette relecture se sont révélées fausses :
  - aucune version bêta d'openapi-diff ne gère 3.1 (dernière version : 2.1.7, README « v3.0 ») ;
  - le mainteneur d'openapi-typescript ne recommande ni Orval ni hey-api.
- Les chiffres de Wittern et al. (ICSE 2017) mesurent la précision d'un vérificateur statique sur des appels à des API **publiques** décrites par une spec : 96 % pour l'URL et la méthode, 88 % pour le corps. Ce n'est pas un taux d'erreurs dans les projets.
- Les recherches documentaires ont été faites avec un assistant IA et résumées. Les citations doivent être relues sur la page avant toute reprise mot pour mot.

## Droits

Reformulé, citations courtes seulement. Le projet piégé et les scripts sont écrits pour ce lab et ne contiennent aucun code de client.
