# Taxonomie des anomalies et échelle de gravité déterministe pour DeepAudit

- **Tâche** : T-01 | fait
- **Auteur** : Adama_traore
- **Date** : 2026-12-15
- **Type** : doc officielle | article
- **Référence** :
  - IEEE Std 1044-2009 (*IEEE Standard Classification for Software Anomalies*), consulté le 2026-12-15 : https://www.ctestlabs.org/neoacm/1044_2009.pdf et synthèse d'attributs sur https://www.sympoq.com/blog/post/classification-of-software-failures-and-defects/
  - IBM Research / Chillarege Inc., *Orthogonal Defect Classification (ODC)* — concept et types de défauts, consulté le 2026-12-15 : https://www.chillarege.com/docs/Papers/concept et https://www.chillarege.com/docs/ODC/core-cat
  - SonarSource, *SonarQube Server 2026.6 — Software qualities, Rules & Standard Experience*, consulté le 2026-12-15 : https://docs.sonarsource.com/sonarqube-server/quality-standards-administration/managing-rules/software-qualities.md , https://docs.sonarsource.com/sonarqube-server/quality-standards-administration/managing-rules/rules.md et https://docs.sonarsource.com/sonarqube-server/instance-administration/analysis-functions/instance-mode/standard-experience.md
  - MITRE, *Common Weakness Enumeration (CWE)* — vue développeur CWE-699 et Top 25 (2025), consulté le 2026-12-15 : https://cwe.mitre.org/about/index.html , https://cwe.mitre.org/data/definitions/699.html et https://cwe.mitre.org/top25/

## Ce qu'il faut retenir

### 1. Principes issus des standards (pour la reproductibilité)

