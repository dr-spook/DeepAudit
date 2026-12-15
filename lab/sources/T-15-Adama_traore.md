# Contrôles de sécurité : ordre, recettes manuelles, outils optionnels et audit route par route

- **Tâche** : T-15 | fait
- **Auteur** : Adama_traore
- **Date** : 2026-12-15
- **Type** : doc officielle
- **Référence** :
  - OWASP Top 10:2025, consulté le 2026-12-15 : https://top10.owasp.org/2025/
  - OWASP ASVS (Application Security Verification Standard), consulté le 2026-12-15 : https://asvs.owasp.org/
  - OWASP Cheat Sheet Series (IDOR, File Upload, Session Management, SQL Injection, Input Validation, Secrets Management, CORS, Error Handling, SSRF, CSRF), consulté le 2026-12-15 :
    - https://cheatsheetseries.owasp.org/cheatsheets/Insecure_Direct_Object_Reference_Prevention_Cheat_Sheet.html
    - https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html
    - https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html
    - https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html
    - https://cheatsheetseries.owasp.org/cheatsheets/Input_Validation_Cheat_Sheet.html
    - https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html
    - https://cheatsheetseries.owasp.org/cheatsheets/CORS_Security_Cheat_Sheet.html
    - https://cheatsheetseries.owasp.org/cheatsheets/Error_Handling_Cheat_Sheet.html
    - https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html
    - https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html
  - Semgrep CLI Documentation (*Quickstart*, *Local scans*, *Run rules*), consulté le 2026-12-15 : https://docs.semgrep.dev/getting-started/cli.md et https://docs.semgrep.dev/running-rules.md
  - Gitleaks (README officiel), consulté le 2026-12-15 : https://github.com/gitleaks/gitleaks
  - TruffleHog (README officiel), consulté le 2026-12-15 : https://github.com/trufflesecurity/trufflehog

## Ce qu'il faut retenir

### 1. Ordre d'exécution des contrôles dans DeepAudit

Pour limiter le bruit et trouver d'abord ce qui empêche la livraison ou expose immédiatement les données *(aligné sur OWASP Top 10:2025 et la gravité définie en T-01)* :

1. **Secrets & exposition immédiate** : secrets commités, debug actif en production (exposition immédiate dès déploiement).
2. **Contrôle d'accès route par route & injections** : BOLA/IDOR, routes admin non protégées, SQLi, exécution shell, SSTI, upload de fichiers.
3. **Validation serveur, sessions & configuration réseau** : validation manquante côté serveur, cookies/JWT, CORS, XSS, SSRF, cryptographie faible, CSRF.
4. **Dépendances (CVE)** : renvoyé à la tâche dédiée **T-24** (famille F8).

**Règle d'outillage** : DeepAudit exécute d'abord sa méthode manuelle (lecture ciblée + recherches textuelles). Si `semgrep`, `gitleaks` ou `trufflehog` sont présents dans l'environnement, il les utilise en complément pour accélérer le balayage (jamais comme prérequis).

---

### 2. Catalogue de 12 contrôles classés par gravité

#### Gravité CRITIQUE

##### 1. Secrets et identifiants commités *(OWASP Top 10:2025 A04 / A02)*
- **À la main (quoi chercher)** : lister les fichiers sensibles suivis par Git (`git ls-files` sur `.env*`, `*.pem`, `*.key`, `credentials*`, `secrets*`) ; rechercher dans le code les affectations en dur de clés API, tokens (`sk_live_`, `AKIA`, `ghp_`, `xoxb-`), URLs de base avec mot de passe (`postgres://user:pass@`), blocs `-----BEGIN.*PRIVATE KEY-----` et secrets JWT statiques.
- **Outil optionnel** : `gitleaks git` / `gitleaks dir` *(à noter : le dépôt officiel Gitleaks indique être en mode correctifs de sécurité uniquement, avec migration annoncée vers Betterleaks)* ou `trufflehog git --no-verification` / `trufflehog filesystem --no-verification` *(éviter la vérification active en ligne par défaut sur des secrets potentiellement sensibles)*.
- **Faux positifs** : valeurs factices dans `.env.example` ou les tests (`CLE_FACTICE`, `changeme`, `test-secret`), lecture via `process.env` / `os.environ`, clés publiques prévues côté client (ex. Stripe `pk_live_`).

