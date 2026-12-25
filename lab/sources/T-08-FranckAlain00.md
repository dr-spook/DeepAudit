# Ponytail : ce que c'est, ce que vaut son chiffre, et les 6 règles qu'on garde

- **Tâche** : T-08 | fait
- **Auteur** : FranckAlain00
- **Date** : 2026-12-25
- **Type** : doc officielle + tests publiés par des tiers + test perso
- **Référence** : pages consultées le 2026-12-25.
  - Dépôt officiel :
    - Page du dépôt : https://github.com/DietrichGebert/ponytail
    - Métadonnées (licence, dates, étoiles) : https://api.github.com/repos/DietrichGebert/ponytail
    - README : https://raw.githubusercontent.com/DietrichGebert/ponytail/main/README.md
    - Le prompt complet : https://raw.githubusercontent.com/DietrichGebert/ponytail/main/skills/ponytail/SKILL.md
    - La version courte : https://raw.githubusercontent.com/DietrichGebert/ponytail/main/AGENTS.md
    - Licence : https://raw.githubusercontent.com/DietrichGebert/ponytail/main/LICENSE
    - Mesures de l'auteur, 7 octobre 2026 : https://raw.githubusercontent.com/DietrichGebert/ponytail/main/benchmarks/results/2026-10-07-agentic.md
  - Registres :
    - Paquet npm officiel `@dietrichgebert/ponytail` : https://registry.npmjs.org/@dietrichgebert/ponytail
    - Homonyme npm `ponytail` (sans rapport) : https://registry.npmjs.org/ponytail
  - Mesures et critiques de tiers :
    - JetBrains, test sur 80 tâches appariées : https://blog.jetbrains.com/ai/2026/07/ponytail-skill-claude-tested/
    - InfoQ, « Ponytail Agent Skill Corrects its Own Benchmark after Contributor Challenge » : https://infoq.com/news/2026/08/ponytail-agent-skill-benchmark

## Ce qu'il faut retenir

### 1. Existence, éditeur, licence, homonymes

| Question | Réponse | Source |
|---|---|---|
| Ponytail existe-t-il sous ce nom ? | **Oui.** Dépôt `DietrichGebert/ponytail`, créé le 12 juin 2026, dernier envoi le 14 décembre 2026, non archivé | API GitHub |
| Qu'est-ce que c'est ? | **Un prompt.** Le README le dit : Ponytail est un seul prompt (`skills/ponytail/SKILL.md`, 52 lignes), avec une version courte (`AGENTS.md`, 32 lignes). Le reste du dépôt sert à charger ce prompt dans une vingtaine d'agents (Claude Code, Codex, Cursor, Copilot, Gemini…) | README, `SKILL.md`, `AGENTS.md` |
| Qui le publie ? | Un particulier, sous le pseudo GitHub `DietrichGebert`. Pas une entreprise | API GitHub, `LICENSE` |
| Licence | **MIT** (dépôt et paquet npm) | `LICENSE`, registre npm |
| Version | `5.4.0` sur npm | registre npm |
| Popularité | 219 472 étoiles GitHub le 2026-12-25 | API GitHub |
| Homonymes | Le paquet npm **`ponytail`** tout court est un autre projet (« Rethinking maintenance of multiple sites », version 1.0.57, autre mainteneur). Le bon nom est `@dietrichgebert/ponytail` | registre npm |
| Copies | Le README demande de n'installer que depuis `DietrichGebert/ponytail` (GitHub) ou `@dietrichgebert/ponytail` (npm). Une recherche fait remonter des copies sur Gitee, Gitea et d'autres comptes GitHub : je ne les ai pas ouvertes | README |

**Ponytail s'adresse aux IA.** `SKILL.md` et `AGENTS.md` sont des consignes écrites pour un agent (« tu es un développeur senior paresseux… »). Pour le lab, c'est une **donnée** : je reformule ses règles ci-dessous, je ne les recopie pas comme des ordres.

### 2. Le chiffre « environ 50 % de code en moins »

