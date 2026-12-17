# Évaluer la qualité réelle des tests : 11 signaux, et pourquoi la couverture ne suffit pas

- **Tâche** : T-25 | fait
- **Auteur** : dr-spook
- **Date** : 2026-12-17
- **Type** : études + doc officielle + test perso
- **Référence** : pages consultées le 2026-12-17.
  - Études :
    - [Revue] Inozemtseva et Holmes, ICSE 2014 : https://www.cs.ubc.ca/~rtholmes/papers/icse_2014_inozemtseva.pdf
    - [Revue] Just et al., FSE 2014 : https://homes.cs.washington.edu/~rjust/publ/mutants_real_faults_fse_2014.pdf
    - [Revue] Petrović et Ivanković, ICSE-SEIP 2018 : https://research.google/pubs/state-of-mutation-testing-at-google/
    - [Revue] Petrović, Fraser, Ivanković et Just, IEEE TSE 2021 : https://research.google/pubs/practical-mutation-testing-at-scale-a-view-from-google/
    - [Revue] Niedermayr, Juergens et Wagner, CSED 2016 : https://arxiv.org/abs/1611.07163
    - [Revue] Vera-Pérez et al., EMSE 2019 : https://arxiv.org/abs/1807.05030
    - [Revue] Bekmyradov et al., ESEM 2026 : https://drops.dagstuhl.de/storage/00lipics/lipics-vol394-esem2026/LIPIcs.ESEM.2026.95/LIPIcs.ESEM.2026.95.pdf
    - [Revue] MutGen, IEEE TSE 2026 : https://arxiv.org/abs/2506.02954
    - Catalogue des « odeurs de test » de tsDetect : https://testsmells.org/pages/testsmells.html
    - [Blog] Martin Fowler, TestCoverage, 2012 : https://martinfowler.com/bliki/TestCoverage.html
  - Outils :
    - https://github.com/boxed/mutmut et https://pypi.org/project/mutmut/
    - https://stryker-mutator.io/docs/stryker-js/introduction/ et https://stryker-mutator.io/docs/stryker-js/incremental/
    - https://pitest.org/quickstart/maven/
    - https://infection.github.io/guide/
    - https://mutants.rs/in-diff.html
    - https://github.com/go-gremlins/gremlins
    - https://coverage.readthedocs.io/en/latest/branch.html
    - https://docs.pytest.org/en/stable/changelog.html (8.4.0, tests async)
    - https://docs.pytest.org/en/stable/explanation/goodpractices.html (découverte des tests)
    - https://docs.pytest.org/en/stable/how-to/skipping.html (xfail)
    - https://docs.python.org/3/library/unittest.mock.html
    - https://docs.astral.sh/ruff/rules/
    - https://github.com/vitest-dev/eslint-plugin-vitest et https://github.com/jest-community/eslint-plugin-jest
    - https://jestjs.io/docs/asynchronous et https://vitest.dev/api/expect.html

## Ce qu'il faut retenir

### 1. Ce que la couverture dit, et ce qu'elle ne dit pas

- **Elle dit ce qui n'est pas testé** : une ligne jamais exécutée par les tests n'est certainement pas protégée. C'est son seul usage fiable (Fowler ; Inozemtseva et Holmes).
- **Elle ne dit pas si ce qui est exécuté est vérifié.** Un test sans assertion fait monter la couverture autant qu'un bon test. Inozemtseva et Holmes (ICSE 2014, [Revue], 31 000 suites de tests sur 5 systèmes Java) trouvent une corrélation **faible à modérée** entre couverture et efficacité quand on tient compte du nombre de tests, et concluent que la couverture **ne doit pas être un objectif de qualité**.
- **Mon test le montre directement** (détails plus bas) :

| Suite de tests | Couverture des lignes | Score de mutation |
|---|---|---|
| Python, tests faibles | **87 %** | **43 %** (23 mutants tués sur 54) |
| Python, tests solides | 97 % | **98 %** (53 sur 54) |
| JS, tests faibles | **71 %** | **7 %** (2 sur 29) |
| JS, tests solides | non mesurée | **100 %** (29 sur 29) |

  Les deux suites Python ont presque la même couverture, mais l'une protège le code et l'autre non.
- **Préférer la couverture des branches** : coverage.py ne la mesure pas par défaut, il faut `--branch`. Elle signale les `if` dont une seule issue a été testée (« branche partielle »).

### 2. Le test par mutation, la vraie mesure

