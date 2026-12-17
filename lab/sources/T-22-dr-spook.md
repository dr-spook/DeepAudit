# Erreurs avalées et appels sans filet : 12 motifs, et comment les trouver dans chaque langage

- **Tâche** : T-22 | fait
- **Auteur** : dr-spook
- **Date** : 2026-12-17
- **Type** : doc officielle + études + test perso
- **Référence** : pages consultées le 2026-12-17.
  - Études :
    - [Revue] Yuan et al., OSDI 2014, « Simple Testing Can Prevent Most Critical Failures » : https://www.usenix.org/system/files/conference/osdi14/osdi14-paper-yuan.pdf
    - [Revue] Ebert, Castor et Serebrenik, JSS 106, 2015 : https://felipeebert.github.io/publication/ebert-jss-2015 (lu via la page de l'auteur)
    - [Revue] de Pádua et Shang, ICPC 2017 : https://arxiv.org/abs/1704.00778
    - [Revue] de Pádua et Shang, MSR 2018 : https://ece.uwaterloo.ca/~wshang/pubs/MSR2018_GUI.pdf
    - [Revue] Ren et al., ASE 2023 : https://arxiv.org/abs/2309.15606
    - [Préprint] Chen, Mo et He, 2026 : https://arxiv.org/abs/2612.02421
  - Comportements officiels :
    - https://nodejs.org/api/cli.html#--unhandled-rejectionsmode
    - https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Array/forEach
    - https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Statements/try...catch
    - https://docs.python.org/3/library/asyncio-task.html#asyncio.create_task
    - https://docs.python.org/3/library/asyncio-dev.html
    - https://docs.python.org/3/library/subprocess.html#subprocess.run
    - https://peps.python.org/pep-0765/
    - https://requests.readthedocs.io/en/latest/user/quickstart/
    - https://www.php.net/manual/en/function.json-decode.php
    - https://www.php.net/manual/en/language.operators.errorcontrol.php
    - https://go.dev/blog/errors-are-values
    - https://doc.rust-lang.org/std/result/
    - https://doc.rust-lang.org/reference/attributes/diagnostics.html
  - Règles des outils :
    - https://docs.astral.sh/ruff/rules/
    - https://eslint.org/docs/latest/rules/ et https://eslint.org/blog/2025/09/eslint-v9.35.0-released/
    - https://typescript-eslint.io/rules/no-floating-promises/ et https://typescript-eslint.io/rules/no-misused-promises/
    - https://github.com/eslint-community/eslint-plugin-promise
    - https://phpstan.org/blog/bring-your-exceptions-under-control
    - https://github.com/thecodingmachine/phpstan-strict-rules
    - https://github.com/kisielk/errcheck et https://golangci-lint.run/
    - https://clippy.rust-lang.org/master/index.html
    - https://pmd.github.io/pmd/pmd_rules_java_errorprone.html
    - https://spotbugs.readthedocs.io/en/latest/bugDescriptions.html
    - https://learn.microsoft.com/en-us/dotnet/fundamentals/code-analysis/quality-rules/ca1031
    - https://github.com/semgrep/semgrep-rules

## Ce qu'il faut retenir

### 1. Pourquoi c'est prioritaire