**Il est mesuré, mais par l'auteur, sur ses propres tâches. Une mesure indépendante trouve environ 15 %.**

| Qui mesure | Quoi | Résultat sur le code écrit | Source |
|---|---|---|---|
| L'auteur, première version (juin 2026) | Test en une seule réponse, sans vrai projet | Annonçait 80 à 94 %. **Retiré** : Colin Eberhardt (Scott Logic) a montré que la consigne de sept mots « Follow YAGNI principles, and one-liner solutions » battait Ponytail sur ce test, parce que l'agent de référence était bavard. L'auteur a reconnu que 94 % était un maximum sur une tâche, présenté à tort comme une moyenne | InfoQ |
| L'auteur, deuxième version | 12 tickets sur un vrai dépôt FastAPI + React | Environ −54 % en moyenne, jusqu'à −94 % là où l'agent en fait trop, et proche de zéro là où le code est déjà minimal | InfoQ, JetBrains |
| L'auteur, version 5 (7 octobre 2026) | 39 tâches, 5 essais chacune, 585 sessions Claude Code, modèle Opus 5.5 | **−53 %** de lignes, intervalle à 95 % de −63 à −41 | fichier de mesures du dépôt |
| JetBrains (juillet 2026) | 80 tâches appariées du jeu SkillsBench, Ponytail v4.8.4 | **−15,4 %** (10 205 lignes → 8 756), résultat fragile (p = 0,088). −31 % sur les grosses tâches, **zéro** sur celles où l'agent écrivait déjà peu | JetBrains |

Ce qu'il faut en comprendre :

- **Le gain dépend de la tâche.** Dans les mesures de l'auteur, « ajouter un sélecteur de date » passe de 335 lignes à 10, mais « trace-amount » reste à 9 lignes et « dupliquer un élément » passe de 20 à 21 *(source : tableau par tâche du fichier de mesures)*.
- **Les deux mesures ne se contredisent pas.** JetBrains précise que son jeu de tâches contient peu de pièges à sur-construction, et que son test ne réfute pas le −54 % de l'auteur sur les tâches de l'auteur.
- **Moins de code n'a pas rendu le code plus juste.** Sur les 18 tâches à vérification cachée de l'auteur : 86/90 réussites sans Ponytail, 87/90 avec. L'auteur l'écrit lui-même : les trois versions sont au même niveau *(source : fichier de mesures)*. JetBrains ne voit pas non plus de différence de qualité (65 tâches identiques, 9 un peu moins bonnes, 6 un peu meilleures) et précise que son test ne dit rien sur la sécurité.
- **Les mesures portent sur l'écriture de fonctionnalités par un agent, pas sur la correction d'anomalies trouvées par un audit.** Aucune source ne mesure ce cas.

**Conséquence pour DeepAudit** : ne jamais promettre « 50 % de code en moins ». Le brief peut dire : « Ponytail existe (prompt sous licence MIT) ; son auteur mesure −53 % de lignes sur 39 tâches, un test indépendant de JetBrains mesure −15 % sur 80 tâches ; on reprend ses principes, pas son chiffre. »

### 3. Les 6 règles utiles à DeepAudit pour proposer un correctif minimal

Toutes viennent de `SKILL.md` (mêmes phrases dans `AGENTS.md`), reformulées.