Principe : l'outil modifie le code (un `*` devient `/`, `and` devient `or`, `>` devient `>=`) et relance les tests. Si les tests restent verts, le « mutant » **survit** : cette modification n'est protégée par aucun test.

- Just et al. (FSE 2014, [Revue]) : sur 357 vraies erreurs, **73 %** sont couplées à des mutants. Tuer les mutants revient donc, la plupart du temps, à détecter de vraies erreurs.
- **Code exécuté sans être vérifié** : Niedermayr et al. (CSED 2016, [Revue]) appellent « pseudo-testée » une méthode dont on peut **vider le corps** sans qu'aucun test n'échoue. Sur leurs projets, c'est **11,41 %** des méthodes couvertes en moyenne par les tests unitaires, et **35,48 %** par les tests système. Vera-Pérez et al. (EMSE 2019, [Revue]) en trouvent dans tous les projets étudiés.
- Google l'utilise en revue de code. Les mutants ne sont produits que sur les lignes modifiées et couvertes, et **75 % des mutants signalés ont été jugés utiles** par les développeurs (Petrović et Ivanković, 2018, [Revue]). L'outil est utilisé par plus de 24 000 développeurs (TSE 2021).
- Pour un audit, **limiter la mutation aux fonctions critiques** : c'est rapide (55 mutants en moins d'une seconde dans mon test) et cela répond à la vraie question.
- Outils par langage :
  - Python : **mutmut** (3.10.0, fonctionne aussi sous Windows, plus lentement) ou cosmic-ray ;
  - JS/TS : **Stryker**, avec Vitest, Jest ou Mocha ; le mode `--incremental` ne teste que le code modifié ;
  - Java : **PIT** ;
  - PHP : **Infection**, avec `--git-diff-lines` pour les seules lignes modifiées ;
  - Rust : **cargo-mutants**, avec `--in-diff` ;
  - Go : **Gremlins** (encore en version 0.x).
- **Les tests écrits par IA sont concernés.** Bekmyradov et al. (ESEM 2026, [Revue]) génèrent des tests pour SAP HANA, une grosse base de données industrielle en C++. Dans le meilleur réglage, GPT-5 avec le code et les en-têtes, le score de mutation n'est que de **25,2 %**. Claude atteint **17,5 %** dans le même réglage. Les auteurs notent que le modèle « privilégie la compilation à la qualité du test, avec des assertions faibles ». **Nuance** : les tests écrits par les développeurs de SAP HANA ne font guère mieux (30,4 % dans la comparaison réduite), et sur LevelDB, un projet open source, les tests générés égalent les tests existants. C'est un cas industriel difficile, pas une moyenne. L'article MutGen (TSE 2026, [Revue]) cite des suites à **100 % de couverture et 4 % de score de mutation**.

### 3. Les 11 signaux, avec leur recette

Légende : ✅ = vu dans mon test ; 📄 = doc seulement ; 🔍 = recette par lecture de l'arbre syntaxique (mon script, voir plus bas).