##### 2. Contrôle d'accès manquant sur une route — BOLA/IDOR et élévation de privilèges *(OWASP Top 10:2025 A01)*
- **À la main (quoi chercher)** : toute route prenant un identifiant (`/factures/<id>`, `/users/:id`) qui charge l'objet par `id` seul sans filtrer par l'utilisateur connecté (`user_id = current_user.id`) ni vérifier un rôle ; routes d'administration ou d'export protégées seulement dans le menu front *(voir procédure détaillée §3)*.
- **Outil optionnel** : `semgrep` avec les règles du framework, mais la vérification de propriété métier échappe largement aux scanners génériques.
- **Faux positifs** : ressources volontairement publiques (catalogue), contrôle appliqué en amont par un middleware global / guard / policy (Pundit, NestJS Guard, Django Permissions) qu'il faut lire avant de conclure.

##### 3. Injections (SQL, commandes système, templates SSTI) *(OWASP Top 10:2025 A05)*
- **À la main (quoi chercher)** :
  - *SQL* : concaténation ou interpolation (`f"..."`, `+`, `` `${...}` ``) dans `execute()`, `.raw()`, `$queryRawUnsafe`, `DB::raw`.
  - *Commandes* : `os.system`, `subprocess(..., shell=True)`, `child_process.exec`, `exec`/`shell_exec` recevant une entrée utilisateur.
  - *Templates / Code* : `render_template_string`, `eval()`, `new Function()`, désérialisation non sûre (`pickle.loads`, `yaml.load` sans `SafeLoader`) sur données externes.
- **Outil optionnel** : `semgrep scan --config p/owasp-top-ten --metrics=off` (suivi de flux source → sink ; noter que `--config auto` est refusé avec `--metrics=off`).
- **Faux positifs** : requêtes paramétrées (`?`, `$1`, `%s` passé en argument séparé), noms de colonnes validés par liste blanche stricte, chaînes purement constantes.

##### 4. Mode debug et interfaces d'administration exposés en production *(OWASP Top 10:2025 A02)*
- **À la main (quoi chercher)** : `DEBUG = True` non conditionné à l'environnement, stack traces complètes retournées dans les réponses HTTP (`err.stack`), mots de passe ou comptes admin par défaut dans les seeds/fixtures exécutés en prod, consoles debug/Swagger/GraphQL playground actives sans condition d'environnement.
- **Outil optionnel** : `semgrep`, vérificateurs natifs (`python manage.py check --deploy`).
- **Faux positifs** : configuration exclusivement chargée en dev (`settings/dev.py`, `if process.env.NODE_ENV === 'development'`).

##### 5. Upload de fichiers dangereux *(OWASP Top 10:2025 A01 / A06)*
- **À la main (quoi chercher)** : sauvegarde d'un fichier avec `originalname` / `filename` non assaini (risque de *Path Traversal* `../`), absence de liste blanche d'extensions et de limite de taille côté serveur, fichiers stockés dans un répertoire servi et exécuté directement par le serveur web (`.php`, `.html`, `.svg` avec script).
- **Outil optionnel** : `semgrep` sur `path.join` / écriture disque depuis `req.file` / `request.files`.
- **Faux positifs** : nom régénéré aléatoirement (UUID), stockage sur bucket objet privé hors racine web, en-tête `Content-Disposition: attachment` et contrôle de taille configuré en amont.

---

#### Gravité MAJEURE

##### 6. Validation uniquement côté client et *mass assignment* *(OWASP Top 10:2025 A06)*
- **À la main (quoi chercher)** : formulaires front dotés de contrôles (`required`, `min`, Zod/Yup côté navigateur) alors que la route API lit `req.body` / `request.json` et le passe directement à l'ORM (`User.create(req.body)`, `update(request.all())`) sans schéma de validation serveur ni liste blanche de champs modifiables (`role`, `prix`, `statut`).
- **Outil optionnel** : `semgrep` (règles de *mass assignment*).
- **Faux positifs** : validation effectuée par un middleware/DTO/Serializer global (FastAPI Pydantic, NestJS `ValidationPipe` avec `whitelist: true`, Laravel `FormRequest` `validated()`).