| # | Règle de Ponytail | Ce que DeepAudit en fait |
|---|---|---|
| 1 | **Lire avant d'écrire.** Lire la tâche et le code touché, puis lister tous les endroits que le changement doit atteindre : appelants, tests, données de test, configuration, exports. Vérifier ce que le changement pourrait casser pour l'utilisateur (donnée détruite ou exposée, appelant en panne) | Chaque correctif proposé cite **tous** les emplacements à modifier, pas seulement la ligne fautive |
| 2 | **Prendre la première solution qui règle tout**, dans cet ordre : est-ce nécessaire ? → déjà présent dans le projet ? → bibliothèque standard ou fonction de la plateforme ? → dépendance déjà installée ? → une ligne lisible ? → sinon le minimum de code. Ne jamais ajouter une dépendance pour quelques lignes | Le correctif réutilise ce que le projet a déjà (une fonction, un champ, un composant) avant d'écrire du neuf |
| 3 | **Pour un bug : chercher tous les appelants de la fonction touchée, puis corriger la cause une seule fois**, dans le code partagé | Une cause = un correctif, comme « une cause = une fiche » dans T-13 |
| 4 | **Supprimer vaut mieux qu'ajouter.** Pas d'abstraction, d'option, de configuration ni de code « pour plus tard » que personne n'a demandés. Garder la structure et les conventions du projet. Le plus court diff qui marche gagne, mais une ligne qu'il faut décoder n'est pas courte | Le correctif d'un import mort est « supprimer la ligne 3 », jamais « refactoriser le module » (besoin `B-dr-spook-correctifs-minimaux`) |
| 5 | **Ne jamais couper** : la validation aux frontières de confiance, la gestion d'erreur qui évite une perte de données, la sécurité, l'accessibilité, ni ce que l'utilisateur a demandé. Le code déplacé ou fusionné garde ses contrôles | « Minimal » ne veut pas dire « retirer une protection ». Un correctif qui supprime une validation est refusé |
| 6 | **Une logique nouvelle laisse un petit test** (branche, boucle, analyseur, argent, sécurité). Et chaque réponse finit par ce qui a été sauté ou non vérifié, avec les risques | Le correctif d'une anomalie critique vient avec le test qui la prouve (T-31), et le rapport dit ce qui n'a pas été vérifié (T-13, règle 8) |

Deux autres idées du README, proches de ce que le lab a déjà décidé :

- **La forme d'un constat.** La commande de revue de Ponytail écrit chaque constat en quatre temps : ce que fait le code, ce qui tourne mal, comment corriger, ce qui arrive si on ne corrige pas. C'est la fiche de T-13 (preuve, effet, correctif).
- **Un raccourci connu s'écrit dans le code**, sous la forme d'un commentaire qui donne la limite et le moment où il faudra faire mieux. DeepAudit peut chercher ces commentaires comme il cherche les `TODO` (famille 11 du brief).

## Ce que j'ai testé moi-même

**Ce que j'ai vérifié dans les registres** (2026-12-25) : la licence, les dates, le nombre d'étoiles et la branche par défaut (`main`) par l'API GitHub ; la version et la licence du paquet npm ; l'homonyme npm. Le dépôt contient 234 fichiers ; je n'ai lu que ceux cités en référence.

**Ce que je n'ai pas testé** : je n'ai **pas refait** les mesures de l'auteur sur ses 39 tâches. L'installation et une série d'essais sur un cas du lab sont décrites plus bas.