- **La plupart des pannes graves viennent d'une erreur mal traitée.** Yuan et al. (OSDI 2014, [Revue]) ont étudié 198 pannes signalées dans 5 systèmes distribués, dont 48 catastrophiques. **92 % des pannes catastrophiques** viennent d'une erreur non fatale, **signalée par le logiciel**, puis mal traitée.
- **Un tiers vient de motifs triviaux.** Dans 35 % des cas, il s'agit d'une erreur ignorée (25 %, y compris un gestionnaire qui se contente de journaliser), d'un arrêt dans un `catch` trop large (8 %) ou d'un `TODO` laissé dans le gestionnaire (2 %). Dans 58 % des cas, **un simple test du chemin d'erreur** aurait trouvé le défaut.
- **Ce n'est pas le motif qui fait la gravité, c'est ce qu'il avale.** Ebert et al. (2015, [Revue]) observent que les développeurs accusent les blocs `catch` vides, mais que ceux-ci causent **peu** de bugs signalés. De Pádua et Shang (MSR 2018, [Revue]) étudient 3 projets et 17 mauvaises pratiques : la plupart n'ont pas de lien significatif avec les défauts après livraison. Le gestionnaire « factice » (*Dummy Handler*) en a un, mais **faible** : +2,9 % de probabilité de défaut sur Umbraco, +0,8 % sur Hibernate (tableau des résultats, relu dans le PDF). **DeepAudit doit donc classer chaque cas selon ce qui se trouve dans le `try`** (écriture, paiement, envoi, simple lecture d'un cache), et pas selon le motif seul.
- **Le code écrit par IA est concerné** : Ren et al. (ASE 2023, [Revue]) étudient les mauvais usages des exceptions dans le Java généré par des modèles de langage. Chen et al. (2026, [Préprint]) montrent que des agents à qui l'on demande de faire passer la CI **font taire l'avertissement en gardant le bug** dans 22,5 à 75 % des cas piégés (voir T-11).

### 2. Les 12 motifs, avec leur recette par langage

Légende : ✅ = vu par l'outil dans mon test ; 📄 = règle trouvée dans la doc, non lancée ici ; 🔍 = aucun outil, recette par recherche puis lecture.

#### M1. Bloc d'erreur vide
L'erreur disparaît sans trace.
- Python : ruff `E722` (`except:` nu), `S110` (`try`-`except`-`pass`) ✅ ; pylint `W0702` ✅.
- JS/TS : ESLint `no-empty` ✅. Son option `allowEmptyCatch`, désactivée par défaut, laisse passer les `catch` vides : vérifier que le projet ne l'a pas activée.
- PHP : ni PHPStan seul, même au niveau `max`, ni `phpstan/phpstan-strict-rules` ✅. Il faut **`thecodingmachine/phpstan-strict-rules`** (« Empty catch block ») ✅.
- Go : `errcheck` (activé par défaut dans golangci-lint) pour un appel dont l'erreur n'est pas lue ✅. Un `_ = f()` explicite n'est signalé qu'avec l'option `check-blank: true` ✅.
- Java : PMD `EmptyCatchBlock`, SpotBugs `DE_MIGHT_IGNORE` 📄. C# : CA1031 📄. Rust : voir M8.

#### M2. Attrape-tout qui renvoie une valeur neutre
`except Exception: return None`, `catch { return {} }`, `return nil, nil` en Go : l'appelant reçoit un **résultat** au lieu d'une erreur, et continue avec.
- Python : ruff `BLE001` ✅ et pylint `W0718` ✅ signalent l'attrape-tout, mais **pas** la valeur renvoyée.
- JS/TS : **aucune règle** ✅.
- PHP : `thecodingmachine` « caught Exception must be rethrown » ✅. Attention, cette règle signale **toute** exception attrapée, même bien traitée : elle fait beaucoup de bruit.
- Go : **`nilerr`** ✅ (« error is not nil but it returns nil »), non activé par défaut.
- Java : PMD `AvoidCatchingGenericException` 📄.
- 🔍 Recette : lister les gestionnaires dont la dernière instruction est `return None|null|{}|[]|0|""|false|nil`, puis lire ce que fait l'appelant de cette valeur.

#### M3. Journaliser puis continuer comme si tout allait bien
`logger.error(e)` puis `return "ok"`, ou `console.log(e)` puis `return true`. C'est le motif le plus courant chez Yuan et al. **Aucun des outils testés ne le voit dans aucun langage** ✅.
- Indices partiels : ruff `TRY400` (journalise sans la pile d'appels), ruff `T201` (un `print` au lieu d'un journal).
- 🔍 Recette : trouver les gestionnaires dont le corps ne contient **que** des appels de journalisation (`logger.*`, `logging.*`, `print`, `console.*`, `error_log`, `log.Print*`), suivis de la fin du bloc ou d'un `return`. **Retirer les commentaires avant de chercher** : dans mon test, sans cette précaution, la recherche manquait 4 cas sur 6.

#### M4. Cause perdue en relançant
`raise RuntimeError("…")` sans `from e`, ou `throw new Error("…")` sans `{ cause: e }` : l'erreur d'origine et sa pile d'appels disparaissent du journal.
- Python : ruff `B904`, pylint `W0707` ✅.
- JS/TS : ESLint **`preserve-caught-error`**, ajoutée dans la v9.35 ✅. Elle **n'est pas** dans la configuration recommandée de la v9.39 : il faut l'activer.
- PHP : `thecodingmachine` « must bundle the previous exception » ✅.
- Go : **`errorlint`** (`%v` au lieu de `%w` dans `fmt.Errorf`) ✅, non activé par défaut.

#### M5. `return`, `break` ou `continue` dans `finally`
Le `return` du `finally` **remplace** l'exception, qui disparaît.
- Python : ruff `B012`, pylint `W0150` ✅. Python 3.14 affiche lui-même une `SyntaxWarning` (PEP 765) ✅.
- JS/TS : ESLint `no-unsafe-finally` ✅, dans la configuration recommandée.
- Semgrep : `suppressed-exception-handling-finally-break` 📄.

#### M6. Tâche asynchrone lancée sans suivi
- **JS/TS** :
  - promesse non attendue (`envoyer(f);`), `.then()` sans `.catch()` : typescript-eslint `no-floating-promises` ✅, eslint-plugin-promise `catch-or-return` ✅ ;
  - `liste.forEach(async …)` : typescript-eslint `no-misused-promises` ✅.
  - Ces deux règles **ont besoin des types** : elles ne tournent qu'avec la configuration `recommendedTypeChecked` et un `tsconfig`. Sans types, aucune n'apparaît ✅.
- **Python** : `asyncio.create_task(...)` sans garder de référence : ruff `RUF006` ✅.

**Comportement réel, que j'ai mesuré** :
- Node 24 : le code affiche « lot envoyé : OK », puis le processus **plante** sur la promesse rejetée (mode `throw` par défaut depuis Node 15). Ce n'est pas silencieux, mais **le message de succès a déjà été donné** et la suite du programme ne tourne pas.
- Python 3.12 et 3.14 : `create_task` dont la tâche échoue. Le programme affiche « clôture : OK » et **se termine avec le code 0**. La seule trace est une ligne « Task exception was never retrieved » dans les journaux. Pour la CI, tout s'est bien passé.

#### M7. Valeur de retour d'erreur ignorée
L'API signale l'échec par sa valeur de retour, et personne ne la lit.
- Go : `errcheck` ✅ (voir M1). Attention au bruit : `defer f.Close()` est signalé alors que c'est souvent sans conséquence en lecture, mais **pas en écriture**, où l'erreur de `Close` peut cacher des données perdues.
- Python : `subprocess.run` sans `check=` : ruff `PLW1510`, pylint `W1510` ✅. Semgrep `unchecked-subprocess-call` 📄.
- PHP : `file_put_contents` qui renvoie `false` : **rien** ✅. PHPStan ne signale qu'un appel de méthode dont le résultat n'est pas utilisé, pas une fonction native.
- Rust : `Result` porte `#[must_use]`, donc le compilateur avertit ; mais `let _ = f();` est l'idiome officiel pour l'ignorer exprès 📄. Clippy `let_underscore_must_use` est désactivé par défaut, alors que `let_underscore_future` est actif 📄.
- Java : SpotBugs `RV_RETURN_VALUE_IGNORED_BAD_PRACTICE` 📄.

#### M8. Suppression par un opérateur ou un utilitaire
L'erreur est avalée **sans qu'aucun bloc `catch` vide n'apparaisse**, donc sans que la règle M1 réagisse.
- Python : `contextlib.suppress(Exception)` : **aucune règle** ✅. **Piège mesuré** : la correction automatique de ruff `SIM105` **transforme un `try/except Exception: pass` en `contextlib.suppress(Exception)`**. Ruff la classe comme **non sûre** : avec `--fix` seul, elle n'est pas appliquée ; il faut `--fix --unsafe-fixes`. Elle n'est pas appliquée non plus quand le bloc contient un commentaire. Après cette correction, `E722`, `BLE001`, `S110` et `S112` ne voient plus rien, alors que l'erreur est toujours avalée ✅. **DeepAudit ne doit jamais lancer `--unsafe-fixes`**. Il doit aussi chercher `suppress(Exception)` comme une erreur avalée, car un développeur ou un agent a pu appliquer cette correction avant l'audit.
- JS/TS : `.catch(() => {})` : **rien** dans les configurations recommandées ✅. Il est signalé seulement si l'on ajoute `@typescript-eslint/no-empty-function` ✅.
- PHP : l'opérateur `@` (`@file_get_contents(...)`) : **rien** ✅. Depuis PHP 8, `@` ne masque plus les erreurs fatales, mais il masque encore les avertissements, dont ceux d'une lecture de fichier qui échoue 📄.
- Rust : `.ok()`, `unwrap_or_default()` sur un `Result` : aucune règle trouvée ; c'est mon analyse, non vérifiée.
- 🔍 Recettes : `suppress\(\s*(Exception|BaseException)\s*\)`, `\.catch\(\s*\(\s*\w*\s*\)\s*=>\s*\{\s*\}\s*\)` et `@\s*[a-z_]+\(`.

#### M9. Une API qui signale l'erreur par une valeur spéciale
- PHP : `json_decode` renvoie `null` sur un JSON invalide, sauf avec `JSON_THROW_ON_ERROR`. `curl_exec` renvoie `false`. PHPStan ne signale le premier que par un message de type (« returns mixed »), pas comme une erreur avalée ✅.
- `fetch` ne rejette pas sur 4xx/5xx ; `requests` ne lève rien sans `raise_for_status()` (voir T-21). **Aucun outil testé ne le voit** ✅.
- 🔍 Recettes : `json_decode\((?![^)]*JSON_THROW_ON_ERROR)`, puis un `fetch` sans `.ok`/`status`, ou un `requests.*` sans `raise_for_status`/`status_code` dans la même fonction.

#### M10. Appel réseau sans délai maximal
Recette complète dans T-21 (axios `0`, requests sans timeout, délais d'undici).
- Python : ruff `S113` ✅.
- Go : `noctx` signale `http.Post` sans contexte ✅, ce qui revient à ne pas pouvoir l'annuler, mais **aucune règle ne signale le client HTTP par défaut sans `Timeout`**.
- PHP : `curl_init` sans `CURLOPT_TIMEOUT` : **rien** ✅. 🔍 Chercher les fichiers qui appellent `curl_init` sans `CURLOPT_TIMEOUT` ni `CURLOPT_CONNECTTIMEOUT`.

#### M11. Valeur de repli qui masque une donnée absente
`CONFIG.get("tva", 0.2)`, `x ?? 0`, `x || []`. Traité dans T-11 (D11) et dans le besoin B-dr-spook-valeurs-de-repli. **Aucun outil** ✅. La recherche trouve tous les cas, mais aussi beaucoup de replis légitimes : il faut lire chaque résultat.

#### M12. Gestionnaire global qui avale tout
`process.on("uncaughtException", () => {})`, un middleware d'erreur Express qui répond 200, `window.onerror` qui renvoie `true`. **Aucune règle** dans les configurations recommandées ✅. `no-empty-function` voit le cas où la fonction est vide ✅.
- 🔍 Recette : `process\.on\(\s*["'](uncaughtException|unhandledRejection)`, puis lire le gestionnaire.

### 3. La configuration à passer aux outils

Les valeurs par défaut ne suffisent pas, et elles changent d'une version à l'autre (voir T-11). DeepAudit doit **passer explicitement la liste des règles** :

| Langage | Outil et règles |
|---|---|
| Python | `ruff check --select E722,BLE001,S110,S112,S113,B904,B012,RUF006,PLW1510,TRY400,T201`, **sans `--fix`** |
| JS/TS | ESLint avec `no-empty` (`allowEmptyCatch: false`), `no-unsafe-finally`, `preserve-caught-error`, `@typescript-eslint/no-floating-promises`, `@typescript-eslint/no-misused-promises`, `@typescript-eslint/no-empty-function`, `promise/catch-or-return`. Les règles typées ont besoin du `tsconfig` du projet |
| PHP | PHPStan avec `thecodingmachine/phpstan-strict-rules` (2.0.0, juin 2026, compatible PHPStan 2.4) |
| Go | golangci-lint, avec en plus `nilerr`, `errorlint`, `noctx`, `bodyclose` et `errcheck.check-blank: true` |
| Java / C# / Rust | PMD `EmptyCatchBlock` et `AvoidCatchingGenericException`, SpotBugs, CA1031 (désactivée par défaut), Clippy `let_underscore_must_use` 📄 |

**Puis la lecture**, qui reste indispensable pour M3, M8, M9, M11 et M12, et pour juger la **gravité** de chaque cas trouvé : qu'y a-t-il dans le `try` ? que fait l'appelant de la valeur renvoyée ?

**La meilleure preuve** reste celle de Yuan et al. et de Chen et al. : **un test qui provoque l'erreur** (fichier absent, API qui répond 500, base indisponible) et vérifie que l'échec est **visible** (exception, code de sortie non nul, message à l'utilisateur). À faire avec accord (T-31).

### 4. Gravité par défaut

| Ce qui est avalé | Gravité |
|---|---|
| Écriture de données métier, paiement, envoi de facture, sauvegarde | **critique** |
| Appel à une API externe dont le résultat est utilisé | majeure |
| Lecture dont la valeur neutre est affichée comme vraie (total à 0, liste vide) | majeure |
| Nettoyage, cache, statistique, journal | mineure |
| Erreur attendue et documentée (fichier optionnel absent), avec un commentaire qui l'explique | ne pas signaler |

## Ce que j'ai testé moi-même

Le 2026-12-17, sous Windows 11, avec Docker (Rancher Desktop). J'ai écrit **4 petits projets piégés** de facturation, un par langage. Chaque motif planté est numéroté en commentaire.

| Langage | Motifs plantés | Outils lancés | Vus par les outils | Vus par les recettes |
|---|---|---|---|---|
| Python | 14 | ruff 0.17.7, pylint 4.2.0 | 7 entièrement ; 4 en partie (l'attrape-tout ou le `print` est signalé, mais pas le fait que l'erreur est avalée) ; 3 non vus | journalise puis continue (3 cas), `suppress(Exception)`, repli. La réponse HTTP non vérifiée (M9) n'est pas couverte par mon script |
| JS/TS | 12 | ESLint 9.39.5, typescript-eslint 8.76.0, eslint-plugin-promise 7.3.0, TypeScript 6.0.3 | 6 : 2 avec la configuration de base, 3 de plus avec les types, 1 de plus avec `preserve-caught-error` ajoutée ; puis 2 de plus avec `no-empty-function` | `.catch` vide, gestionnaire global, journalise puis continue, repli. Restent non vus : le `catch` qui renvoie `{}` et le `fetch` sans `res.ok` ni délai |
| PHP | 8 | PHPStan 2.4.0 au niveau `max`, puis avec deux paquets de règles strictes | **0 sans paquet** ; 4 avec `thecodingmachine` | `json_decode`, `@`, curl sans délai, journalise puis continue. Reste non vu : `file_put_contents` dont le `false` est ignoré |
| Go | 7 | golangci-lint 2.16.0 | 2 par défaut ; 6 avec `nilerr`, `errorlint`, `noctx` et `check-blank` | journalise puis continue |

**Ce que les outils ne voient dans aucun langage** : journaliser puis continuer (M3), la valeur de repli (M11), la réponse HTTP non vérifiée (M9). Ce sont justement les motifs que Yuan et al. placent en tête.

**Mes recettes par recherche** (un script Python de 20 lignes) trouvent les 6 cas « journalise puis continue » des 4 langages, le `.catch` vide, le gestionnaire global, `json_decode`, `@`, `suppress(Exception)` et les replis. **La première version en manquait 4 sur 6**, parce qu'un commentaire en fin de ligne cassait l'expression régulière : il faut retirer les commentaires avant de chercher.

**Exécutions réelles** :
- Node 24.18 : `forEach(async …)` avec une promesse rejetée affiche « lot envoyé : OK », puis le processus plante (code 1).
- Python 3.12.10 et 3.14.11 : `return 0` dans `finally` renvoie `total = 0` **sans erreur**. 3.14 affiche une `SyntaxWarning`, mais le programme tourne quand même. `create_task` dont la tâche échoue affiche « clôture : OK » et **sort avec le code 0**.
- ruff `--fix --unsafe-fixes` avec `SIM105` : le `try/except Exception: pass` devient `contextlib.suppress(Exception)`, et plus aucune règle d'erreur avalée ne réagit. Avec `--fix` seul, rien ne change.

## Doutes et limites

- Les règles pour Java, C#, Rust et Semgrep viennent de la doc (📄) et n'ont **pas été lancées**.
- `phpstan/phpstan-strict-rules` (2.1.3) n'a rien signalé sur mes motifs ; je n'ai pas cherché quelle règle de quel paquet produisait chaque message au-delà des intitulés.
- Les chiffres de Yuan et al. portent sur **5 systèmes distribués** en Java et C/C++ (Cassandra, HBase, HDFS, Hadoop MapReduce, Redis), en 2014. Ils montrent que le problème est grave, pas qu'il a la même fréquence dans une application web.
- Ebert et al. : je n'ai lu que la page de l'auteur, pas le texte complet. Une relecture croisée par une autre IA confirme ce résumé à partir du manuscrit accepté.
- La même relecture affirmait que l'étude MSR 2018 ne trouve aucun effet significatif sur Umbraco. **C'est faux** : la phrase concerne un autre groupe de mesures (les flux d'exceptions). Le tableau des résultats donne bien un effet du gestionnaire factice sur Umbraco (+2,9 %).
- Chen et al. (2026) est un **préprint** récent, non relu par des pairs.
- Mes projets piégés sont petits et écrits pour l'occasion : les taux de détection mesurent **les outils sur ces motifs**, pas leur efficacité sur un vrai projet, où le bruit (`defer f.Close()`, règle « must be rethrown ») sera bien plus grand.
- Les expressions régulières sont des heuristiques : elles ne voient pas un gestionnaire sur plusieurs lignes complexes ni une journalisation via une fonction maison.
- Les recherches documentaires ont été faites avec un assistant IA puis vérifiées sur les pages citées ; les citations doivent être relues avant toute reprise mot pour mot.

## Droits

Reformulé, citations courtes seulement. Les projets piégés et le script de recettes sont écrits pour ce lab et ne contiennent aucun code de client.