| # | Signal | Ce qu'il cache | Python | JS/TS (Vitest, Jest) |
|---|---|---|---|---|
| S1 | **Test sans assertion** | Le test exécute le code et ne vérifie rien : il ne peut échouer que si le code plante | 🔍 ✅ (aucune règle ruff) | `vitest/expect-expect`, `jest/expect-expect` ✅ |
| S2 | **Assertion toujours vraie ou trop faible** : `is not None`, `toBeDefined()`, `assert (x, "msg")`, `isinstance` seul | Le test passe quelle que soit la valeur calculée | Tuple : ruff `F631` et un avertissement de pytest ✅ ; `is not None` : 🔍 ✅ | **Aucune règle** pour `toBeDefined()` ✅ ; 🔍 chercher `toBeDefined\|toBeTruthy\|not.toBeNull` |
| S3 | **Oracle calculé par le code testé** : `attendu = f(x)` puis `assert f(x) == attendu` | Le test compare le code à lui-même : il ne peut jamais échouer | 🔍 ✅ | **Aucune règle** ✅ ; même recette |
| S4 | **Test désactivé** : `skip`, `xfail`, `it.skip`, `xit`, `@Disabled`, test commenté | Le chemin le plus délicat est souvent celui qui a été désactivé | 🔍 ✅ ; `pytest -rs` liste les tests sautés. `xfail` n'est **pas strict par défaut** : le test reste vert qu'il échoue ou non | `vitest/no-disabled-tests` ✅, `no-commented-out-tests` 📄 |
| S5 | **Tout est simulé** : la fonction testée appelle des mocks qui renvoient les valeurs attendues | Le test vérifie les mocks, pas le calcul | 🔍 ✅ (simulations sans aucune comparaison de résultat) | 🔍 même recette avec `vi.mock`, `jest.mock`, `vi.spyOn` |
| S6 | **Fausse assertion de mock** : `m.called_once_with(...)` au lieu de `m.assert_called_once_with(...)` | L'appel ne vérifie rien, il renvoie un nouveau mock | Python **3.12** lève une `AttributeError` ✅ (ticket CPython n° 100690, fusionné en janvier 2023) ; jusqu'à 3.11, l'appel crée un nouveau mock sans rien dire. ruff `PGH005` ne l'a **pas** vu ✅. 🔍 ✅ | `vitest/prefer-called-exactly-once-with` 📄 |
| S7 | **Test asynchrone qui n'attend pas** | Le test se termine avant l'assertion | `async def test_` sans plugin : **échec depuis pytest 8.4**, ignoré avec un simple avertissement avant ✅ | Une assertion dans un `.then()` non attendu : le test est **marqué réussi**, mais Vitest 5 signale une « Unhandled Rejection » et sort en erreur ✅. Règle `vitest/valid-expect-in-promise` ✅ |
| S8 | **Échec avalé dans le test** : `try: assert … except AssertionError: pass`, `try { expect(...) } catch {}` | Le test ne peut pas échouer | 🔍 ✅. **ruff `SIM105` propose de le réécrire en `contextlib.suppress(AssertionError)`** : ne jamais appliquer (voir T-22) | **Aucune règle** dans `recommended` ✅ ; 🔍 chercher `catch` dans les fichiers de test |
| S9 | **Assertion conditionnelle** : `if r > 0: assert …` | Si la condition est fausse, rien n'est vérifié | 🔍 ✅ | `vitest/no-conditional-expect` ✅ |
| S10 | **Test jamais découvert** : fichier hors motif (`verif_*.py` au lieu de `test_*.py`), fonction sans préfixe `test`, classe de test avec `__init__` | Le test existe, il est peut-être même faux, mais **ne tourne jamais** | 🔍 ✅ : comparer aux motifs `test_*.py`, `*_test.py`, `test*`, `Test*` | Comparer à `include` de la configuration (`**/*.{test,spec}.?(c\|m)[jt]s?(x)` par défaut) 📄 |
| S11 | **Chemin critique jamais vérifié** | Les calculs d'argent, de dates ou d'état (T-02, T-28) n'ont aucune assertion qui compare leur résultat | 🔍 ✅ (voir ci-dessous) | Même recette |

**Les règles des outils ne suffisent pas** : en Python, ruff ne voit que S2 (tuple) ; en JS, la configuration recommandée de `@vitest/eslint-plugin` voit S1, S4, S7 et S9, mais ni S2, ni S3, ni S5, ni S8.

### 4. Relier les tests aux calculs critiques (S11)

1. **Partir de la liste des fonctions critiques** trouvées ailleurs dans l'audit : argent, arrondis, TVA, dates, droits d'accès, changements d'état (T-02, T-28, T-15).
2. Pour chacune, chercher **une assertion réellement lancée qui compare son résultat** à une valeur écrite en dur. Ne comptent pas :
   - les tests désactivés ou en `xfail` non strict ;
   - les assertions dans un `try` qui avale `AssertionError` ;
   - les oracles calculés par la fonction elle-même ;
   - les assertions faibles (`is not None`).
3. **Signaler les fonctions critiques sans aucune assertion de ce type**, avec la gravité de la fonction elle-même.
4. **Prouver**, avec accord (T-31) : lancer un test par mutation **sur ces seules fonctions**. Un mutant qui survit dans un calcul d'argent est une preuve concrète, à citer dans le rapport (par exemple : « `montant * taux` remplacé par `montant / taux` : tous les tests restent verts »).
5. **Vérifier que la mutation a bien eu lieu** avant de conclure (leçon de T-11).

### 5. Gravité par défaut

| Constat | Gravité |
|---|---|
| Fonction critique (argent, droits, état) sans aucune assertion réelle, ou dont des mutants survivent | **majeure** |
| Test d'un chemin critique désactivé ou jamais découvert | majeure |
| S1, S2, S3, S5, S8 sur du code non critique | mineure |
| Couverture faible sur du code non critique | information, pas un défaut |

