# Audit des dépendances : vulnérables, obsolètes, inutilisées, manquantes, inventées, licences

- **Tâche** : T-24 | fait
- **Auteur** : dr-spook
- **Date** : 2026-12-16
- **Type** : doc officielle + test perso
- **Référence** : pages consultées le 2026-12-16.
  - Vulnérabilités :
    - https://docs.npmjs.com/cli/v11/commands/npm-audit
    - https://pnpm.io/cli/audit
    - https://pypi.org/project/pip-audit/
    - https://astral.sh/blog/uv-audit
    - https://getcomposer.org/doc/03-cli.md
    - https://github.com/rustsec/rustsec/tree/main/cargo-audit
    - https://go.dev/doc/tutorial/govulncheck
    - https://github.com/rubysec/bundler-audit
    - https://learn.microsoft.com/en-us/dotnet/core/tools/dotnet-list-package
    - https://owasp.org/www-project-dependency-check/
  - Dépendances obsolètes :
    - https://docs.npmjs.com/cli/v11/commands/npm-outdated
    - https://github.com/kbknapp/cargo-outdated
    - https://go.dev/ref/mod
    - https://www.mojohaus.org/versions/versions-maven-plugin/display-dependency-updates-mojo.html
  - Dépendances inutilisées ou manquantes :
    - https://knip.dev/
    - https://github.com/depcheck/depcheck
    - https://deptry.com/
    - https://github.com/composer-unused/composer-unused
    - https://github.com/bnjbvr/cargo-machete
    - https://github.com/est31/cargo-udeps
  - OSV-Scanner :
    - https://google.github.io/osv-scanner/supported-languages-and-lockfiles/
    - https://google.github.io/osv-scanner/usage/offline-mode/
    - https://google.github.io/osv-scanner/usage/license-scanning/
  - API des registres :
    - https://github.com/npm/registry/blob/main/docs/REGISTRY-API.md
    - https://github.com/npm/registry/blob/main/docs/download-counts.md
    - https://docs.pypi.org/api/json/
    - https://packagist.org/apidoc
    - https://doc.rust-lang.org/cargo/reference/registry-web-api.html
    - https://rust-lang.github.io/rfcs/3463-crates-io-policy-update.html (vue dans les résultats de recherche, pas ouverte)
    - https://guides.rubygems.org/rubygems-org-api/
  - Paquets inventés par les IA :
    - Spracklen et al., « We Have a Package for You! », USENIX Security 2025 : https://www.usenix.org/conference/usenixsecurity25/presentation/spracklen et https://arxiv.org/abs/2406.10279
    - Churilov, « The Range Shrinks, the Threat Remains », 2026, non relu par des pairs : https://arxiv.org/abs/2605.17062
    - https://www.infoworld.com/article/4200884/top-ais-invent-same-fake-pypl-and-npm-package-names.html
    - Aikido, incident « react-codeshift » : https://aikido.dev/blog/agent-skills-spreading-hallucinated-npx-commands
  - Licences :
    - https://www.gnu.org/licenses/gpl-faq.html
    - https://opensource.org/blog/the-sspl-is-not-an-open-source-license
    - https://opensource.org/licenses
    - https://choosealicense.com/no-permission/
    - https://blueoakcouncil.org/list
    - https://github.com/RSeidelsohn/license-checker-rseidelsohn
    - https://pypi.org/project/pip-licenses/
    - https://embarkstudios.github.io/cargo-deny/checks/licenses/index.html

## Ce qu'il faut retenir

### 1. Les six contrôles et l'ordre conseillé

Le premier contrôle porte sur l'existence des paquets, parce qu'un paquet inventé **casse les autres outils** (voir le test ci-dessous).

