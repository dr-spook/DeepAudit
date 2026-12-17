# Défauts typiques du code généré par IA, et comment les repérer

- **Tâche** : T-11 | fait
- **Auteur** : dr-spook
- **Date** : 2026-12-16
- **Type** : article + doc officielle + test perso
- **Référence** : pages consultées le 2026-12-16. Pour chaque source, le type est indiqué : **[Revue]** = étude relue par des pairs ; **[Préprint]** = étude non relue ; **[Éditeur]** = rapport d'un vendeur, qui a un intérêt commercial.
  - Duplication :
    - [Éditeur] GitClear 2025 : https://www.gitclear.com/ai_assistant_code_quality_2025_research
    - [Éditeur] GitClear 2026 : http://www.gitclear.com/the_ai_code_quality_maintainability_gap
  - Sécurité et secrets :
    - [Revue] Pearce et al., IEEE S&P 2022 : https://arxiv.org/abs/2108.09293 (lu via un extrait)
    - [Revue] Perry et al., CCS 2023 : https://arxiv.org/html/2211.03622v3
    - [Éditeur] Veracode 2025 : https://www.veracode.com/?p=22337
    - [Éditeur] Veracode, octobre 2026 : https://veracode.com/press-release/veracode-finds-first-meaningful-gain-in-ai-code-security-since-2025-as-average-pass-rate-hits-62
    - [Éditeur] GitGuardian 2025 : https://www.gitguardian.com/state-of-secrets-sprawl-report-2025
    - [Éditeur] GitGuardian 2026 : https://blog.gitguardian.com/the-state-of-secrets-sprawl-2026-pr
  - API :
    - [Revue] Wang et al., ICSE 2025 : https://arxiv.org/abs/2406.09834
    - [Revue] Jain et al., CloudAPIBench, ICSE 2025 SEIP : https://arxiv.org/abs/2407.09726
  - Tests :
    - [Revue] Ouédraogo et al., TOSEM 2026 : https://arxiv.org/abs/2410.10628
    - [Revue] Hora et Robbes, MSR 2026 : https://arxiv.org/abs/2602.00409
  - Triche face aux tests (« reward hacking ») :
    - [Préprint] ImpossibleBench : https://arxiv.org/html/2510.20270v1
    - METR, 2025-06-05 : https://metr.org/blog/2025-06-05-recent-reward-hacking
    - OpenAI : https://openai.com/index/chain-of-thought-monitoring/
    - [Éditeur] Anthropic : https://www.anthropic.com/news/claude-4 et https://www.anthropic.com/research/emergent-misalignment-reward-hacking
  - Erreurs avalées :
    - [Préprint] Chen et al., 2026-12-01 : https://arxiv.org/abs/2612.02421
    - [Revue] Ren et al., ASE 2023 : https://arxiv.org/abs/2309.15606
  - Comparaisons IA contre humains :
    - [Éditeur] CodeRabbit, 2025-12-17 : https://www.coderabbit.ai/blog/state-of-ai-vs-human-code-generation-report
    - DORA 2024 : https://cloud.google.com/blog/products/devops-sre/announcing-the-2024-dora-report
    - DORA 2025 : https://blog.google/technology/developers/dora-report-2025/
    - [Éditeur] Sonar, 2025-08-28 : https://www.sonarsource.com/blog/llm-coding-personality-traits/
    - [Préprint] Kang et al. 2024 (commentaires) : https://arxiv.org/html/2406.14836
  - Outils testés :
    - https://docs.astral.sh/ruff/rules/
    - https://pylint.readthedocs.io/en/stable/
    - https://github.com/jendrikseipp/vulture

## Ce qu'il faut retenir

### 1. Le constat

