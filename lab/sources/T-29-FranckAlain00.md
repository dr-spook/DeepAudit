# Verdict de livraison et audit de suivi

- **Tâche** : T-29 | fait
- **Auteur** : FranckAlain00
- **Date** : 2026-12-17
- **Type** : doc officielle + norme + étude + test perso
- **Référence** : pages consultées le 2026-12-17.
  - Étude :
    - [Préprint] Li et Yang, « Tracking the Evolution of Static Code Warnings », 2022 : https://arxiv.org/abs/2210.02651
  - Verdict et gravité :
    - SonarQube Server 2026.6, *quality gates* : https://docs.sonarsource.com/sonarqube-server/quality-standards-administration/managing-quality-gates/introduction-to-quality-gates
    - FIRST, CVSS 4.0, échelle qualitative : https://www.first.org/cvss/v4.0/specification-document
    - NIST SP 800-218 (SSDF), pratique RV.2 (PDF) : https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-218.pdf
  - Suivi d'un audit à l'autre :
    - Norme SARIF 2.1.0 (OASIS), § 3.27.24 `baselineState` : https://docs.oasis-open.org/sarif/sarif/v2.1.0/sarif-v2.1.0.html
    - https://docs.github.com/en/code-security/reference/code-scanning/sarif-files/sarif-support
    - https://docs.semgrep.dev/semgrep-code/remove-duplicates
    - https://docs.sonarsource.com/sonarqube-server/user-guide/issues/managing
    - https://git-scm.com/docs/git-diff
    - Trail of Bits, *cURL Security Assessment*, annexe E : https://raw.githubusercontent.com/trailofbits/publications/master/reviews/2022-12-curl-securityreview.pdf

## Ce qu'il faut retenir

### 1. Ce que font les autres

