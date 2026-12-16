# Ce qui existe déjà pour auditer du code : outils, commandes d'agents et skills publiés

- **Tâche** : T-14 | fait
- **Auteur** : dr-spook
- **Date** : 2026-12-16
- **Type** : doc officielle + test perso
- **Référence** : pages officielles, toutes consultées le 2026-12-16.
  - Outils classiques et SaaS :
    - https://www.sonarsource.com/plans-and-pricing/
    - https://www.sonarsource.com/plans-and-pricing/sonarqube/
    - https://docs.sonarsource.com/sonarqube-cloud/
    - https://semgrep.dev/pricing
    - https://docs.semgrep.dev/semgrep-ce-languages
    - https://github.com/security/plans
    - https://github.com/pricing
    - https://docs.github.com/en/code-security/code-scanning/introduction-to-code-scanning/about-code-scanning-with-codeql
    - https://github.com/github/codeql-cli-binaries/blob/main/LICENSE.md
    - https://www.coderabbit.ai/pricing
    - https://docs.coderabbit.ai/
    - https://docs.coderabbit.ai/faq
    - https://docs.coderabbit.ai/management/plans
    - https://snyk.io/plans/
    - https://docs.snyk.io/scan-with-snyk/snyk-code
    - https://docs.snyk.io/supported-languages
    - https://deepsource.com/pricing
    - https://deepsource.com/
    - https://docs.deepsource.com/docs/languages
    - https://www.qodo.ai/pricing/
    - https://qodo-gen-docs.qodo.ai/tests/supported-languages
    - https://github.com/qodo-ai/pr-agent
    - https://www.greptile.com/pricing
    - https://www.greptile.com/
    - https://eslint.org/docs/latest/use/core-concepts/
    - https://docs.astral.sh/ruff/
    - https://pylint.readthedocs.io/en/stable/
    - https://knip.dev/
    - https://github.com/jendrikseipp/vulture
    - https://github.com/google/osv-scanner
    - https://docs.github.com/en/code-security/dependabot/dependabot-alerts/about-dependabot-alerts
    - https://docs.github.com/en/get-started/learning-about-github/about-github-advanced-security
  - Commandes intégrées aux agents :
    - https://code.claude.com/docs/en/code-review
    - https://code.claude.com/docs/en/code-review-local
    - https://code.claude.com/docs/en/ultrareview
    - https://code.claude.com/docs/en/commands
    - https://github.com/anthropics/claude-code-security-review
    - https://github.com/gemini-cli-extensions/code-review
    - https://github.com/gemini-cli-extensions/security
    - https://docs.cloud.google.com/gemini/docs/code-review/review-repo-code
    - https://developers.google.com/gemini-code-assist/docs/deprecations/code-assist-individuals
    - https://developers.google.com/gemini-code-assist/docs/deprecations/consumer-code-review (lue via un résumé de recherche seulement)
    - https://developers.googleblog.com/en/an-important-update-transitioning-gemini-cli-to-antigravity-cli/
    - https://github.com/google-gemini/gemini-cli/blob/main/LICENSE
    - https://geminicli.com/docs/get-started/authentication/
    - https://antigravity.google/docs/skills
    - https://antigravity.google/pricing
    - https://learn.chatgpt.com/docs/codex/cli
    - https://docs.github.com/en/copilot/concepts/agents/code-review
    - https://docs.github.com/en/code-security/code-scanning/managing-code-scanning-alerts/responsible-use-autofix-code-scanning
    - https://docs.grok.com/build/agents-window/bugbot (l'URL cursor.com/docs/bugbot y redirige)
    - https://grok.com/news/cursor-is-now-grok-build
    - https://cursor.com/blog/joining-spacex
    - https://forum.cursor.com (annonce du renommage en Grok Build)
  - Skills publiés (lus et vérifiés, voir « Ce que j'ai testé moi-même ») :
    - https://github.com/gianchub/claude-plugins (`plugins/audits/skills/code-audit`, commit `deda92d`)
    - https://github.com/getsentry/skills (`skills/security-review`, commit `c6bfe45`)
    - https://github.com/trailofbits/skills (`plugins/audit-context-building`, commit `c8b8821`)
    - https://github.com/TheDecipherist/claude-code-mastery (`skills/security-audit`, commit `0f05fa1`)
    - annuaires : https://skills.sh et https://skillsmp.com
    - https://github.com/anthropics/skills (README), https://github.com/anthropics/skills/tree/main/skills et https://github.com/anthropics/skills/discussions/1174

## Ce qu'il faut retenir

### 1. Le constat en une phrase

Presque tous les outils d'IA travaillent sur **un diff ou une pull request**, et les outils classiques sur **des règles locales**. Quelques-uns scannent tout le dépôt (SonarQube, CodeQL, et DeepSource avec sa revue du codebase entier), mais pour la qualité et la sécurité seulement. Aucun ne fait d'**audit du projet entier avant livraison** qui contrôle à la fois la cohérence métier entre fichiers, la livrabilité (le projet s'installe et tourne depuis zéro) et la carte de reprise.

### 2. Outils classiques et services (16 outils ou familles)

| Outil | Ce qu'il couvre | Ce qu'il rate (pour DeepAudit) | Gratuit ou non | Local / SaaS |
|---|---|---|---|---|
| **SonarQube Cloud / Server** | Bugs, vulnérabilités, maintenabilité, quality gates, environ 40 langages | Logique métier, copies périmées, livrabilité, carte de reprise. Seule exception : l'add-on « Hunter Agent », réservé à Enterprise, annonce chercher la « business logic » (affirmation marketing ⚠️) | Cloud gratuit jusqu'à 50k lignes privées ; Team à partir de 34 $/mois ; Server Community gratuit, éditions payantes sans prix publié | Les deux |
| **Semgrep CE** | SAST par règles, 18 langages | Analyse limitée à une seule fonction (« single-function analysis ») : aucun flux entre fichiers | Gratuit | Local (CLI) |
| **Semgrep AppSec Platform** | SAST entre fichiers, dépendances, secrets, triage IA | Flux entre fichiers pour la **sécurité** seulement, pas pour la logique métier | Gratuit jusqu'à 10 contributeurs et 10 dépôts privés ; Teams 30 $/contributeur/mois | SaaS, scan possible en local ou en CI |
| **CodeQL / GitHub Code Security** | Analyse sémantique des vulnérabilités, Copilot Autofix | Logique métier, livrabilité. **Licence** : interdit sur du code non open source sans licence payante | Gratuit sur les dépôts publics ; 30 $/committer actif/mois sinon | CLI locale (soumise à cette licence) |
| **CodeRabbit** | Revue IA des PR, et des changements locaux avant la PR (CLI, IDE) ; « all programming languages », avec une précision variable selon le langage | Revue des changements, le dépôt ne sert que de contexte : ni cohérence métier globale ni livrabilité | Free : résumés de PR et revues IDE/CLI limitées (1 PR, 3 IDE, 3 CLI par heure et par dev) ; Essentials 30 $/dev/mois ou 1 $ par revue | SaaS |
| **Snyk Code** | SAST, plus dépendances, IaC et conteneurs ; 16 langages listés (dont Apex et COBOL ; Groovy, Rust, Dart et Objective-C en accès anticipé Enterprise) | Logique métier, livrabilité | 100 tests/mois gratuits ; Team à partir de 25 $/mois | SaaS (code envoyé) ou moteur local |
| **DeepSource** | Analyse statique des PR, revue IA, correctifs automatiques, et **scan du codebase entier** (« Go beyond pull requests ») ; environ 16 langages et formats (dont Docker, Shell, SQL, Terraform) | Le dépôt entier, mais pour la qualité et la sécurité : ni cohérence métier, ni livrabilité, ni carte de reprise | Gratuit pour l'open source ; Team 24 $/user/mois | SaaS |
| **Qodo / PR-Agent** | Revue IA des PR et génération de tests (« ALL programming languages », renforcé pour Python, JS, TS, Java, C++) | Revue de PR uniquement | Qodo : pas de version gratuite permanente. PR-Agent : open source (MIT), avec votre propre clé de modèle | SaaS / auto-hébergé |
| **Greptile** | Revue de PR appuyée sur un graphe du dépôt, « multi-file logical bugs » | Le plus proche de DeepAudit, mais centré sur la PR | 1 dev gratuit (50 crédits) ; 1 $/crédit ensuite | SaaS |
| **Linters** (ESLint, Ruff, Pylint) | Bugs locaux, style, bonnes pratiques | Analyse fichier par fichier, rien entre fichiers | Gratuits | Local |
| **Code mort** (knip, vulture) | Fichiers, exports et dépendances inutilisés ; code inatteignable | vulture donne des faux positifs sur le code dynamique (il fournit un score de confiance de 60 à 100 %) | Gratuits | Local |
| **OSV-Scanner / Dependabot** | Dépendances vulnérables ; Dependabot propose aussi des mises à jour de sécurité et de version | Seulement les vulnérabilités connues : ni dépendance inutilisée, ni échec d'installation | Gratuits : OSV (Apache-2.0) ; Dependabot inclus dans GitHub Free, dépôts publics et privés (seules les règles de tri automatique sont payantes) | OSV local et hors ligne ; Dependabot SaaS |

### 3. Ce que les agents de code fournissent déjà

| Commande | Portée | Ce qu'elle couvre | Limite pour DeepAudit |
|---|---|---|---|
| **Claude Code `/code-review`** (niveaux low → max, `--fix`, `--comment`) | Diff de la branche, une PR ou **un chemin** | Bugs de correction, règles de CLAUDE.md | Ne compile pas et n'exécute pas. Par défaut, masque les bugs déjà présents avant le changement |
| **`/code-review ultra`** | Diff ou PR, plafonné à 500 fichiers et 8 000 lignes | Plusieurs agents dans le cloud, chaque bug reproduit | Payant après 3 essais ; ce n'est pas un audit de projet |
| **Claude Code `/security-review`** et l'Action `claude-code-security-review` | Diff / fichiers modifiés de la PR | Injections, auth, IDOR, secrets, crypto, race conditions | Pas de scan du dépôt complet |
| **Gemini CLI** : extensions `code-review` et `security` (`/security:analyze`, `/security:scan-deps`) | Diff par défaut ; un dossier peut être visé en langage naturel | Qualité, sécurité, CVE via OSV | Se décrit elle-même comme « a first-pass analysis, not a complete security audit ». **Plus gratuit depuis le 18 juin 2026** : l'offre « Gemini Code Assist for individuals » a cessé dans les IDE et dans Gemini CLI, qui demande désormais une clé API Gemini payante ou une licence entreprise |
| **Gemini Code Assist sur GitHub** (grand public) | PR | Revue de PR | **Fermé le 17 juillet 2026** pour le grand public |
| **Google Antigravity** | — | Aucune revue intégrée documentée. **Accepte les Agent Skills (SKILL.md)** : `.agents/skills/` dans le workspace. C'est désormais l'offre **gratuite** individuelle de Google (plan $0, quota d'agent renouvelé chaque semaine) | — |
| **Codex CLI `/review`**, **Copilot code review**, **Bugbot** (Cursor, devenu **Grok Build** le 30 novembre 2026) | Diff / PR (Copilot lit tout le dépôt mais seulement comme contexte) | Bugs, sécurité ; Copilot Max ajoute la « complex logic » | Copilot : « not guaranteed to spot all problems ». Bugbot analyse les diffs de PR (en incrémental) et ignore les PR trop grosses |

**Conséquence** : un même skill DeepAudit peut tourner sur Claude Code, Gemini CLI et Antigravity, puisque les trois acceptent SKILL.md. Côté Google, la cible **gratuite** est désormais **Antigravity** (`.agents/skills/`) ; Gemini CLI s'adresse aux utilisateurs qui ont une clé API payante.

**`/code-review <chemin>` ne remplace pas DeepAudit.** La doc confirme que la commande accepte un dossier (`/code-review src/auth`) et que `--include-pre-existing` (activé d'office en niveau max) affiche les bugs antérieurs au diff. Mais elle reste une lecture statique : elle n'exécute pas le projet, ne vérifie pas l'installation depuis zéro, ne cartographie pas les invariants métier entre fichiers et ne produit pas de carte de reprise. Pour la sécurité et les dépendances, DeepAudit peut **s'appuyer** sur ces commandes et outils plutôt que tout refaire (voir B-dr-spook-outils-optionnels).

### 4. Skills d'audit déjà publiés, notés avec agent-skill-hunter

J'ai trouvé 11 skills candidats dans les annuaires (skills.sh, skillsmp) et sur GitHub. Le dépôt officiel anthropics/skills n'en contient aucun dédié à l'audit de dépôt (19 dossiers, jugés sur leur nom). On n'y trouve qu'une contribution communautaire, « Senior Board Audit » (discussion #1174) : 4 agents adverses (Auditor, Defender, Challenger, Judge) qui tranchent KEEP / REFACTOR / REWRITE / DELETE / SPLIT sur l'architecture, sans livrabilité ni dépendances. J'ai téléchargé et noté les 4 plus pertinents avec la grille GRADE d'agent-skill-hunter (7 critères, /100). La note sur 100 est **la mienne**, faite en lisant les fichiers, et elle n'est pas mesurée par exécution sur un projet. La validation de format et le scan de sécurité sont, eux, des résultats réels de scripts.

| Skill | Ce qu'il fait | Note /100 (lecture) | Points forts à reprendre | Ce qui lui manque pour être DeepAudit |
|---|---|---|---|---|
| **code-audit** (gianchub, MIT) | Audit du codebase entier, 7 catégories : concurrence, code mort, anti-patterns, perf, correction, erreurs, tests | **≈ 75** (bon) | (1) Étape « Discover Intent » : 3 sous-agents lisent la doc, les commentaires et l'historique git **avant** l'analyse, pour ne pas signaler un choix voulu. (2) Analyse fichier par fichier **puis** entre fichiers, avec dédoublonnage. (3) Découpage en sous-agents au-delà de 50 fichiers ou 10 000 lignes. (4) Re-audit qui montre les bugs corrigés et persistants | Pas de sécurité ni de dépendances (renvoyées à un autre skill), pas de livrabilité, pas de carte de reprise. La logique métier se limite à une catégorie « correctness » générique. Aucun niveau de confiance. Pas de version ni de CHANGELOG. Il pose toujours la question du format du rapport |
| **security-review** (Sentry, Apache-2.0, 1 251 ★) | Revue sécurité, OWASP, 18 références thématiques + guides JS/Python/Docker | **≈ 84** (bon, presque prêt) | (1) **3 niveaux de confiance** : haute = rapportée, moyenne = « à vérifier », faible = jamais rapportée. (2) Liste **« Do Not Flag »** : valeurs contrôlées par le serveur, protections du framework. (3) « Rapporter sur le diff, chercher sur tout le codebase » avant de conclure | Sécurité seulement. Le rapport porte sur un fichier ou un diff, pas sur le projet |
| **audit-context-building** (Trail of Bits, CC-BY-SA-4.0, 8 972 ★) | Cartographie avant l'audit : ce que chaque fonction suppose, garantit et appelle | **≈ 82** sur le papier, mais **ne marche pas seul** | (1) Chaque hypothèse que rien ne garantit est marquée **`nothing found`**. C'est exactement ce qui fait trouver un bug comme la puissance souscrite figée. (2) Règle « follow the calls » : lire la fonction appelée et ne pas se fier à son nom. (3) Les questions ouvertes sont gardées au lieu d'être tranchées au hasard | Le dossier du skill dépend d'une commande et d'un agent définis dans le plugin parent : copié seul, il ne fonctionne pas. Il ne produit aucun verdict, c'est une phase préparatoire |
| **security-audit** (TheDecipherist, MIT, 560 ★) | Checklist sécurité avant déploiement : secrets, `npm audit` / `pip-audit`, entrées, auth | **≈ 48** (à refondre) | Critères de réussite explicites (« ✅ Pass criteria ») | Déclencheur trop large (« audit », « security », sans aucun cas d'exclusion) : il se déclencherait à la place d'autres skills. Des `grep` très bruyants et aucune gestion des faux positifs. Il se dit « comprehensive » alors que c'est une checklist |

Détail de la note pour les deux meilleurs (barème agent-skill-hunter, note de 0 à 5 × poids) :

| Critère (poids) | code-audit | security-review |
|---|---|---|
| Déclenchement (25) | 4 : déclencheurs nombreux et renvoi explicite vers la sécurité ; « check for bugs » est large | 4 : déclencheurs clairs, aucun cas d'exclusion |
| Périmètre, prétentions vs réalité (20) | 4 | 5 |
| Grounding, anti-faux positifs (15) | 3 : intention métier, mais pas de niveaux de confiance | 5 : niveaux de confiance + « Do Not Flag » |
| Contrat entrées/sorties (12) | 5 : périmètre, gabarits de rapport, identifiants `AUDIT-NNN` | 4 |
| Structure (12) | 4 | 4 : 13 références de plus de 100 lignes sans sommaire |
| Robustesse (10) | 3 : lit du code non fiable sans consigne anti-injection | 3 : 3 alertes critiques du scan non documentées (faux positifs, voir plus bas) |
| Maintenabilité (6) | 2 : ni version ni CHANGELOG | 3 : SPEC.md et licence, mais pas de version |

### 5. Ce qui rend DeepAudit unique (conclusion)

1. **Le projet entier, pas le diff** : DeepAudit audite tout le dépôt avant livraison ou à la reprise. Les outils d'IA relisent des PR. Ceux qui scannent tout le dépôt (SonarQube, CodeQL, DeepSource) s'en tiennent à la qualité et à la sécurité.
2. **La cohérence métier entre fichiers** : qui écrit et qui lit chaque donnée métier, avec les copies figées, les caches jamais invalidés et les `||` qui écrasent un 0 légitime. Aucun outil gratuit ne le fait.
3. **Un verdict de livraison et une carte de reprise**, en local, sans SaaS ni contrainte de licence. DeepAudit orchestre les outils gratuits présents (Semgrep CE, ESLint/Ruff, knip/vulture, OSV-Scanner) au lieu de les refaire.

## Ce que j'ai testé moi-même

Le 2026-12-16, sous Windows 11, avec agent-skill-hunter 2.x (son `selftest.py` passe sur cette machine) :

- **`validate.py --profile portable`** sur les 4 skills. Seul 🔴 commun : « name doit égaler le nom du dossier ». Il est **dû à moi**, parce que j'avais renommé les dossiers en local : ce n'est pas un défaut des skills. Sinon, tous ont des 🟡 : pas de `metadata.version`, pas de CHANGELOG, références de plus de 100 lignes sans sommaire (13 chez Sentry, 3 chez gianchub).
- **`prescan.py`** (scan de sécurité, 8 contrôles) : gianchub, Trail of Bits et TheDecipherist n'ont **aucune alerte critique**. Sentry en a **3**, toutes des faux positifs pédagogiques :
  - une phrase d'injection de prompt citée comme exemple d'attaque (`references/modern-threats.md:252`) ;
  - la clé d'exemple officielle d'AWS `AKIAIOSFODNN7EXAMPLE` (`references/supply-chain.md:149`) ;
  - un `curl … | bash` montré comme dangereux (`references/supply-chain.md:258`).
- **Leçon pour DeepAudit** : il citera lui aussi des motifs dangereux en exemple. Il lui faudra un fichier `.prescan-allow` qui justifie chaque exception, sinon le scan d'une marketplace comme Agensi le pénalisera.
- **Écartés sans les ouvrir** : deux skills que l'annuaire skills.sh signale lui-même (avertissement Snyk d'injection de prompt sur nyldn/claude-octopus `code-review`, alerte Socket « fichier obfusqué » sur aakash-dhar `security-audit`).

Je n'ai pas lancé ces skills sur un projet. Il reste à le faire : passer code-audit et security-review sur les cas `lab/cas/` et compter combien d'anomalies plantées ils trouvent. Ce serait la vraie mesure de ce qu'ils ratent.

## Doutes et limites

- Les prix viennent des pages officielles au 2026-12-16 et changent souvent. Ce sont des données vivantes, à revérifier avant toute publication.
- Les points restés ouverts à la première version ont été vérifiés le 2026-12-16 sur les sources primaires officielles :
  - **CodeRabbit :** la FAQ officielle (`docs.coderabbit.ai/faq`) précise qu'il ne lit pas *uniquement* les lignes du diff, mais indexe le dépôt pour inspecter les appelants hors diff liés au changement. Sa portée reste toutefois déclenchée par une PR ou un diff local (CLI/IDE), jamais par un audit autonome du dépôt entier.
  - **Qodo :** aucune liste fermée de langages n'est publiée pour la revue de PR (`qodo-ai/pr-agent` détecte les langages via l'API Git et s'appuie sur le LLM).
  - **Cursor / Grok Build :** l'acquisition par SpaceX (clôturée le 14 août 2026, `cursor.com/blog/joining-spacex`) et le renommage en Grok Build (30 novembre 2026, `forum.cursor.com`) sont confirmés par annonces officielles.
  - **Gemini CLI :** la licence **Apache-2.0** (`github.com/google-gemini/gemini-cli/blob/main/LICENSE`) et l'authentification **Vertex AI** (`geminicli.com/docs/get-started/authentication/`) sont confirmées.
  - **`anthropics/skills` :** le `README.md` officiel confirme que le dépôt ne contient que des exemples de démonstration (documents Office/PDF, `mcp-builder`, `webapp-testing`, `skill-creator`, `frontend-design`, `brand-guidelines`), sans aucun skill d'audit de code.
- Le « Hunter Agent » de Sonar (« business logic… at 90% precision ») et le graphe de Greptile sont des affirmations marketing non testées. Ce sont les deux concurrents les plus proches sur la logique métier, mais ils sont payants et en SaaS.
- `/code-review <chemin>` en niveau `max` (`--include-pre-existing`) n'a pas été lancé sur un cas du lab : la comparaison avec DeepAudit reste à mesurer.
- Les notes /100 des skills viennent d'un seul relecteur (lecture statique, sans exécution sur `lab/cas/`).
- La recherche de skills sur Agensi a été rapide : rien de dédié à l'audit n'y a été trouvé, mais l'absence exhaustive n'est pas prouvée.

## Droits

Reformulé, citations courtes seulement. Licences des skills étudiés : gianchub code-audit en MIT, Sentry security-review en Apache-2.0 (références dérivées d'OWASP en CC BY-SA 4.0), Trail of Bits en CC-BY-SA-4.0, TheDecipherist en MIT. Si DeepAudit reprend un passage de Trail of Bits ou des références OWASP de Sentry, il devra respecter le partage à l'identique (CC BY-SA). Reprendre une **idée** (niveaux de confiance, phase de contexte) ne pose pas de problème, mais copier du texte en pose.