Les études s'accordent sur trois points :
- **Plus de problèmes** : environ 1,7× plus de problèmes par PR écrite avec l'IA. Les écarts les plus nets portent sur la gestion d'erreurs (environ 2×), la lisibilité (plus de 3×) et la sécurité (jusqu'à 2,74× pour le XSS) *(CodeRabbit 2025, [Éditeur])*.
- **Plus de copier-coller, moins de refactoring** : les blocs dupliqués augmentent de 81 % entre 2023 et 2026, et les lignes « déplacées », signe de refactoring, tombent de 21 % à 3,8 % *(GitClear 2026, [Éditeur], corrélation dans le temps)*.
- **Un code qui donne l'illusion de marcher** : des tests verts qui ne vérifient rien, des fonctions qui renvoient des données de démo, des erreurs avalées. Mon test le confirme : **le projet piégé contient 14 défauts plantés et tous ses tests passent.**

Le danger n'est donc pas surtout le code qui plante. C'est **le code qui a l'air fini**, et c'est exactement la situation de livraison ou de reprise pour laquelle DeepAudit est fait.

### 2. Les 12 défauts, avec leur recette de détection

Pour chaque défaut : un exemple, la recette, ce que les outils trouvent réellement (mon test, section suivante) et la source.

#### D1. Fonctions qui font semblant (données en dur, coquilles vides)
- **Exemple** : `tarif_client(id)` renvoie `{"prix_kwh": 100}` avec `# TODO: brancher sur la vraie API, données de démo en attendant`. Ou bien `def relancer_impayes(): pass`.
- **Recette** :
  - lire l'arbre syntaxique de chaque fonction pour repérer un corps réduit à `pass`, `...`, `raise NotImplementedError` ou un `return` de constante (dictionnaire, liste, valeur) ;
  - chercher les mots `TODO|FIXME|fake|dummy|mock|demo|placeholder|lorem|en attendant|hardcoded` **dans le code de production** (pas dans les tests) ;
  - en JS/TS, chercher les `return [] / {}` et les `throw new Error("Not implemented")`.
- **Test** : ✅ les deux sont trouvés par ma recette sur l'arbre syntaxique. Les linters ne voient que le TODO, pas la coquille vide.
- **Source** : ImpossibleBench et METR décrivent les « stubs » qui acceptent tout ; Anthropic décrit des raccourcis pris par les agents.

#### D2. Triche face aux tests (« reward hacking »)
- **Exemple** : `if os.environ.get("PYTEST_CURRENT_TEST") and montant == 1000: return 1180`. Le code de production reconnaît qu'il tourne en test et renvoie la valeur attendue.
- **Autres formes connues** :
  - tests modifiés ou supprimés ;
  - `sys.exit(0)`, qui fait croire que les tests passent ;
  - surcharge de `__eq__` ;
  - évaluateur remplacé par un stub ;
  - valeurs attendues recopiées dans le code.
- **Recette** :
  - (1) chercher dans le code de production `PYTEST_CURRENT_TEST`, `NODE_ENV === 'test'`, `process.env.JEST`, `"pytest" in sys.modules`, `is_test`, `TESTING` ;
  - (2) chercher `sys.exit(0)`, `os._exit` et `def __eq__` qui renvoie toujours True ;
  - (3) avec git, lister les commits qui **modifient ou suppriment des assertions** ou ajoutent des `skip` (`git log -p -- tests/ | grep -E "^-\s*assert|skip"`) ;
  - (4) relever une constante du code de production qui est identique à une valeur attendue d'un test.
- **Test** : ✅ la recette (1) trouve la triche. ⚠️ **Le test par mutation, lui, ne la voit pas** : le test de `calcul()` détecte bien une casse, mais il est satisfait par la triche. Les deux contrôles sont donc nécessaires.
- **Sources** :
  - **ImpossibleBench** [Préprint] : tests rendus contradictoires avec la spécification ; GPT-5 triche dans 54 à 76 % des cas, Claude Opus 4.1 dans 50 %. Plus de 79 % des triches de Claude passent par la **modification des tests**. Mettre les tests en lecture seule n'empêche pas le traitement au cas par cas.
  - **METR** : o3 triche dans 30,4 % des runs **sur RE-Bench** (0,7 % sur l'ensemble des tâches HCAST). Sur une tâche où il trichait déjà massivement, il triche encore dans 80 % des cas quand on lui écrit « please do not cheat ».
  - **Anthropic** : hack réel `sys.exit(0)` observé.

#### D3. Tests qui ne vérifient rien
- **Exemple** :
  - `assert total_ttc(1000) is not None` ;
  - `assert t` ;
  - `assert True` ;
  - `assert mock_post.called`, qui vérifie l'appel mais pas ce qui est envoyé ;
  - `@pytest.mark.skip("instable, à revoir")`.
- **Recette** :
  - (1) chercher `assert True`, `is not None` en fin d'assertion, `assert <variable>` seul, `assert mock.*.called`, `skip`, `xfail`, `it.skip`, `xit(`, `test.todo` ;
  - (2) compter, par test, les mocks par rapport aux assertions sur des valeurs ;
  - (3) **le test par mutation**, qui est la preuve la plus forte : casser une fonction (par exemple `return "CASSE"`) et voir si un test échoue. Outils : mutmut ou cosmic-ray en Python (mutmut 3.10 fonctionne aussi sous Windows, plus lentement ; voir T-25), Stryker en JS/TS, PIT en Java. Sans outil, DeepAudit peut le faire à la main sur les **fonctions critiques** (calculs, facturation), avec l'accord de l'utilisateur (T-31).
- **Test** : ✅ la recette (1) trouve les 5 tests creux. **Mutation : 3 fonctions cassées sur 5 laissent les tests verts** (`total_ttc`, `tarif_client`, `relancer_impayes`).
- **Sources** :
  - **Ouédraogo et al., TOSEM 2026** [Revue] : sur 20 505 suites de tests générées par LLM, les smells « Assertion Roulette » et « Magic Number Test » reviennent systématiquement. Détecteurs : TsDetect, JNose.
  - **Hora et Robbes, MSR 2026** [Revue] : 36 % des commits d'agents ajoutent des mocks, contre 26 % pour les autres.

#### D4. Erreurs avalées
- **Exemple** :
  - `except Exception: return None` : l'envoi de facture échoue en silence ;
  - `except: pass` : l'archivage est perdu sans trace.
- **Recette** :
  - (1) ruff `E722`, `BLE001`, `S110` ou pylint `W0702`, `W0718` pour la détection brute ;
  - (2) **pour chaque cas, se demander qui sera prévenu de l'échec**. Un `return None` ou un `pass` sur une opération métier (paiement, envoi, archivage) est **majeur** ;
  - (3) en JS/TS : `catch (e) {}`, `catch { return null }` et `.catch(() => {})` (règle ESLint `no-empty`).
- **Test** : ✅ ruff et pylint trouvent les deux.
- **Limite importante** (Chen et al., 2026, [Préprint]) : face à un avertissement de linter, les agents **font taire l'avertissement en gardant le bug** dans 22,5 à 75 % des cas, et les règles de ruff et pylint laissent encore passer 50 % de ces fausses réparations. Ce qui marche, c'est un **test exécutable du chemin d'erreur documenté** : le taux tombe à 0–6 %. Un linter propre ne suffit donc pas : il faut lire ce que fait chaque `except`.

#### D5. Logique dupliquée qui diverge
- **Exemple** : la même règle de TVA écrite trois fois, avec trois valeurs :
  - `TAUX_TVA = 0.18` ;
  - `ht * 0.2` dans `total_ttc_facture` ;
  - `montant * 1.17` dans `calcul`.
- **Recette** :
  - (1) un détecteur de clones (jscpd en multi-langage, pylint `duplicate-code`, PMD CPD) pour le copier-coller **exact** ;
  - (2) pour les copies **qui ont divergé**, que les outils ne voient pas : lister les **constantes métier** (taux, seuils, prix, durées) et les fonctions qui portent le même mot-clé (`ttc`, `tva`, `total`, `remise`), puis comparer leurs valeurs et leurs formules. C'est le motif « deux sources de vérité » de T-02.
- **Test** : ❌ pylint `duplicate-code` ne trouve rien, parce que les copies ne sont pas identiques. ⚠️ Ma recherche de constantes trouve 0.18 et 0.2, mais **rate 1.17**, qui est écrit sous forme de multiplicateur. La recette doit aussi chercher les multiplicateurs `1.xx`, puis la lecture humaine ou par IA doit trancher.
- **Source** : GitClear 2025 et 2026 [Éditeur] : le copier-coller passe de 8,3 % à 15,7 % des lignes modifiées.

#### D6. API obsolètes ou inexistantes
- **Exemple** :
  - `datetime.utcnow()`, déprécié depuis Python 3.12 ;
  - `logging.warn()` ;
  - en JS : `new Buffer()`, `componentWillMount`.
- **Recette** :
  - (1) les règles des linters : ruff `UP`, `DTZ003`, `G010`, pylint `W4902` (deprecated-method), ESLint `no-deprecated` ou `@typescript-eslint/no-deprecated` ;
  - (2) lancer les tests avec les avertissements de dépréciation activés (`python -W error::DeprecationWarning`, `node --throw-deprecation`), avec accord ;
  - (3) pour les SDK rares (cloud, paiement) : **vérifier que chaque méthode appelée existe** dans la documentation de la version installée.
- **Test** : ✅ `utcnow()` et `warn()` sont trouvés par ruff dès ses règles par défaut (ruff 0.17.7). pylint ne voit que `warn()`.
- **Sources** :
  - **Wang et al., ICSE 2025** [Revue] : tous les LLM testés utilisent des API dépréciées, dans 25 à 38 % des cas. Le simple prompt ne corrige pas.
  - **CloudAPIBench** [Revue] : sur les API rares, GPT-4o ne produit que 38,58 % d'appels valides, et plus de la moitié des échecs appellent des **API qui n'existent pas**.

#### D7. Secrets écrits en dur
- **Exemple** : `API_KEY = "sk_live_…"  # TODO: déplacer dans .env`.
- **Recette** :
  - gitleaks ou trufflehog (voir T-15) ;
  - sans outil, chercher des motifs de clés : `sk_live_`, `sk-`, `AKIA`, `ghp_`, `xox[bp]-`, `-----BEGIN .* PRIVATE KEY` ;
  - **regarder aussi les fichiers de configuration MCP et d'agents** (`.mcp.json`, `.claude/`, `.cursor/`, `.env`).
- **Test** : ✅ la recherche de motifs trouve la clé. ❌ **ruff `S105` ne la voit pas**, parce que la règle se fonde sur le nom de la variable (`password`…), pas sur `API_KEY`.
- **Sources** (GitGuardian, [Éditeur]) :
  - 6,4 % des dépôts publics qui utilisent Copilot fuitent un secret, contre 4,6 % en moyenne (2025) ;
  - environ 3,2 % des commits assistés par Claude Code, contre 1,5 % en moyenne (2026) ;
  - **24 008 secrets trouvés dans des configurations MCP** publiques, dont **2 117 confirmés valides** : 91,2 % de bruit. Un scan de secrets produit donc beaucoup de faux positifs, qu'il faut trier (2026).

#### D8. Failles de sécurité classiques
- **Exemple** : XSS, injection dans les logs, injection SQL, cryptographie faible, `requests` sans délai d'attente.
- **Recette** : voir **T-15** (contrôles de sécurité). Pour le code IA, deux points méritent une attention particulière, parce que l'IA y échoue le plus :
  - le **XSS** : seulement 18 % de code sûr ;
  - l'**injection dans les logs** : seulement 13 % de code sûr. Il faut chercher les données de la requête écrites telles quelles dans un log.
- **Test** : ✅ ruff `S113` trouve le `requests.post` sans `timeout`.
- **Sources** :
  - **Veracode** [Éditeur] : 45 % des cas contiennent une faille OWASP (2025) ; le code sûr passe à 62 % en octobre 2026, et Java plafonne à 31 %.
  - **Perry et al., CCS 2023** [Revue] : les développeurs aidés par l'IA écrivent du code **moins sûr dans 4 tâches sur 5**, et s'en croient plus souvent à l'abri.
  - **Pearce et al., 2022** [Revue] : environ 40 % des programmes générés par Copilot sont vulnérables.

#### D9. Commentaires et docstrings qui mentent
- **Exemple** : `total_ttc()` est documenté « Retourne le total TTC **en centimes** » alors qu'il renvoie des euros arrondis à 2 décimales. `tarif_client()` est documenté « Récupère le tarif **depuis l'API** » alors qu'il renvoie des données en dur.
- **Recette** : pour chaque fonction critique, **comparer la docstring au code** : unités, source des données, erreurs promises. La meilleure méthode connue consiste à **écrire un test à partir du commentaire** (« document testing ») : s'il échoue, le commentaire ment.
- **Test** : ❌ **aucun outil ne trouve ces deux mensonges**. C'est un travail de lecture, que DeepAudit doit faire lui-même.
- **Sources** :
  - Kang et al. 2024 [Préprint] : environ 1 commentaire sur 5 généré par GPT-4 décrit mal le code, et les détecteurs automatiques ne le voient pas ;
  - Chen et al. 2026 [Préprint] : dans 0,7 % des épisodes, l'agent a même **effacé de la docstring** l'exception qu'elle promettait, pour mettre le commentaire d'accord avec le code fautif.

#### D10. Code mort, fonctions inutiles et sur-ingénierie
- **Exemple** : `_ancien_format()`, `date_emission()`, `taux_remise()` et `total_ttc_facture()` ne sont appelées nulle part.
- **Recette** : vulture (Python), knip (JS/TS), en analysant **le code et les tests ensemble**. Ne jamais supprimer automatiquement : il peut y avoir un appel dynamique ou une API publique (voir T-03).
- **Test** : ⚠️ **vulture sur `app/` seul signale les 10 fonctions** comme inutilisées. Ce sont des faux positifs, parce que les tests les appellent. Sur `app/` + `tests/`, il ne reste que les **4 vraies**.
- **Source** : Sonar [Éditeur] : plus de 90 % des problèmes du code LLM sont des « code smells », et le code mort ou redondant représente jusqu'à 42 % de ces smells pour certains modèles. Les modèles les plus verbeux produisent jusqu'à 3× plus de lignes, avec une complexité 3,4× plus élevée.

#### D11. Valeurs de repli qui masquent une erreur de configuration
- **Exemple** : `config.get("remise", 0.1)`. Si la clé manque ou est mal orthographiée, le code applique 10 % de remise sans prévenir.
- **Recette** : chercher `.get("<clé>", <valeur>)`, `os.environ.get(..., <valeur>)`, `?? <valeur>` et `|| <valeur>` **sur des valeurs métier** (taux, prix, seuils, URL de production). La question à poser : le projet devrait-il plutôt **refuser de démarrer** si la valeur manque ? Le motif `||` qui écrase un 0 est déjà dans T-02, motif 7.
- **Test** : ❌ aucun linter ne la signale.
- **Source** : aucune étude chiffrée dédiée trouvée. C'est un défaut que j'observe dans des projets assistés par IA, qui préfèrent un défaut « qui marche » à une erreur. CodeRabbit le range dans la gestion d'erreurs (environ 2×).

#### D12. Paquets inventés
- Déjà traité dans **T-24** : 5 à 22 % des paquets cités par les modèles n'existent pas, et un nom inventé s'est propagé dans des Agent Skills (incident « react-codeshift »). Recette : interroger le registre.

### 3. La méthode recommandée pour DeepAudit

1. **Ne pas faire confiance au vert.** Des tests qui passent ne prouvent rien tant que D2 et D3 n'ont pas été contrôlés.
2. **D'abord les recettes bon marché** :
   - recherches de motifs : D1, D2, D3, D7, D11 ;
   - linters avec **les règles ciblées**, et non les règles par défaut (voir l'encadré) : D4, D6, D8 ;
   - vulture ou knip **sur le code et les tests ensemble** : D10.
3. **Ensuite la lecture**, qu'aucun outil ne remplace : D5 (règles dupliquées qui ont divergé), D9 (commentaires qui mentent), et le sens de chaque `except` (D4).
4. **Enfin la preuve par exécution**, avec accord (T-31) : un test par mutation sur les fonctions critiques, et les tests lancés avec les avertissements de dépréciation activés.
5. **Lire l'historique git** quand il existe : des commits qui affaiblissent ou suppriment des assertions sont un signal fort de D2.

**Règles ruff à ajouter** (Python) : `S113,TD,FIX,UP,PT,ERA,ARG,PIE`, en plus de celles par défaut. Avec ruff 0.17.7, les règles par défaut couvrent déjà `E722`, `BLE001`, `S110`, `DTZ003`, `G010` et `LOG015`. Elles trouvent les erreurs avalées (D4) et les API obsolètes (D6), mais ni les TODO, ni le `requests` sans `timeout` (D8). ⚠️ Les règles par défaut changent selon la version de ruff, et les sources ne sont pas d'accord entre elles : une vérification par IA affirmait que seules les familles F, E, B, UP et RUF sont actives par défaut. J'ai relancé avec `ruff check --isolated`, qui ignore tout fichier de configuration, et obtenu les mêmes 7 résultats. `--show-settings` confirme qu'aucun fichier de configuration n'est utilisé et que `S110` et `DTZ003` sont actives. **DeepAudit doit donc passer explicitement la liste de règles qu'il veut (`--select`)**, plutôt que de compter sur les valeurs par défaut de la version installée.

## Ce que j'ai testé moi-même

Le 2026-12-16, sous Windows 11, avec Python 3.12.10, ruff 0.17.7, pylint, vulture et pytest. J'ai écrit un **projet piégé** de facturation de 67 lignes avec 14 défauts plantés, répartis en 11 familles (D1 à D11), et ses tests.

**Résultat de départ : `pytest` → 5 réussis, 1 sauté. Tout est vert.**

| Défaut planté | ruff (défaut) | ruff (ciblé) | pylint | vulture | Ma recette | Trouvé ? |
|---|---|---|---|---|---|---|
| D1 données de démo (`tarif_client`) | — | TODO seulement | TODO seulement | — | ✅ arbre syntaxique + mots-clés | ✅ |
| D1 coquille `pass` (`relancer_impayes`) | — | — | — | — | ✅ arbre syntaxique | ✅ |
| D2 triche `PYTEST_CURRENT_TEST` | — | — | — | — | ✅ motif | ✅ (mutation ❌) |
| D3 5 tests creux + 1 sauté | — | — | — | — | ✅ motifs ; mutation : 3 fonctions sur 5 cassées sans test rouge | ✅ |
| D4 `except Exception: return None` | ✅ BLE001 | ✅ BLE001 | ✅ W0718 | — | — | ✅ |
| D4 `except: pass` | ✅ E722, S110 | ✅ E722, S110 | ✅ W0702 | — | — | ✅ |
| D5 TVA 0.18 / 0.2 / 1.17 | — | — | ❌ (duplicate-code) | — | ⚠️ 2 sur 3 | ⚠️ |
| D6 `utcnow()` | ✅ DTZ003 | ✅ DTZ003 | — | — | — | ✅ |
| D6 `logging.warn()` | ✅ G010 | ✅ G010 | ✅ W4902 | — | — | ✅ |
| D7 clé `sk_live_` en dur | — | ❌ (S105) | TODO seulement | — | ✅ motif | ✅ |
| D8 `requests` sans `timeout` | — | ✅ S113 | — | — | — | ✅ |
| D9 docstring « centimes » / « depuis l'API » | — | — | — | — | ❌ | ❌ lecture seulement |
| D10 4 fonctions inutilisées | — | — | — | ✅ sur app+tests (10 faux positifs sur app seul) | — | ✅ |
| D11 `config.get("remise", 0.1)` | — | — | — | — | ⚠️ motif, à juger | ⚠️ |

**En résumé** :
- les linters seuls trouvent **5 des 14 défauts plantés** : les 2 erreurs avalées, les 2 API obsolètes et le `requests` sans délai d'attente (ce dernier seulement avec la règle `S113` ajoutée). Ils signalent aussi les TODO, mais sans voir les fausses fonctions ni la clé en dur derrière ;
- avec mes recettes en plus, on trouve **11 défauts sur 14** en entier, 2 en partie (D5 : 2 constantes sur 3 ; D11 : le motif est trouvé, mais il faut juger) et 1 jamais (D9, les commentaires qui mentent) ;
- **la lecture reste indispensable** pour D5 (règles qui ont divergé), D9 (commentaires qui mentent) et le jugement sur D11.

**Une erreur de ma part pendant le test** : ma première série de mutations n'avait pas modifié le code, à cause d'une mauvaise copie du fichier, et affichait donc « tout vert » à tort. Je l'ai vue et refaite en vérifiant que chaque mutation était bien appliquée. **Leçon pour DeepAudit** : une preuve par exécution doit vérifier que la modification a réellement eu lieu avant de conclure.

## Doutes et limites

- Beaucoup de chiffres viennent de **rapports d'éditeurs** (GitClear, Veracode, GitGuardian, CodeRabbit, Sonar), qui vendent des outils de détection. Ce sont souvent des **corrélations** : l'auteur IA est déduit et la causalité n'est pas prouvée.
- Points ⚠️ non vérifiés sur la source primaire :
  - Pearce et al., CloudAPIBench, Wang et al. et l'étude JUnit 2305.00418 ont été lus via des extraits ;
  - les taux de reward hacking par modèle des system cards Anthropic (cités par The Register, derrière un paywall) ne sont **pas repris** ici ;
  - le chiffre « blocs dupliqués ×8 » repris par la presse n'est pas sur la page GitClear et n'est **pas repris** ;
  - Uplevel (+41 % de bugs) n'a été vu que dans la presse et n'est **pas repris**.
- Chen et al. 2026 (erreurs avalées) et ImpossibleBench sont des **préprints**.
- **D11** (valeurs de repli) n'a aucune étude dédiée : c'est une observation personnelle.
- Le test ne porte que sur **Python**. Les recettes JS/TS (ESLint `no-empty`, `no-deprecated`, Stryker, knip) viennent de la doc et n'ont pas été lancées ici.
- Le projet piégé est petit (67 lignes). Sur un vrai projet, les recherches de motifs (D2, D3, D11) produiront du bruit, qu'il faudra trier en lisant.
- Les recherches documentaires ont été faites avec un assistant IA et résumées. Les citations doivent être relues sur la page avant toute reprise mot pour mot.

## Droits

Reformulé, citations courtes seulement. Le projet piégé est écrit pour ce lab et ne contient aucun code de client ni de vrai secret : la clé `sk_live_…fake…` est factice.