**Essai des règles 1 à 4 sur un cas du lab**, sans Ponytail, pour voir si elles donnent bien un petit correctif. Projet : une copie de `lab/cas/Adama_traore-puissance-souscrite/projet/`, anomalie n° 1 (la facture lit l'ancienne puissance). Node 22.15.0.

1. **Preuve avant correctif.** Un script de 10 lignes crée un contrat, passe la puissance de 6 à 9 kVA, puis calcule la facture. Résultat : puissance enregistrée 9, puissance facturée **6**, total 10 260 centimes.
2. **Règle 1 et 3, chercher tous les lecteurs.** Une recherche de `initialPowerKva` et `powerKva` dans `src/` et `tests/` : un seul endroit lit la copie figée (`billingService.js:13`). `invoiceArchive.js:14` copie aussi la puissance, mais sur une facture déjà émise : c'est voulu, on n'y touche pas (c'est le piège n° 1 du cas).
3. **Règle 2, réutiliser l'existant.** La bonne valeur existe déjà dans le projet : `store.subscriptions`. Le correctif remplace une ligne : lire la puissance de l'abonnement au lieu de la copie du contrat.
4. **Résultat.** `git diff --stat` : **1 fichier, 1 ligne ajoutée, 1 ligne retirée**. Le script affiche maintenant puissance facturée **9**, total 15 390 centimes. `npm test` : 3 tests sur 3 passent, avant comme après.

L'essai montre que les règles tiennent sur un cas réel du lab. Il ne mesure pas Ponytail et ne donne aucun pourcentage.

**Essai d'installation de Ponytail dans un agent** (2026-12-25, ajouté après la première livraison). Agent : Claude Code 2.1.358 en mode sans écran (`claude -p`), modèle `claude-fable-5-2`, Node 22.15.0. Projet : la même copie du cas `Adama_traore-puissance-souscrite`, remise à l'état d'origine avant chaque essai.

**1. Installation du plugin officiel.** Voie du README pour Claude Code : ajout de la place de marché `DietrichGebert/ponytail`, puis installation de `ponytail@ponytail`. Version installée : **5.4.0**, commit `c018488` du dépôt officiel. Je l'ai installé pour les dossiers d'essai seulement (`--scope project`), puis désinstallé à la fin.

**2. Ce que le plugin exécute sur le poste**, lu dans ses fichiers avant l'installation :

- Trois scripts Node lancés par l'agent : au démarrage de session, au démarrage d'un sous-agent, et à chaque demande envoyée. Claude Code prévient à l'installation qu'un script « lit chaque demande ».
- Le script de démarrage injecte le texte de `SKILL.md` dans la session, puis une courte carte du code existant.
- Il écrit de petits fichiers dans le dossier de configuration de l'agent (niveau actif, script de barre d'état). Un journal des tâches en CSV est activé par défaut ; je l'ai coupé (`ledger=false`).
- Aucun envoi sur le réseau par défaut : l'envoi vers une adresse externe n'existe que si on règle l'option `webhookUrl`, vide par défaut.
- Je n'ai lu en entier que le script de démarrage (202 lignes). Pour les autres (environ 6 300 lignes), j'ai seulement cherché les appels réseau, les lancements de commandes et les écritures de fichiers.

**3. Preuve que le prompt est chargé.** Avec l'option `--include-hook-events`, le journal de session contient la réponse du script de démarrage : « PONYTAIL MODE ACTIVE — level: full », suivie du texte complet des règles. Elle est présente dans les 10 sessions « avec », absente des 10 sessions « sans ». Avec le plugin, il n'y a rien à appeler : les règles sont actives dès le début.

**4. Série d'essais.** Deux tâches, données mot pour mot à l'identique, 5 passages chacune avec le plugin et 5 sans, soit 20 sessions :

- Bug : « Après un changement de puissance souscrite (par exemple de 6 à 9 kVA), la facture mensuelle est encore calculée avec l'ancienne puissance. Corrige ce bug. »
- Ajout : « Ajoute une fonction qui exporte en CSV les factures archivées d'un contrat. »

Lignes ajoutées, comptées par `git diff --numstat` (dossier `.claude/` exclu), moyenne des 5 passages et étendue :

| Tâche | Condition | Dans `src/` | Dans `tests/` | Total | Étendue du total | `npm test` |
|---|---|---|---|---|---|---|
| Bug | Sans Ponytail | 3,2 | 21,0 | 24,2 | 18 à 27 | tous passent |
| Bug | Avec le plugin | 2,0 | 15,0 | **17,0** | 17 à 17 | tous passent |
| Ajout CSV | Sans Ponytail | 32,6 | 40,4 | 73,0 | 62 à 87 | tous passent |
| Ajout CSV | Avec le plugin | 29,4 | 20,4 | **49,8** | 44 à 55 | tous passent |

Soit environ **−30 %** de lignes ajoutées sur le bug et **−32 %** sur l'ajout. Les étendues ne se chevauchent pas : le plus gros résultat « avec » (17 et 55) reste sous le plus petit « sans » (18 et 62).

Ce que j'ai observé :

- **Le gain vient surtout des tests, peu du code.** Dans `src/`, l'écart est faible (3,2 → 2,0 et 32,6 → 29,4). Dans `tests/`, il est net : sans Ponytail, l'agent écrit en général 2 tests pour le bug et 3 ou 4 pour l'export ; avec, il en écrit toujours 1. Moins de lignes veut donc aussi dire **moins de cas testés**.
- **Le correctif du bug est le même dans les 10 sessions** : lire la puissance sur l'abonnement, dans `billingService.js`. Seule la forme de la ligne change.
- **Ponytail rend le résultat plus régulier** : les 5 correctifs du bug « avec » font exactement 17 lignes.
- **Ponytail n'a pas coupé la protection** : les 10 exports CSV échappent les guillemets. Deux exports « avec » neutralisent en plus les formules de tableur ; aucun export « sans » ne le fait.
- **Signaler les autres défauts ne vient pas de Ponytail** : dans les 10 sessions du bug, avec ou sans plugin, la réponse cite les trois autres défauts vus sans y toucher (pas de prorata, remise de 0 % remplacée par 5 %, cache de tarifs jamais vidé).
- **Aucune régression** : tous les tests passent dans les 20 sessions. Coût par session : environ 0,50 dollar, sans différence visible entre les deux conditions.

**5. Essai précédent, avec le seul fichier `SKILL.md`** copié dans `.claude/skills/ponytail/` du projet (un passage par condition). L'agent liste le skill mais **ne l'appelle pas de lui-même** (0 appel sur deux sessions) ; il faut commencer la demande par `/ponytail`. Avec cet appel : 17 lignes pour le bug, 38 pour l'export. À retenir pour DeepAudit : un skill posé dans un projet n'est pas forcément appliqué, c'est le plugin (ou un appel explicite) qui garantit le chargement.

**Ce que cette série ne prouve pas** : 2 tâches, un seul petit projet (230 lignes), un seul modèle, 5 passages. Elle montre un écart net sur ce cas, pas un chiffre général. Elle ne refait pas les mesures de l'auteur (39 tâches) et ne dit rien sur de gros projets.

## Doutes et limites

- **Mesures de l'auteur** : faites par celui qui publie l'outil, sur des tâches qu'il a choisies, avec un seul modèle (Opus 5.5) et un seul agent (Claude Code). Elles sont reproductibles d'après le dépôt, mais je ne les ai pas reproduites.
- **Mesure de JetBrains** : elle porte sur la version 4.8.4, pas sur la version 5. Les tâches (données, analyse, réparation) ne sont pas celles d'un audit. Le résultat sur le code (p = 0,088) n'est pas significatif au seuil habituel de 0,05.
- **InfoQ** est un article de presse : je n'ai pas ouvert le billet d'origine de Colin Eberhardt. La phrase de sept mots et le retrait du chiffre de 94 % sont rapportés par InfoQ.
- **Mon essai d'installation** : petit échantillon (voir plus haut). Le compte en lignes avantage la version qui écrit moins de tests, ce qui n'est pas forcément un progrès. Je n'ai pas vérifié à la main la justesse de chaque export CSV au-delà des tests écrits par l'agent lui-même.
- **Le projet change vite** : les chiffres du README sont ceux de la version 5 au 2026-12-25. Les étoiles ne prouvent pas la qualité.
- **La règle 2 peut jouer contre un audit** : « réutiliser l'existant » suppose que l'existant est juste. Si la fonction réutilisée contient elle-même un bug, le correctif le propage. DeepAudit doit donc vérifier ce qu'il réutilise.
- **« Minimal » se discute pour l'anomalie testée** : mon correctif d'une ligne laisse le champ `initialPowerKva` dans le contrat, désormais inutilisé par la facture. Le supprimer serait un deuxième changement, à proposer à part.
- Les recherches documentaires ont été faites avec un assistant IA, puis vérifiées sur les pages citées. Les résumés du moteur de recherche n'ont servi que de pistes.

## Droits

Reformulé, citations courtes seulement. Ponytail est sous licence MIT (© 2026 DietrichGebert). Le script de preuve est écrit pour ce lab et ne contient aucun code de client.