| # | Contrôle | Gravité par défaut (échelle T-01) | Pourquoi |
|---|---|---|---|
| 1 | **Paquet inexistant ou suspect** (inventé par une IA, typosquatting) | critique | Si le nom n'existe pas, l'installation échoue. S'il a été enregistré par un attaquant, le projet exécute du code malveillant à l'installation |
| 2 | **Vulnérabilités connues** (CVE, GHSA, PYSEC) | selon le score CVSS et si le code vulnérable est atteignable | Faille exploitable |
| 3 | **Licence incompatible** avec un projet commercial | majeure, bloquante pour livrer | Risque juridique |
| 4 | **Dépendance manquante** (importée mais non déclarée) | majeure | « Marche chez moi », casse sur une installation propre (voir T-27) |
| 5 | **Dépendance inutilisée** | mineure | Surface d'attaque et poids inutiles |
| 6 | **Dépendance obsolète** ou abandonnée | mineure, sauf si elle n'est plus maintenue | Dette, failles futures |

### 2. Les commandes par écosystème

**Vulnérabilités**

| Écosystème | Commande | Intégrée ? | Réseau | Prérequis |
|---|---|---|---|---|
| npm | `npm audit` (`--json`, `--omit=dev`) | oui | oui | un lockfile ; on peut le créer sans rien installer avec `npm install --package-lock-only --ignore-scripts` |
| pnpm | `pnpm audit` (`--prod`, `--json`) | oui | oui | — |
| yarn | `yarn npm audit` (Berry), `yarn audit` (v1) | oui | oui | ⚠️ doc non consultée |
| Python | `pip-audit -r requirements.txt` | à installer | oui (PyPI ou OSV) | `--no-deps` ou `--require-hashes` évitent la résolution |
| Python (uv) | `uv audit` | oui, mais **expérimental** (« unstable ») depuis juin 2026 | oui | projet uv ; `UV_MALWARE_CHECK=1` bloque l'installation d'un paquet connu comme malveillant |
| PHP | `composer audit --locked` (`--abandoned=report`) | oui | oui | lit `composer.lock`, sans `vendor/` |
| Rust | `cargo audit` | `cargo install cargo-audit` | base RustSec | `Cargo.lock`. **Piège** : s'il manque, l'outil lance `cargo update`. Sur un projet non fiable, utiliser `--file` |
| Go | `govulncheck ./...` | `go install …/govulncheck@latest` | oui | ne signale que le code vulnérable **réellement appelé**, donc moins de bruit |
| Ruby | `bundle-audit check` | `gem install bundler-audit` | non pour l'audit, oui pour mettre la base à jour | `Gemfile.lock` |
| .NET | `dotnet package list --vulnerable` (.NET 10), `dotnet list package --vulnerable` (avant) | oui | oui | restauration des paquets avant .NET 10 |
| Java et autres | OWASP Dependency-Check (CLI, Maven, Gradle) | à installer | oui (flux NVD, premier téléchargement de 10 minutes ou plus) | ⚠️ clé API NVD à vérifier |
| **Tous** | **OSV-Scanner** : `osv-scanner scan source -r .` | binaire unique à télécharger | oui, ou `--offline` avec une base téléchargée | lit plus de 18 types de lockfiles, dont package-lock, pnpm, yarn, requirements, poetry, uv, composer, Cargo, go.mod, Gemfile, pom et gradle |

**Obsolètes** :
- npm : `npm outdated`
- PHP : `composer outdated --direct`
- Go : `go list -m -u all`, qui signale aussi les versions dépréciées et retirées
- Maven : `mvn versions:display-dependency-updates`
- .NET : `dotnet package list --outdated --deprecated`
- Rust : `cargo outdated`, à installer ; attention, il lance `cargo update` dans un espace temporaire
- Python : `pip list --outdated` ⚠️ commande non vérifiée dans la doc

**Inutilisées ou manquantes** :
- Node : **knip**. depcheck est **archivé depuis le 16/06/2025** et son README renvoie vers knip.
- Python : **deptry**, qui donne DEP001 (manquante), DEP002 (inutilisée) et DEP004 (dépendance de dev importée en production). Il doit tourner **dans le venv du projet**.
- PHP : composer-unused, qui demande un `composer install`.
- Rust : cargo-machete (rapide mais imprécis) ou cargo-udeps (précis, demande la version nightly).
- Go : `go mod tidy -diff`, qui ne modifie rien et sort en erreur s'il y a un écart.