- **Orthogonalité (ODC)** : les catégories doivent être mutuellement exclusives et identifiées par la nature technique de l'écart ou du correctif (*Assignment*, *Checking*, *Interface*, *Algorithm*, *Timing/serialization*, *Function*, *Build/package/merge*, *Documentation*), afin que deux auditeurs classent la même anomalie dans la même famille *(source : https://www.chillarege.com/docs/Papers/concept)*.
- **Séparation des axes (IEEE 1044-2009)** : ne pas mélanger la **nature** (`Type` : *Data, Interface, Logic, Description, Syntax, Standard*), le **mode** (`Mode` : *Wrong, Missing, Extra*), l'**impact** (`Effect` : *Functionality, Usability, Security, Performance, Serviceability*) et la **gravité** (`Severity` : *Trivial, Minor, Major, Critical*) *(source : https://www.sympoq.com/blog/post/classification-of-software-failures-and-defects/ et IEEE Std 1044-2009, https://www.ctestlabs.org/neoacm/1044_2009.pdf)*.
- **Séparation qualité / sévérité / certitude (SonarQube & CWE)** : SonarQube distingue les qualités impactées (*Security, Reliability, Maintainability*), les types (*Bug, Vulnerability, Code smell, Security hotspot*), la sévérité fondée sur la probabilité de conséquence grave en production, et les faux positifs / points à confirmer (*Hotspot*) *(source : https://docs.sonarsource.com/sonarqube-server/quality-standards-administration/managing-rules/software-qualities.md et https://docs.sonarsource.com/sonarqube-server/quality-standards-administration/managing-rules/rules.md)*. Pour la sécurité, CWE fournit un vocabulaire standardisé de faiblesses (CWE-699 pour la vue développement et CWE Top 25 pour les plus dangereuses) *(source : https://cwe.mitre.org/data/definitions/699.html et https://cwe.mitre.org/top25/)*.

---

### 2. Les 14 familles d'anomalies de DeepAudit

Les 14 familles du `BRIEF.md` sont confirmées et délimitées de façon orthogonale (règle de frontière : classer selon la **cause racine dans le code**, pas seulement le symptôme) :

1. **Logique métier et justesse des calculs** : Écart entre la règle métier attendue et le calcul ou l'état produit par le code.
   - *Exemples* : facture calculée sur une ancienne puissance copiée à la création du contrat ; montants monétaires calculés en flottants (`0.1 + 0.2`) ou fuseau horaire ignoré.
2. **Concurrence et intégrité des opérations** : Défaut de synchronisation, d'atomicité ou d'idempotence lorsque plusieurs actions s'exécutent simultanément.
   - *Exemples* : double clic créant deux paiements faute de clé d'idempotence ; mise à jour d'un solde sans transaction ni verrou provoquant une perte de mise à jour (*lost update*).
3. **Cohérence des données et des schémas** : Divergence entre modèles applicatifs, migrations de base, contraintes d'intégrité et valeurs manipulées.
   - *Exemples* : contrainte `UNIQUE` présente dans le modèle ORM mais absente de la migration SQL ; liste d'états différente entre le front (`annulée`) et l'énumération du back.
4. **Contrats front / back / API** : Désaccord de signature, de route, de format ou de protocole entre deux composants qui communiquent.
   - *Exemples* : appel front vers `/api/users/profile` alors que le back expose `/api/me` ; champ renommé côté API sans mise à jour du client ou réponse HTTP d'erreur ignorée.
5. **Sécurité** : Faiblesse exposant l'application ou ses données à un accès non autorisé, une injection ou une fuite (référentiel CWE / CWE Top 25).
   - *Exemples* : secret ou clé API commité dans le dépôt ; route `/factures/<id>` sans vérification que la ressource appartient à l'utilisateur connecté (IDOR).
6. **Gestion d'erreurs et résilience** : Capture silencieuse des pannes, absence de garde-fou sur les appels externes ou diagnostic impossible en production.
   - *Exemples* : bloc `try/except: pass` avalant l'échec d'envoi de facture ; requête HTTP externe sans délai maximal (`timeout`) risquant de bloquer les workers.
7. **Performance et passage à l'échelle** : Conception correcte sur jeu d'essai mais qui s'effondre sous un volume ou un trafic réel.
   - *Exemples* : requête SQL en boucle (problème N+1) sur une liste de clients ; endpoint renvoyant toute une table sans pagination ni index sur la clé de filtre.
8. **Dépendances** : Paquets tiers ou internes vulnérables, obsolètes, absents, incompatibles en licence ou inexistants.
   - *Exemples* : paquet inexistant sur PyPI/npm (hallucination d'IA exposant au *slopsquatting*) ; dépendance critique présentant une CVE connue ou une licence incompatible.
9. **Tests** : Absence ou illusion de couverture empêchant de détecter les régressions sur les chemins critiques.
   - *Exemples* : test qui appelle une fonction de facturation sans vérifier le montant retourné ; suite de tests critiques désactivée (`skip`) ou mockant la logique même qu'elle prétend tester.
10. **Structure, syntaxe et configuration** : Anomalies de forme, de liaison de fichiers ou de paramétrage empêchant une exécution ou un comportement conforme.
    - *Exemples* : variable `STRIPE_KEY` lue dans le code mais absente de `.env.example` et de la doc ; balise non fermée, import cassé ou écart bloquant entre config dev et prod.
11. **Code mort et dette technique** : Code superflu, inaccessible ou dupliqué qui nuit à la compréhension et fausse l'analyse (mode *Extra* d'IEEE 1044).
    - *Exemples* : route ou fonction déclarée jamais référencée ni appelée dynamiquement ; blocs de logique métier dupliqués ou code commenté laissé en place.
12. **Front et accessibilité** : Défauts d'interface rendant l'application inutilisable, trompeuse ou inaccessible à l'utilisateur final.
    - *Exemples* : formulaire sans message d'erreur ni état de chargement lors d'une erreur serveur 500 ; bouton ou champ sans libellé accessible (`aria-label` / `label`) ni navigation clavier.
13. **Prêt à livrer et exploitabilité** : Manquements empêchant d'installer, construire, migrer, sauvegarder ou exploiter le projet hors du poste d'origine.
    - *Exemples* : procédure d'installation du `README` incomplète face aux services requis (PostgreSQL, variables non documentées) ; migrations non appliquées ou build cassé depuis zéro.
14. **Spécifique au code généré par IA** : Artefacts trompeurs propres aux assistants IA (code plausible en surface mais factice ou incomplet).
    - *Exemples* : fonction métier retournant des données factices codées en dur (`stub` oublié) ; appel à une méthode ou option d'API inventée qui n'existe pas dans la version du framework utilisée.

*Règle de départage inter-familles* :
- Une fausse implémentation laissée par une IA va en **F14** ; une erreur de calcul réelle dans un code généré par IA va en **F1** (cause racine).
- Un secret commité va en **F5** (Sécurité), pas en F10 ; une variable de config non secrète oubliée dans `.env.example` va en **F10** (ou **F13** si elle bloque tout démarrage sur machine neuve).

---

### 3. Couverture complète des besoins du lab (`lab/besoins/`)

Chaque besoin du lab (`B-dr-spook-*.md`) entre soit directement dans une des 14 familles ci-dessus, soit dans le socle transversal qui encadre toutes les familles :

| Besoin (`lab/besoins/`) | Famille / Rattachement | Justification |
|---|---|---|
| `B-dr-spook-logique-metier` | **F1** Logique métier | Données mises à jour mais ignorées par les calculs |
| `B-dr-spook-calculs-fiables` | **F1** Logique métier | Précision monétaire, arrondis, dates, cas limites |
| `B-dr-spook-concurrence` | **F2** Concurrence et intégrité | Double soumission, transactions, verrous |
| `B-dr-spook-coherence-donnees` | **F3** Cohérence des données | Modèles, migrations, contraintes, énumérations |
| `B-dr-spook-contrats-api` | **F4** Contrats front/back/API | Routes, schémas, champs renommés |
| `B-dr-spook-securite` | **F5** Sécurité | Secrets, contrôles d'accès, injections |
| `B-dr-spook-gestion-erreurs` | **F6** Gestion d'erreurs | Exceptions avalées, timeouts, logs |
| `B-dr-spook-performance` | **F7** Performance | N+1, pagination, index |
| `B-dr-spook-dependances` | **F8** Dépendances | CVE, paquets inexistants, licences |
| `B-dr-spook-tests` | **F9** Tests | Couverture utile, assertions vides |
| `B-dr-spook-structure-syntaxe` | **F10** Structure, syntaxe, config | Config oubliée, syntaxe, écarts dev/prod |
| `B-dr-spook-code-mort` | **F11** Code mort et dette | Routes/fonctions/imports inutilisés |
| `B-dr-spook-front-accessibilite` | **F12** Front et accessibilité | États erreur/chargement, accessibilité |
| `B-dr-spook-pret-a-livrer` | **F13** Prêt à livrer | Installation depuis zéro, build, migrations |
| *(BRIEF.md §14 + T-11)* | **F14** Code généré par IA | Stubs, données de test, API inventées |
| `B-dr-spook-universel` | **Transversal (F1–F14)** | Détection de stack et adaptation des vérifications |
| `B-dr-spook-deux-moments` | **Transversal (F1–F14)** | Usages avant livraison et en reprise de code |
| `B-dr-spook-mode-reprise` | **Transversal (F1–F14)** | Cartographie des modules et zones critiques |
| `B-dr-spook-outils-optionnels` | **Transversal (F1–F14)** | Graphify / Context7 en accélérateur optionnel |
| `B-dr-spook-preuves-confiance` | **Transversal (F1–F14)** | Preuve exacte + niveau de confiance par anomalie |
| `B-dr-spook-couverture` | **Transversal (F1–F14)** | Périmètre réellement lu vs non vérifié |
| `B-dr-spook-rapport` | **Transversal (F1–F14)** | Restitution triée par gravité avec preuve |
| `B-dr-spook-verdict` | **Transversal (F1–F14)** | Décision de livraison et 3 priorités |
| `B-dr-spook-correctifs-minimaux` | **Transversal (F1–F14)** | Correctif minimal soumis à accord utilisateur |
| `B-dr-spook-audit-suivi` | **Transversal (F1–F14)** | Diff d'anomalies entre deux passages |
| `B-dr-spook-export-obsidian` | **Transversal (F1–F14)** | Format d'export Markdown du rapport |

---

### 4. Échelle de gravité déterministe (5 lignes)

1. **Critique** : Perte/corruption de données, faille de sécurité exploitable, erreur financière ou blocage total empêchant le démarrage, l'installation ou un parcours vital sans contournement.
2. **Majeure** : Fonctionnalité importante cassée avec contournement difficile, défaillance à la charge (N+1, absence de timeout), contrat API rompu ou défaut d'intégrité affectant l'usage normal.
3. **Mineure** : Anomalie localisée avec contournement simple, défaut d'ergonomie ou d'accessibilité sans perte de données, ou insuffisance de tests sur un chemin secondaire.
4. **Nettoyage** : Aucun impact sur le comportement en production : code mort avéré, duplication mineure, TODO oublié, commentaire obsolète ou détail cosmétique.
5. **Règle d'arbitrage** : Classer uniquement selon le pire impact avéré en production (indépendamment du niveau de certitude) et mentionner séparément la confiance (*prouvé* / *probable* / *à vérifier*).

*(Critères adaptés de la gravité SonarQube Server et d'IEEE 1044-2009 : https://docs.sonarsource.com/sonarqube-server/quality-standards-administration/managing-rules/software-qualities.md et https://www.sympoq.com/blog/post/classification-of-software-failures-and-defects/)*.

## Ce que j'ai testé moi-même

- Vérification systématique des 25 fichiers présents dans `lab/besoins/B-*.md` au 2026-12-15 pour contrôler que chacun dispose d'un rattachement explicite dans la taxonomie sans chevauchement.
- Mise à l'épreuve de la taxonomie et de l'échelle de gravité sur le cas de test `lab/cas/Adama_traore-securite/` (`T-32`, 7 anomalies réelles + 3 pièges à faux positif) :
  - Chaque anomalie se classe sans ambiguïté dans une seule famille (`F5 Sécurité` pour les 2 IDOR, les secrets en dur, la SQLi et le `DEBUG_TRACEBACK` exposé ; `F2 Concurrence et intégrité` pour la race condition de double paiement ; `F11 Code mort` pour `legacy_export_csv`).
  - L'échelle à 4 niveaux sépare nettement `Critique` (IDOR, secrets HMAC, SQLi, double paiement), `Majeure` (`DEBUG_TRACEBACK` exposant les stack traces sans perte directe de données) et `Nettoyage` (fonction morte).
  - La séparation *gravité / confiance* évite de rétrograder `DEBUG_TRACEBACK` ou de surclasser les pièges sains (`/summary` filtré via helper `db.get_invoice_for_owner`, `/cancel` atomique via `rowcount`).

## Doutes et limites

- **Frontière F14 (Code IA) vs F1/F5/F8** : une donnée factice ou une API inventée relève clairement de F14, mais une faille SQL ou un paquet halluciné générés par IA relèvent aussi respectivement de F5 (Sécurité) et F8 (Dépendances). La règle retenue (classer par cause racine technique F1–F13 dès qu'une famille dédiée existe, et réserver F14 aux stubs, simulations et API fictives) devra être validée sur les cas de test `T-18`.
- **Accès IEEE 1044-2009** : le site officiel IEEE Xplore bloque l'accès automatisé par vérification anti-bot ; les éléments exacts ont été vérifiés via le PDF académique public (`ctestlabs.org`) et la synthèse de `sympoq.com`.

## Droits

Reformulé intégralement, citations courtes uniquement.
- Documentation SonarQube Server : propriété de SonarSource SA (consultable librement en ligne).
- CWE : MITRE Corporation, libre d'utilisation sous licence CWE Terms of Use (https://cwe.mitre.org/about/termsofuse.html).
- ODC : articles publiés par Ram Chillarege / IBM Research, résumés sans reproduction de texte complet.
- IEEE Std 1044-2009 : norme IEEE (aucun extrait long copié).