##### 7. CORS trop permissif *(OWASP Top 10:2025 A02)*
- **À la main (quoi chercher)** : `Access-Control-Allow-Origin: *` avec `Access-Control-Allow-Credentials: true` (rejeté par le navigateur ou symptôme de config dangereuse), réflexion aveugle de l'en-tête `Origin` de la requête, ou validation par regex/suffixe faible (ex. `.includes('monsite.com')` contournable par `monsite.com.evil.com`).
- **Outil optionnel** : `semgrep` sur la config CORS (`cors(...)`, `CORS_ALLOWED_ORIGINS`).
- **Faux positifs** : API publique sans cookies ni authentification navigateur nécessitant `*`, ou bloc restreint strictement à l'environnement local.

##### 8. Cookies et gestion de sessions / JWT fragiles *(OWASP Top 10:2025 A07)*
- **À la main (quoi chercher)** : cookies de session ou de token émis sans `HttpOnly`, `Secure` ou `SameSite` ; JWT ou tokens d'auth stockés dans `localStorage`/`sessionStorage` ; absence d'expiration sur les tokens (`expiresIn` manquant) ; lecture de JWT par `jwt.decode()` au lieu de `jwt.verify()` ; secret de signature faible ou codé en dur.
- **Outil optionnel** : `semgrep` (règles cookies et JWT).
- **Faux positifs** : cookies purement fonctionnels (langue, thème UI), ou `Secure: false` activé uniquement quand l'URL locale est en `http://localhost`.

##### 9. XSS et rendu HTML non échappé *(OWASP Top 10:2025 A05)*
- **À la main (quoi chercher)** : `dangerouslySetInnerHTML`, `v-html`, `{!! ... !!}`, `|safe`, `innerHTML =`, `outerHTML =`, `document.write()` recevant du texte issu de la base ou des paramètres URL sans bibliothèque d'assainissement stricte (ex. DOMPurify).
- **Outil optionnel** : `semgrep` (règles XSS spécifiques au framework).
- **Faux positifs** : chaîne 100 % statique écrite dans le code source, ou sortie explicitement nettoyée juste avant rendu par un sanitizer configuré sans balises dangereuses.