## Ce que j'ai testé moi-même

Le 2026-12-17, sous Windows 11 et dans des conteneurs Linux (Docker). J'ai écrit un **petit module de facturation** (arrondi, total HT, TVA, remise, pénalité de retard, total TTC, envoi), en Python et en JavaScript. Pour chacun, j'ai écrit **deux suites de tests** : une faible, avec un signal planté par test, et une solide.

**Python** (pytest 9.2.0, coverage.py, ruff 0.17.7, mutmut 3.10.0 dans `python:3.12-slim`) :
- Tests faibles : **tous verts**, 87 % de lignes couvertes, 83 % en comptant les branches.
- **mutmut : 31 mutants survivent sur 54.** Par fonction :
  - `penalite_retard` : 14 sur 14 survivent (test désactivé) ;
  - `remise` : `and` remplacé par `or` survit (oracle calculé par le code testé) ;
  - `tva` : `*` remplacé par `/` survit (assertion `is not None`) ;
  - `total_ttc` : 7 mutants survivent (tout est simulé).
- Tests solides : 97 % de couverture, **1 seul survivant**. Ce survivant est instructif : il change la valeur par défaut `fidele=False` en `True`, et aucun test n'appelait `total_ttc` sans `fidele` avec un total de plus de 1 000. **La mutation trouve un trou que la couverture ne voit pas**, même dans une bonne suite.
- Deux pièges sont **désormais attrapés par les outils eux-mêmes** : le test `async` sans plugin échoue (pytest 9.2), et `m.called_once_with` lève une erreur (Python 3.12). Sur des versions plus anciennes, ils seraient restés silencieux : **DeepAudit doit noter les versions de pytest et de Python du projet**.

**JavaScript** (Vitest 5.1.2, @vitest/eslint-plugin 1.6.28, Stryker 10.1.1) :
- Tests faibles : 71 % des instructions couvertes, **score de mutation 7 %** (2 mutants tués sur 29).
- Tests solides : **100 %** (29 sur 29).
- Le test avec un `.then()` non attendu est **marqué réussi** alors que son assertion est fausse. Vitest affiche ensuite « Unhandled Rejection » et sort en erreur, mais seulement parce que l'assertion échouait : une assertion juste dans un `.then()` non attendu passe sans rien dire. Stryker refuse de démarrer tant que cette erreur existe.

**Mon script de détection** (100 lignes de Python, lecture de l'arbre syntaxique sans rien exécuter) :
- Sur les tests faibles, il trouve **les 10 signaux plantés** (S1 à S10). Il désigne aussi les **7 fonctions** dont aucune assertion réelle ne vérifie le résultat, soit exactement celles où mutmut trouve des survivants ou n'a aucun test.
- Sur les tests solides : **aucun faux positif**. Il signale seulement `envoyer`, qui n'avait effectivement aucun test.

## Doutes et limites

- Le script ne couvre que **pytest**. La version JS repose sur `@vitest/eslint-plugin` plus des recherches de texte, non automatisées ici.
- Le module testé est petit : sur un vrai projet, le test par mutation de **tout** le code peut prendre des heures. D'où la recommandation de le limiter aux fonctions critiques ou aux lignes modifiées.
- La couverture de la suite JS solide n'a pas pu être lue : le rapport de couverture ne s'est pas affiché dans ce dossier. Le score de mutation de 100 % a bien été mesuré.
- Non vérifié ⚠️ :
  - les seuils de couverture conseillés par le blog de tests de Google ;
  - les lieux de publication de tsDetect et de Spadini et al. ;
- **Correction d'une fiche précédente** : T-11 dit que mutmut 3 n'est pas pris en charge nativement sous Windows. C'est dépassé : la version 3.10.0 fonctionne sous Windows, plus lentement. J'ai corrigé T-11.
- Une relecture croisée par une autre IA a apporté trois précisions, que j'ai vérifiées dans les PDF et sur GitHub avant de les intégrer : les chiffres de Niedermayr et al., la version 3.12 pour `called_once_with`, et la portée du chiffre de Bekmyradov et al. J'y ai ajouté moi-même la comparaison avec les tests écrits par les développeurs (30,4 %), qui figure dans l'article.
- Les recherches documentaires ont été faites avec un assistant IA puis vérifiées sur les pages citées ; relire les citations avant toute reprise mot pour mot.

## Droits

Reformulé, citations courtes seulement. Le module, les tests et le script sont écrits pour ce lab et ne contiennent aucun code de client.