### 3. Vérifier qu'un paquet existe vraiment

Il suffit d'un **appel en lecture seule** au registre. Le code 404 veut dire que le paquet n'existe pas.

| Registre | Appel | Signaux de méfiance disponibles |
|---|---|---|
| npm | `GET https://registry.npmjs.org/<nom>` (`/` d'un scope encodé en `%2F`) | `time.created`, `repository` ; téléchargements par `https://api.npmjs.org/downloads/point/last-week/<nom>` |
| PyPI | `GET https://pypi.org/pypi/<nom>/json` | `project_urls`, date du premier `upload_time`. **Les téléchargements valent toujours -1** : il faut une autre source |
| Packagist | `https://repo.packagist.org/p2/<vendor>/<pkg>.json` | downloads, favers ; User-Agent obligatoire |
| crates.io | `GET https://crates.io/api/v1/crates/<nom>` | ⚠️ endpoint non documenté dans le Cargo Book ; au plus 1 requête/s, User-Agent identifiant |
| Go | `https://proxy.golang.org/<module>/@v/list` | 404 ou 410 si le module est indisponible |
| RubyGems | `GET https://rubygems.org/api/v1/gems/<nom>.json` | downloads, source_code_uri, licenses |

**Signaux d'un paquet suspect** même quand il existe :
- il a été créé très récemment ;
- il a peu de téléchargements ;
- il n'a pas de dépôt source, ou un seul mainteneur ;
- son nom **fusionne deux paquets réels**.

D'après Spracklen et al., la plupart des noms inventés **ne sont pas** de simples fautes de frappe d'un ou deux caractères. Comparer les noms à des paquets connus ne suffit donc pas : **il faut interroger le registre**.

### 4. Les paquets inventés par les IA (« slopsquatting »)

**Spracklen et al., USENIX Security 2025.** L'étude porte sur 16 modèles et 576 000 extraits de code Python et JavaScript.
- **Fréquence** : en moyenne, 5,2 % des paquets cités par les modèles commerciaux n'existent pas, et 21,7 % pour les modèles open source. Le minimum est de 3,59 % (GPT-4 Turbo).
- **Ampleur** : **205 474 noms inventés différents**.
- **Ils reviennent** : 43 % des noms réapparaissent à chacun des 10 essais. Un attaquant peut donc deviner les noms à enregistrer.
- **Confusion entre langages** : 8,7 % des paquets Python inventés sont de vrais paquets JavaScript.

**Suite en 2026 (Churilov, non relu par des pairs)** :
- Les modèles de pointe inventent encore 3,6 à 5 % des paquets qu'ils citent.
- 104 noms sont inventés par les 5 modèles à la fois.
- Au moins 23 de ces noms avaient déjà hébergé un malware.

**Incident réel (Aikido, janvier 2026)** : `react-codeshift`, un nom inventé en fusionnant `jscodeshift` et `react-codemod`.
- Il est apparu dans 47 **Agent Skills** générées par IA et s'est propagé dans plus de 237 dépôts GitHub.
- Des agents ont continué à le télécharger en suivant les instructions de ces skills.
- **Conséquence pour DeepAudit** : il doit aussi contrôler les commandes `npx`, `bunx`, `pnpm dlx`, `yarn dlx`, `pip install` et `uvx` écrites dans la **documentation, les scripts et les skills**, pas seulement dans les manifestes.

### 5. Licences à signaler pour un projet commercial fermé

| Licence | Action | Raison (source : FAQ GPL de la FSF, OSI, choosealicense) |
|---|---|---|
| **AGPL** | bloquer, surtout en SaaS | Une version modifiée doit fournir son code source aux utilisateurs qui y accèdent par le réseau |
| **GPL** | bloquer si le code est distribué | L'ensemble du programme lié tombe sous la GPL. Un usage purement interne, sans distribution, n'oblige pas à publier le code |
| **LGPL** | avertir | Le lien dynamique est acceptable. Le lien statique impose de permettre de relier l'application à une version modifiée de la bibliothèque |
| **SSPL, BUSL** | bloquer | Ce ne sont pas des licences open source (OSI) |
| **Aucune licence** | bloquer | Le droit d'auteur exclusif s'applique par défaut : aucune permission d'utiliser le code |
| MIT, BSD, Apache-2.0, ISC | OK | Blue Oak les classe « Bronze or better », acceptable pour la plupart des organisations |

**Outils** :
- **OSV-Scanner** `--licenses="MIT,Apache-2.0,…"` : liste blanche SPDX, tous écosystèmes, sans installer les dépendances.
- `license-checker-rseidelsohn` pour Node : lit `node_modules`. La version 6.0.0 est la dernière, la suite s'appelle `@lizenz/checker`.
- `pip-licenses` pour Python : lit l'environnement installé.
- `cargo deny check licenses` pour Rust.

### 6. La méthode recommandée pour DeepAudit

1. **Repérer les manifestes et les lockfiles**, puis noter les écosystèmes présents.
2. **Vérifier l'existence de chaque paquet déclaré** auprès de son registre, en lecture seule. Faire de même pour les commandes `npx`, `pip install` et autres de la doc. Pour chaque paquet inexistant ou suspect : signalement **critique**.
3. **Lancer OSV-Scanner** s'il est présent : il couvre en une passe les vulnérabilités et les licences de tous les écosystèmes. Sinon, utiliser l'outil intégré de l'écosystème (`npm audit`, `composer audit`, etc.).
4. **Inutilisées et manquantes** : knip pour Node, deptry pour Python. **Recouper chaque résultat** en lisant les imports, à cause des faux positifs décrits ci-dessous.
5. **Vérifier la licence de la version installée**, jamais celle de la dernière version publiée.
6. **Tout faire sans installer le projet ni exécuter ses scripts** : `--package-lock-only --ignore-scripts`, `--no-deps`, `--locked`. Une installation ne se fait qu'avec l'accord de l'utilisateur (voir T-31).
7. Si aucun outil n'est disponible, **la méthode manuelle** reste possible : lire les manifestes, interroger les registres et lire les imports. Les outils accélèrent le travail mais ne sont jamais obligatoires (voir B-dr-spook-outils-optionnels).

## Ce que j'ai testé moi-même

Le 2026-12-16, sous Windows 11, avec Node 24.18 / npm 12.0.2, Python 3.12.10, pip-audit 2.10.1, deptry (dernière version), knip et depcheck (via `npx`), OSV-Scanner v2.7.1.

Les deux cas existants du lab (`lab/cas/`) n'ont **aucune dépendance déclarée**. J'ai donc construit deux petits projets piégés, l'un en Node et l'un en Python. Chacun contient :
- une version vulnérable ;
- une dépendance inutilisée (`moment` en Node, `flask` en Python) ;
- une dépendance manquante (`axios` en Node, `jwt` en Python) ;
- un paquet inventé (`express-jwt-guardz` sur npm, `fastapi-jwt-guardz` sur PyPI) ;
- une licence GPL (CKEditor 5 en version 41.0.0).

| Contrôle | Résultat |
|---|---|
| **Existence** (appel au registre) | ✅ Les 2 paquets inventés répondent **404**. Tous les autres répondent 200 |
| **Paquet inventé + `npm install --package-lock-only`** | ❌ Échec `E404` : **le lockfile n'est pas créé, donc `npm audit` ne peut pas tourner**. Un seul nom inventé bloque tout l'audit Node |
| **Paquet inventé + pip-audit** | ⚠️ **Code retour 1, mais le paquet est seulement « sauté »** (« Dependency not found on PyPI and could not be audited ») au milieu des résultats. Très facile à rater |
| **Paquet inventé + OSV-Scanner** | ⚠️ Erreur de résolution affichée, mais le scan continue sur les autres paquets |
| **Vulnérabilités, Node** (`npm audit`, sans le paquet inventé) | 43 vulnérabilités (27 hautes, 13 modérées, 3 basses) : lodash, moment, express et ses sous-dépendances, CKEditor |
| **Vulnérabilités, Python** (pip-audit) | 9 identifiants uniques sur requests 2.19.1, PyYAML 5.3 et flask 2.0.0. **L'affichage texte répète certaines lignes** ; le format `-f json` donne le bon compte |
| **Vulnérabilités, les deux projets** (OSV-Scanner) | 38 vulnérabilités sur 16 paquets (2 critiques, 15 hautes). **Le compte diffère de `npm audit`** : chaque outil regroupe les avis à sa façon. Il faut donc comparer des paquets touchés, pas des totaux |
| **Inutilisées et manquantes, Node** | ✅ knip **et** depcheck trouvent `moment` inutilisé et `axios` non déclaré. **knip fonctionne sans `node_modules`** |
| **Inutilisées et manquantes, Python** (deptry, hors du venv du projet) | ❌ **2 faux positifs** : `yaml` « manquant » et `PyYAML` « inutilisé », car le nom à importer (`yaml`) diffère du nom du paquet (`PyYAML`). Avec `--package-module-name-map "PyYAML=yaml"`, il ne reste que les 3 vrais problèmes : `jwt` manquant, `flask` inutilisé, `fastapi-jwt-guardz` inutilisé |
| **Obsolètes** (`npm outdated`) | Fonctionne sans `node_modules` (colonne Current = MISSING) : express 4.17.1 face à 5.3.0, etc. |
| **Licences** (OSV-Scanner `--licenses`) | ✅ Trouve **33 paquets CKEditor en GPL-2.0-or-later**, en comptant les sous-paquets |

**Deux pièges découverts pendant le test :**
1. **Le nom à importer n'est pas le nom du paquet.** Le code fait `import jwt`, et **un paquet `jwt` existe sur PyPI**, mais c'est une autre bibliothèque (dépôt GehirnInc/python-jwt). Celle qui est attendue ici est **PyJWT**. Une IA qui « corrige » la dépendance manquante en ajoutant `jwt` installe le mauvais paquet. DeepAudit doit donc indiquer **le paquet probable** (PyJWT) et demander confirmation, plutôt que de recopier le nom de l'import.
2. **La licence dépend de la version.** Sur le registre, la dernière version de CKEditor affiche « SEE LICENSE IN LICENSE.md », alors que la version 41.0.0 utilisée est en **GPL-2.0-or-later**. Il faut lire la licence de la version déclarée dans le lockfile.

## Doutes et limites

- Les vulnérabilités sont des **données vivantes** : les chiffres ci-dessus valent pour le 2026-12-16 et changent chaque semaine.
- Je n'ai testé que **Node et Python**. Les commandes des autres écosystèmes (PHP, Rust, Go, Ruby, .NET, Java) viennent de leur doc officielle et n'ont pas été lancées ici.
- Non vérifiés dans une doc officielle : `yarn audit`, `pip list --outdated`, `uv tree --outdated`, `bundle outdated`, le plugin Gradle versions, ScanCode et licensee.
- Le code 404 pour un paquet inexistant n'est **documenté ni par npm ni par PyPI** (seul Go documente 404/410). Je l'ai observé dans mon test, mais ce n'est pas une garantie.
- L'étude Churilov 2026 n'est pas relue par des pairs.
- La partie licences ne remplace pas un avis juridique. En particulier, l'usage interne de la GPL (sans distribution) et le cas de la LGPL dépendent de la façon dont le projet est livré.
- Les recherches documentaires ont été faites avec un assistant IA et résumées. Les citations doivent être relues sur la page avant toute reprise mot pour mot.

## Droits

Reformulé, citations courtes seulement. Les chiffres de Spracklen et al. viennent de l'article publié à USENIX Security 2025 (arXiv 2406.10279). Les projets piégés du test sont écrits pour ce lab et ne contiennent aucun code de client.