##### 10. SSRF et redirections ouvertes *(OWASP Top 10:2025 A01)*
- **À la main (quoi chercher)** : requêtes HTTP serveur (`fetch`, `axios`, `requests.get`, `curl_exec`) dont l'URL vient d'un paramètre utilisateur (webhook, import d'image/URL) sans filtrage des IP privées/loopback/`169.254.169.254` ; `res.redirect(req.query.next)` sans vérification que la cible reste relative ou sur un domaine autorisé.
- **Outil optionnel** : `semgrep` (règles SSRF / open-redirect).
- **Faux positifs** : URL résolue via un identifiant interne pointant vers une liste blanche fixe de domaines externes.

##### 11. Cryptographie faible et aléa prévisible *(OWASP Top 10:2025 A04)*
- **À la main (quoi chercher)** : mots de passe hachés en MD5/SHA-1/SHA-256 nu (au lieu de Argon2id, bcrypt ou scrypt) ; tokens de réinitialisation de mot de passe ou codes secrets générés avec `Math.random()` / `random.randint()` ; désactivation de vérification TLS (`verify=False`, `NODE_TLS_REJECT_UNAUTHORIZED=0`, `rejectUnauthorized: false`).
- **Outil optionnel** : `semgrep`.
- **Faux positifs** : MD5/SHA-1 utilisé uniquement pour un checksum de fichier ou une clé de cache non sécuritaire ; `Math.random()` pour de l'animation ou du tri d'affichage.

---

#### Gravité MINEURE (ou MAJEURE si route sensible exposée)

##### 12. Protection CSRF désactivée et en-têtes HTTP manquants *(OWASP Top 10:2025 A01 / A02)*
- **À la main (quoi chercher)** : routes modifiant des données (`POST/PUT/PATCH/DELETE`) sous authentification par **cookie** avec protection CSRF désactivée (`@csrf_exempt`, désactivation globale) ; absence totale d'en-têtes de sécurité (`helmet`, `SecurityMiddleware`, CSP, `X-Content-Type-Options: nosniff`).
- **Outil optionnel** : `semgrep` / checks natifs de framework.
- **Faux positifs** : API purement *stateless* authentifiée uniquement par header `Authorization: Bearer` (sans cookie), webhooks signés par HMAC, ou en-têtes ajoutés par le reverse-proxy (Nginx/Cloudflare) — auquel cas DeepAudit le note en *à vérifier hors code*.

---

### 3. Contrôle d'accès route par route : méthode pas à pas

Pour ne manquer aucune route type `/factures/<id>` *(besoin `B-dr-spook-securite`)* :

1. **Cartographier tous les points d'entrée** : lister chaque fichier de routage, contrôleur, API REST, resolver GraphQL, Server Action et route RPC/WebSocket.
2. **Lire d'abord les middlewares globaux** : repérer ce qui s'applique par défaut (tout protégé sauf liste blanche, ou tout ouvert sauf annotation) afin d'éviter les faux positifs.
3. **Classer chaque route selon son accès légitime attendu** :
   - *Public* (login, inscription, santé, catalogue public) ;
   - *Authentifié* (actions liées au compte courant `/me`) ;
   - *Propriétaire / Tenant* (accès à une ressource identifiée par `id`, `uuid`, `slug`) ;
   - *Privilégié / Admin* (gestion globale, facturation globale, suppression d'autres utilisateurs).
4. **Vérifier l'authentification effective** : sur toute route non publique, contrôler la présence du middleware/décorateur/guard d'authentification et vérifier qu'aucune exception globale ne la rend accessible anonymement.
5. **Vérifier l'autorisation sur l'objet (BOLA/IDOR)** : si la route reçoit un identifiant (`id` en path, query ou body), tracer jusqu'à la requête base de données et vérifier qu'elle filtre bien sur le propriétaire ou l'organisation (`WHERE id = :id AND user_id = :current_user_id`, ou contrôle explicite `if obj.owner_id != user.id: return 403`).
6. **Vérifier les rôles et champs sensibles** : sur les routes Admin, vérifier le contrôle de rôle côté serveur ; sur les routes de mise à jour (`PUT/PATCH`), vérifier que l'utilisateur ne peut pas modifier un champ sensible (`role`, `is_admin`, `tenant_id`, `price`).
7. **Consigner avec preuve et confiance** : noter `fichier:ligne` de la route et de la requête non filtrée, avec le scénario exact (ex. « utilisateur A lit `/factures/42` de B »), ou indiquer *à vérifier* si l'autorisation dépend d'un décorateur/RLS base de données non visible dans le dépôt.

---

### 4. Ce qu'on laisse aux outils spécialisés (lien avec T-14)

- **Scan exhaustif de tout l'historique Git (milliers de commits)** : laissé à `gitleaks` / `trufflehog` (DeepAudit inspecte l'état courant et les fichiers/commits récents, ou lance ces outils s'ils sont installés).
- **Analyse *taint* inter-fichiers massive sur très gros dépôts** : laissée aux moteurs SAST dédiés (`semgrep`, CodeQL, SonarQube).
- **Base complète des CVE dans les dépendances tierces** : couverte par les outils d'audit de paquets en **T-24** (`npm audit`, `pip-audit`, Trivy, etc.).
- **Tests d'intrusion dynamiques sur serveur en ligne (DAST) et audit réseau/TLS/Pare-feu** : hors périmètre d'un audit statique de code (laissé à OWASP ZAP, Nuclei et à l'audit infra).
- **Valeur propre de DeepAudit** : fonctionner sans aucun outil installé, et surtout détecter les failles de **logique d'autorisation métier** (IDOR/BOLA, validation présente uniquement côté front, contournement d'état) que les scanners à base de motifs manquent régulièrement.

### 5. Motifs `grep` multi-stacks (méthode sans outil externe)

Motifs testés en ligne de commande (`grep -rnE`) pour repérer rapidement les zones à auditer en Python, JS/TS et PHP :

- **Secrets & clés** : `grep -rnE '(AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{20,}|sk_live_|PRIVATE KEY|JWT_SECRET|SECRET_KEY)' .`
- **Injections SQL & commandes** : `grep -rnE '(execute\s*\(\s*f["'\'']|\.raw\(|\$queryRawUnsafe|DB::raw|shell\s*=\s*True|os\.system|child_process\.exec|shell_exec|\beval\()' .`
- **Debug & config** : `grep -rnE '(DEBUG["'\'']?\s*\]?\s*[:=]\s*True|err\.stack|NODE_TLS_REJECT_UNAUTHORIZED|verify\s*=\s*False)' .`
- **Upload, CORS, cookies & XSS** : `grep -rnE '(move_uploaded_file|originalname|cors\(|Access-Control-Allow-Origin|res\.cookie\(|dangerouslySetInnerHTML|v-html|innerHTML\s*=|\|safe)' .`

## Ce que j'ai testé moi-même

Essai exécuté le 2026-12-15 sur un jeu d'essai local de 3 fichiers (Python/Flask, JS/Express, PHP) contenant : un faux GitHub PAT (`ghp_...`), un secret AWS d'exemple (`AKIAIOSFODNN7EXAMPLE`), un `JWT_SECRET` en dur, une SQLi + IDOR, une requête SQL paramétrée saine (piège faux positif), un `subprocess(shell=True)`, `DEBUG = True`, `cors({ origin: "*", credentials: true })`, un cookie sans `HttpOnly`/`Secure`, `eval(req.query.expr)`, un upload PHP non assaini et un `shell_exec` PHP.

1. **`gitleaks 8.30.1`** (`gitleaks dir ... --no-banner -v`) :
   - Détecte `ghp_...` (`github-pat`, entropie 5.02) en 17,9 ms.
   - Ignore l'exemple officiel AWS et `os.environ.get("STRIPE_SECRET_KEY")` (zéro faux positif), mais **rate** `JWT_SECRET_DUR = "super-secret-jwt-key-123456"`.
2. **`trufflehog 3.100.1`** (`trufflehog filesystem ... --no-update --results=verified,unknown,unverified`) :
   - Détecte `ghp_...` en résultat `unverified` (737 ms). Avec `--results=verified` seul, renvoie `0` car le token factice n'est pas actif (et tente par défaut une vérification réseau vers l'API du fournisseur, évitable avec `--no-verification`).
3. **`semgrep 1.189.0`** (`semgrep scan --config p/owasp-top-ten ... --metrics=off`, 239 règles communauté exécutées) :
   - Échoue avec `--config auto --metrics=off` (`Cannot create auto config when metrics are off`).
   - Avec `p/owasp-top-ten`, remonte **8 alertes** sur les 4 injections évidentes (SQLi Flask, `subprocess shell=True`, `eval`, `shell_exec` + XSS `echo` PHP) et produit **zéro faux positif** sur la requête SQL paramétrée.
   - **Rate 5 anomalies graves** présentes dans le jeu d'essai : l'IDOR sur `/factures/<int:fid>`, `app.config["DEBUG"] = True`, `cors({ origin: "*", credentials: true })`, le cookie non sécurisé et `move_uploaded_file` sans assainissement.
4. **`grep -rnE`** avec les motifs ci-dessus :
   - Attrape immédiatement les anomalies ratées par Semgrep (`DEBUG`, `cors(`, `res.cookie(`, `move_uploaded_file`, `JWT_SECRET`), confirmant la complémentarité indispensable de l'audit manuel.
5. **Validation complémentaire sur le cas réel `lab/cas/Adama_traore-securite/` (`T-32`, API Python stdlib `http.server` + `sqlite3`)** :
   - `semgrep scan --no-git-ignore --config p/owasp-top-ten ... --metrics=off` (153 règles sur 9 fichiers) et `gitleaks dir` remontent **0 alerte**, alors que le projet contient 2 IDOR, 1 SQLi par f-string dans un handler dédié, 2 secrets `CLE_FACTICE_...` en dur, `DEBUG_TRACEBACK = True` et 1 double paiement concurrent (tous vérifiés exploitables en test d'intégration). Cela confirme que sur une stack sans framework connu (ou stdlib), les outils automatiques sont aveugles et seule la méthode manuelle + `grep` + lecture route par route fonctionne.

## Doutes et limites

- **Middleware globaux ou RLS (Row-Level Security)** : sur certaines stacks (ex. Supabase/PostgreSQL avec RLS, ou frameworks très magiques), une route peut sembler sans filtre `user_id` dans le contrôleur alors que la base applique une politique d'accès. DeepAudit doit toujours vérifier les migrations/policies avant de classer en `Critique` *prouvé*.
- **Gitleaks** : son auteur ayant annoncé la fin des nouvelles fonctionnalités au profit de Betterleaks, les commandes ou flags pourront évoluer si le projet adopte Betterleaks à moyen terme.

## Droits

Reformulé intégralement, citations courtes uniquement.
- OWASP Top 10, ASVS et OWASP Cheat Sheet Series : publiés sous licence Creative Commons Attribution-ShareAlike (CC BY-SA 4.0).
- Semgrep : documentation publique Semgrep, Inc.
- Gitleaks : licence MIT (`github.com/gitleaks/gitleaks`).
- TruffleHog : licence AGPL-3.0 (`github.com/trufflesecurity/trufflehog`).