- **SonarQube** pose une question : le projet est-il prêt à sortir ? Une liste de conditions y répond, et **une seule condition non respectée suffit à échouer**. Sa règle par défaut porte sur le **nouveau code**, pour ne pas exiger de réparer tout l'ancien.
- **SARIF** définit quatre états entre deux passages : `new`, `unchanged`, `updated`, `absent`.
- **GitHub** relie les résultats par une empreinte du contenu, et prévient que si le **chemin du fichier change**, l'alerte est fermée et une nouvelle est créée.
- **Semgrep** calcule son empreinte à partir du chemin, de la règle et du motif trouvé, puis ajoute un **index** pour distinguer les répétitions.
- **Trail of Bits** ajoute un état que les outils oublient : non corrigé, **risque accepté**, avec la justification du projet.
- **SonarQube** distingue deux décisions humaines : *accepté* (vrai, mais corrigé plus tard) et *faux positif* (l'analyse se trompe). Les deux sortent des notes.
- **Le NIST** (SSDF, RV.2.2) demande de décider pour chaque vulnérabilité : corriger, ou traiter le risque autrement, par exemple l'accepter.
- **CVSS 4.0** réserve « critique » aux scores de 9,0 à 10,0. DeepAudit ne calcule pas ce score : il couvre la sécurité, pas la logique métier.

**Le suivi est un problème difficile, même pour les outils.** Li et Yang ont étudié plus de 2 000 commits de quatre projets libres : la meilleure méthode existante n'atteignait que **64,4 %** de précision. La leur monte à **90,3 %**, en tenant compte des déplacements et renommages de code. DeepAudit doit donc **relire le code** avant d'écrire « réglé ».

### 2. Les règles de verdict, en 5 lignes

Gravité et confiance viennent de T-01. On applique la première ligne vraie.

1. Au moins une **critique** *prouvée* ou *probable* → **PAS LIVRABLE**.
2. Une **critique** *à vérifier*, ou une zone vitale (argent, accès, données) non auditée → **LIVRABLE AVEC RÉSERVES** au mieux, en nommant la vérification à faire avant de livrer.
3. Au moins une **majeure** *prouvée* ou *probable* → **LIVRABLE AVEC RÉSERVES**, chaque réserve étant listée.
4. Sinon → **LIVRABLE** ; mineures, nettoyages et majeures *à vérifier* sont listés sans bloquer.
5. Un **risque accepté** ou un **faux positif** déclaré par l'utilisateur sort du calcul mais **reste affiché**, avec qui, quand et pourquoi.

**Pas de note sur 100.** Une moyenne peut cacher une faille critique derrière cent fichiers propres.

**Les 3 priorités** : trier par gravité, puis confiance, puis effort (le plus petit correctif d'abord). S'il y a moins de 3 anomalies sérieuses, en donner moins : ne pas remplir.

### 3. Reconnaître la même anomalie d'un audit à l'autre

**Ne jamais se fier au numéro de ligne.** L'empreinte se calcule ainsi :

```
empreinte = hash( famille-règle | fichier | fonction englobante | code fautif sans espaces ) + "-" + index
```

- **Famille et règle** : un mot-clé stable (`repli-ou`), pas une phrase rédigée, que l'IA reformulera à chaque passage.
- **Index** : le rang, quand le même code apparaît plusieurs fois dans la même fonction.

**La comparaison, pas à pas :**
1. Vérifier que les deux audits ont la même **couverture**. Un fichier non relu ne donne pas « réglé » mais **non revérifié**.
2. Même empreinte → **restant**.
3. Pour les autres, chercher un rapprochement : `git diff -M` pour un fichier renommé (Git le reconnaît à partir de 50 % de ressemblance par défaut), ou même règle et même fonction avec un code modifié. → **restant (modifié)**, à relire.
4. Ancienne empreinte sans correspondance → **aller lire le code**. « Réglé » seulement si la cause a disparu. Si une preuve exécutable existe (T-31), la relancer.
5. Nouvelle empreinte → **nouveau**. Si la ligne a changé depuis l'audit précédent, c'est une **régression** ; sinon c'est un **oubli du premier audit**, et il faut le dire.

### 4. Où garder l'audit précédent

Un fichier lisible par une machine, à côté du rapport, par exemple `deepaudit-<date>.json` : commit, fichiers lus, et pour chaque anomalie son empreinte, sa gravité, sa confiance, son état. Aucun secret dedans. Il n'est écrit dans le projet qu'avec l'accord de l'utilisateur.

### 5. Format du rapport de suivi

```markdown
# Suivi DeepAudit : <projet>

**Verdict : <avant> → <maintenant>**
Audit du <date> (`<commit>`) comparé à celui du <date> (`<commit>`)

| Réglé | Restant | Nouveau | Risque accepté | Faux positif | Non revérifié |
|---|---|---|---|---|---|
| 7 | 2 | 1 | 0 | 0 | 0 |

## Nouveau (à lire en premier)
- <ID> · <conséquence> · `fichier:ligne` · régression | oubli du premier audit

## Restant
- <ID> · <conséquence> · `fichier:ligne`

## Réglé
- <ID> · <conséquence> · vérifié par : preuve relancée | lecture
```

## Ce que j'ai testé moi-même

Script Python (3 règles de recherche) sur une copie de `cas/Adama_traore-puissance-souscrite`. Entre les deux passages, j'ai : ajouté des lignes en tête de fichier, **corrigé** une anomalie (puissance figée) et **introduit** une régression (`??` remplacé par `||` sur la TVA).

| Méthode | Réglé | Restant | Nouveau | Juste ? |
|---|---|---|---|---|
| Fichier + numéro de ligne | 3 | 0 | 3 | ❌ tout est faux |
| **Empreinte** | 1 | 2 | 1 | ✅ exactement la réalité |
| Empreinte, après renommage du fichier | 0 | 0 | 3 | ❌ d'où l'étape 3 |

Le troisième essai confirme l'avertissement de GitHub : l'empreinte seule ne survit pas à un renommage.

**L'étape 3 le répare** : sur une copie où j'ai renommé `billingService.js` en `facturation.js` **et** modifié une ligne, `git diff -M --name-status` affiche `R092`. Git relie donc les deux fichiers, avec 92 % de ressemblance.

Règles de verdict appliquées à la main aux deux cas du lab : chacun contient des critiques, donc **PAS LIVRABLE** dans les deux cas. Cela ne teste que la règle 1.

## Doutes et limites

- L'empreinte a été testée avec des règles fixes. Une IA peut nommer la règle ou citer le code différemment d'un audit à l'autre : il faudra une **liste fermée de mots-clés** dans le skill.
- Une anomalie répartie sur plusieurs fichiers doit choisir un emplacement principal : je propose celui où la mauvaise valeur est **lue**.
- `git diff -M` suppose un projet sous Git. Sans Git, comparer le contenu des fichiers disparus et apparus.
- L'étude de Li et Yang porte sur des projets Java et deux outils (PMD, SpotBugs). Ses chiffres ne se transposent pas tels quels à un audit par IA.
- Les règles 2 à 5 du verdict sont une proposition, à éprouver sur un cas sans critique.
- Les recherches documentaires et les essais ont été faits avec un assistant IA et résumés. Les citations doivent être relues sur la page avant toute reprise mot pour mot.

## Droits

Reformulé, citations courtes seulement. SARIF est une norme OASIS publique.
