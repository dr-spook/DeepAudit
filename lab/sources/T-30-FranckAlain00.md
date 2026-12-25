# La carte du projet pour une reprise de code : 9 règles, un modèle d'une page et un exemple rempli

- **Tâche** : T-30 | fait
- **Auteur** : FranckAlain00
- **Date** : 2026-12-25
- **Type** : doc officielle + article + test perso
- **Référence** : pages consultées le 2026-12-25.
  - Documents d'architecture légers :
    - C4 model, page d'accueil : https://c4model.com/
    - C4 model, les quatre niveaux : https://c4model.com/abstractions
    - C4 model, les diagrammes (c'est cette page qui dit que deux niveaux suffisent) : https://c4model.com/diagrams
    - Michael Nygard, « Documenting Architecture Decisions » (15 novembre 2011), l'article qui définit les ADR : https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions
    - arc42, vue d'ensemble du modèle en 12 sections : https://arc42.org/overview
    - Alex Kladov (matklad), « ARCHITECTURE.md » (6 février 2021) : https://matklad.github.io/2021/02/06/ARCHITECTURE.md.html
    - L'exemple que cet article recommande, le fichier d'architecture de rust-analyzer : https://raw.githubusercontent.com/rust-lang/rust-analyzer/master/docs/book/src/contributing/architecture.md
  - Projet open source utilisé pour l'exemple :
    - `miguelgrinberg/microblog`, licence MIT : https://github.com/miguelgrinberg/microblog (commit `a975ef6` du 3 décembre 2023, cloné le 2026-12-25)
    - Métadonnées : https://api.github.com/repos/miguelgrinberg/microblog

## Ce qu'il faut retenir

### 1. Ce que disent les références

| Référence | Ce qu'elle propose | Ce qu'on en garde pour la carte |
|---|---|---|
| **C4 model** | Quatre niveaux de zoom : le système dans son contexte, ses « conteneurs » (applications et bases de données), leurs composants, le code. Il précise que les deux premiers niveaux suffisent à la plupart des équipes | La carte s'arrête à deux niveaux : **ce qui tourne et à quoi c'est branché**, puis les modules. Pas de diagramme de classes |
| **ADR (Nygard)** | Un petit fichier texte par décision importante : titre, contexte, décision, statut, conséquences. Une à deux pages, rangé dans le dépôt, numéroté. Une décision remplacée est marquée « remplacée », jamais effacée | Le repreneur n'a pas ces fichiers. La carte liste donc les **décisions visibles dans le code**, et marque « raison inconnue » quand le code ne dit pas pourquoi |
| **arc42** | Un modèle en 12 sections. L'une d'elles s'appelle « Risques et dette technique ». Une version sur une seule page existe (*canvas*) | La rubrique **dette connue** de la carte, et l'idée qu'une page suffit pour commencer |
| **ARCHITECTURE.md (matklad)** | Un fichier court avec une vue d'ensemble puis une « carte du code » : les gros modules et leurs liens. Elle répond à deux questions : « où est ce qui fait X ? » et « que fait ce que je regarde ? » | Le cœur de la carte. Voir les règles 2 à 5 |

Trois conseils de l'article ARCHITECTURE.md qui changent la façon d'écrire la carte :

- **Rester court, et n'écrire que ce qui change peu.** Un fichier court est lu, et il se périme moins vite.
- **Nommer les fichiers, les modules et les types importants, sans lien cliquable** : un lien casse, un nom se retrouve par recherche.
- **Écrire les règles invisibles.** Les règles importantes d'un projet sont souvent une **absence** (« la couche modèle ne dépend jamais des vues »), impossible à deviner en lisant le code.

L'auteur estime qu'écrire un correctif prend environ deux fois plus de temps quand on ne connaît pas le projet, mais que **trouver où le faire** en prend dix fois plus. C'est son estimation personnelle, pas une mesure.

### 2. Ce qu'un repreneur doit savoir en premier

Dans cet ordre : chaque question prépare la suivante.

| # | Question du repreneur | Rubrique de la carte | Source dans le lab |
|---|---|---|---|
| 1 | À quoi sert ce projet, pour qui ? | En une phrase | — |
| 2 | Qu'est-ce qui tourne, et à quoi est-ce branché ? | Ce qui tourne | C4, niveaux 1 et 2 |
| 3 | Par où entre-t-on dans le code ? | Points d'entrée | T-05 |
| 4 | Où est ce qui fait X ? | Modules et rôle | ARCHITECTURE.md |
| 5 | Où sont les calculs dont dépend l'argent ou un droit ? | Calculs critiques | T-02, T-28 |
| 6 | Quelles données ne doivent pas fuiter ? | Données sensibles | T-15 |
| 7 | Où est-ce que je risque de casser quelque chose ? | Zones à risque | T-01, T-12 |
| 8 | Qu'est-ce qui est déjà cassé ou repoussé ? | Dette connue | arc42 |
| 9 | Qu'est-ce que personne n'a vérifié ? | Non vérifié | T-13, règle 8 |

### 3. Les 9 règles de la carte

1. **Une page.** Environ 60 lignes. Ce qui dépasse va dans le rapport d'audit, pas dans la carte.
2. **Un nom de fichier pour chaque affirmation.** Avec le numéro de ligne quand il s'agit d'un calcul ou d'un risque. Pas de lien cliquable.
3. **Le rôle en une ligne par module**, dit en mots du métier : « calcule la facture », pas « couche service ».
4. **Tous les points d'entrée, pas seulement le serveur web** : tâches de fond, commandes, migrations, scripts de démarrage. Un bug caché dans une tâche de fond ne se voit pas depuis les routes.
5. **Écrire les absences.** « Aucun calcul d'argent », « aucun test sur l'authentification », « pas d'intégration continue » : ce sont des informations.
6. **Figer le commit** en tête de carte (même règle que le rapport, T-13 règle 5).
7. **Séparer ce qui est constaté de ce qui est supposé.** Une zone à risque porte un niveau de confiance (T-12). Ce qui n'a pas été lancé est écrit « non vérifié ».
8. **Ne jamais recopier un secret.** La carte dit où il est, pas ce qu'il vaut (T-13 règle 10).
9. **La carte ne remplace pas le rapport.** Elle dit **où regarder**. Les zones à risque y tiennent en une ligne ; la preuve et le correctif sont dans les fiches d'anomalie.

### 4. Le modèle

```markdown
# Carte du projet : <nom>

Commit <hash court> du <date> · <langage, framework> · <nombre de fichiers et de lignes lus>

## En une phrase
<À quoi sert le projet, pour qui.>

## Ce qui tourne
| Élément | Rôle | Obligatoire ? |
|---|---|---|
| <application, base, file d'attente, service externe> | <rôle> | <oui / non, et ce qui se passe sans> |

## Points d'entrée
| Entrée | Fichier | Ce qu'elle lance |
|---|---|---|
| <serveur web, tâche de fond, commande, migration, démarrage> | <fichier> | <effet> |

## Modules et rôle
| Module | Rôle en une ligne | Taille |
|---|---|---|
| <dossier ou fichier> | <rôle> | <lignes> |

## Calculs critiques
| Calcul | Où | Ce qui casse s'il est faux |
|---|---|---|
| <nom> | <fichier:ligne> | <effet> |
(ou : « Aucun calcul d'argent. La logique sensible est : … »)

## Données sensibles
| Donnée | Où | Protection constatée |
|---|---|---|
| <donnée personnelle, secret, jeton> | <table ou fichier> | <hachage, variable d'environnement, aucune> |

## Zones à risque
| Zone | Pourquoi | Confiance |
|---|---|---|
| <fichier:ligne> | <ce qui peut casser, en une ligne> | <certaine / probable / à vérifier> |

## Dette connue
- <tests absents, dépendances anciennes, TODO, pas d'intégration continue…>

## Règles invisibles
- <ce que le code respecte partout sans l'écrire, ou « aucune repérée »>

## Non vérifié
- <ce qui n'a pas été lu ou lancé, et pourquoi>
```

### 5. L'exemple rempli : `miguelgrinberg/microblog`

Chaque ligne vient de ma lecture du code (voir « Ce que j'ai testé »).

```markdown
# Carte du projet : microblog

Commit a975ef6 du 2023-12-03 · Python, Flask 3.0, SQLAlchemy 2.0 · 2 662 lignes lues (hors fichiers statiques et traductions)

## En une phrase
Un réseau de micro-messages : on s'inscrit, on publie des messages de 140 caractères, on suit d'autres personnes, on s'envoie des messages privés. C'est l'application d'exemple d'un tutoriel Flask.

## Ce qui tourne
| Élément | Rôle | Obligatoire ? |
|---|---|---|
| Application web Flask (gunicorn) | Pages, formulaires et API | oui |
| Base SQL (SQLite par défaut, PostgreSQL ou MySQL par `DATABASE_URL`) | Toutes les données | oui |
| Redis + un processus `rq worker` | Tâches de fond (export des messages) | oui pour l'export ; `config.py` vise un Redis local par défaut |
| Elasticsearch | Recherche plein texte | non : sans lui, la recherche renvoie zéro résultat sans erreur (`app/search.py`) |
| Serveur SMTP | E-mails (mot de passe oublié, export, erreurs) | non au démarrage, oui pour le mot de passe oublié |
| API Microsoft Translator | Traduction d'un message | non : renvoie un texte d'erreur si la clé manque |
| Gravatar | Photos de profil | service tiers appelé par le navigateur |

## Points d'entrée
| Entrée | Fichier | Ce qu'elle lance |
|---|---|---|
| Serveur web | `microblog.py` → `create_app()` dans `app/__init__.py` | 26 routes : 13 pages (`app/main/routes.py`), 5 d'authentification (`app/auth/routes.py`), 8 d'API (`app/api/`) |
| Tâche de fond | `app/tasks.py` | Crée **sa propre** application, puis `export_posts` |
| Commandes | `app/cli.py` | `flask translate init / update / compile` |
| Migrations | `migrations/versions/` (9 fichiers) | `flask db upgrade` |
| Démarrage | `boot.sh`, `Procfile`, `deployment/` | Migre la base puis lance gunicorn |

## Modules et rôle
| Module | Rôle en une ligne | Taille |
|---|---|---|
| `app/models.py` | Les 5 tables et presque toute la logique : mots de passe, jetons, abonnements, notifications | 356 |
| `app/main/` | Les pages : fil, profil, recherche, messages privés, export | 299 |
| `app/auth/` | Connexion, inscription, mot de passe oublié | 153 |
| `app/api/` | API JSON des utilisateurs, avec jetons | 154 |
| `app/tasks.py` | Export des messages par e-mail | 56 |
| `app/search.py`, `app/translate.py`, `app/email.py` | Les trois services externes | 73 |
| `config.py` | Toute la configuration, lue dans l'environnement | 25 |

## Calculs critiques
Aucun calcul d'argent. La logique sensible est l'accès au compte :
| Calcul | Où | Ce qui casse s'il est faux |
|---|---|---|
| Jeton de mot de passe oublié (signé, valable 600 s) | `app/models.py:181-193` | Prise de contrôle d'un compte |
| Jeton d'API (valable 3 600 s, renouvelé à 60 s de la fin) | `app/models.py:259-279` | Accès à l'API après expiration ou révocation |
| Fil des messages suivis | `app/models.py:166-179` | Messages manquants ou en double |
| Avancement de l'export | `app/tasks.py:42` | Tâche jamais marquée terminée |

## Données sensibles
| Donnée | Où | Protection constatée |
|---|---|---|
| Mot de passe | `user.password_hash` | Haché par Werkzeug (`app/models.py:134-138`) |
| E-mail | `user.email` | Absent des réponses d'API par défaut (`to_dict`) ; envoyé haché en MD5 à Gravatar |
| Jeton d'API | `user.token` | Stocké en clair dans la base |
| Messages privés | `message.body` | Stockés en clair |
| Secrets | variables d'environnement lues dans `config.py` | `.env` n'est **pas** dans `.gitignore` |

## Zones à risque
| Zone | Pourquoi | Confiance |
|---|---|---|
| `config.py:9` | Si `SECRET_KEY` manque, une valeur publique écrite dans le code signe les sessions et les jetons de mot de passe oublié | certaine |
| `app/translate.py:14` | Appel externe sans délai maximal ; `app/main/routes.py:159` lit `data['text']` sans vérifier | certaine |
| `app/models.py:41-51` | L'index de recherche est mis à jour **après** l'enregistrement en base, sans gestion d'erreur : si Elasticsearch tombe, base et index divergent | à vérifier |
| `app/tasks.py:52-56` | Un export en échec est marqué terminé comme un export réussi ; l'utilisateur n'est pas prévenu | certaine |
| `app/api/users.py:45-61` | L'inscription par l'API ne valide ni le format de l'e-mail ni le mot de passe, contrairement au formulaire web | probable |
| `app/auth/routes.py:33` | Déconnexion par simple lien (`GET`) | certaine |
| `app/main/routes.py:16-20` | Une écriture en base à chaque requête d'un utilisateur connecté | certaine |

## Dette connue
- 4 tests, tous sur le modèle `User` (`tests.py`). Rien sur l'authentification, l'API, les tâches, le mot de passe oublié.
- Pas d'intégration continue (aucun dossier `.github`).
- Dépendances figées en décembre 2023 (`requirements.txt`) ; image Docker `python:slim` sans version.
- `app/tasks.py:40` : une pause de 5 secondes par message exporté.
- `config.py:19` : l'adresse des administrateurs est un exemple écrit dans le code ; elle sert d'expéditeur à tous les e-mails.
- Le jeton de mot de passe oublié reste utilisable jusqu'à son expiration, même après usage.

## Règles invisibles
- Tout passe par `create_app()` : rien n'est configuré à l'import, sauf `app/tasks.py` qui crée sa propre application.
- Les routes ne contiennent presque pas de logique : elle est dans `app/models.py`.
- Chaque page de `app/main/` exige une connexion. Dans l'API, seule la création de compte est ouverte.

## Non vérifié
- Rien n'a été lancé : ni l'application, ni les tests, ni les migrations.
- Vulnérabilités des dépendances (T-24) non recherchées.
- Gabarits HTML et JavaScript lus en diagonale : pas de contrôle d'accessibilité (T-26).
```

L'exemple fait 84 lignes, plus que la cible de 60 : sept éléments branchés et sept zones à risque pour un projet de 2 662 lignes. Voir « Doutes et limites ».

### 6. Comment DeepAudit construit la carte

| Étape | Ce qu'il fait | Tâche liée |
|---|---|---|
| 1 | Reconnaît la stack et trouve les points d'entrée (fichiers marqueurs, fichiers de démarrage, `Procfile`, `Dockerfile`) | T-05 |
| 2 | Liste les fichiers suivis par Git avec leur taille, et écarte ce qui est généré | T-06 |
| 3 | Lit d'abord la configuration, puis les modèles de données, puis les routes | — |
| 4 | Cherche les calculs critiques : argent, dates, droits, jetons | T-02, T-28 |
| 5 | Cherche les données sensibles et les secrets | T-15 |
| 6 | Remplit les zones à risque à partir des anomalies déjà trouvées par l'audit | T-01, T-12 |
| 7 | Si un outil de graphe est installé, s'en sert pour « qui appelle quoi ». Sinon, s'en passe | T-07 |

La carte se construit donc **pendant** l'audit, pas avant : les étapes 1 à 3 servent de toute façon à auditer.

## Ce que j'ai testé moi-même

**J'ai rempli le modèle sur un vrai projet**, `miguelgrinberg/microblog` au commit `a975ef6`, cloné le 2026-12-25.

- **Lecture.** `git ls-files` puis un comptage de lignes : 2 662 lignes hors fichiers statiques et traductions. J'ai lu en entier `config.py`, `microblog.py`, `app/__init__.py`, `app/models.py`, les routes, l'API, `app/tasks.py`, `app/search.py`, `app/translate.py`, `app/email.py`, `boot.sh`, `Dockerfile`, `Procfile` et les fichiers de `deployment/supervisor/`.
- **Ordre suivi** : configuration, points d'entrée, modèles, routes, services externes, tests. La configuration lue en premier donne tout de suite la liste des services branchés (7 ici).
- **Vérifications par commande** :
  - 27 décorateurs de route (14 dans `main`, 5 dans `auth`, 8 dans `api`), soit 26 fonctions, car la page d'accueil a deux adresses ;
  - 9 fichiers de migration ;
  - 4 tests dans `tests.py`, une seule classe ;
  - `git check-ignore .env` ne renvoie rien : `.env` n'est pas ignoré ;
  - une recherche de `timeout` dans `app/` : aucun résultat ;
  - aucun `TODO` ni `FIXME` dans le code Python.
- **Ce que la carte a fait remonter sans que je le cherche** : la tâche de fond crée sa propre application (visible seulement en listant **tous** les points d'entrée, règle 4), et l'absence de calcul d'argent (règle 5).
- **Piège à faux positif rencontré** : `md5` dans `app/models.py:141`. Il sert à construire l'adresse de la photo Gravatar, pas à hacher un mot de passe. Les mots de passe passent par Werkzeug.

**Ce que je n'ai pas fait** : lancer l'application ou ses tests ; faire relire la carte par quelqu'un qui connaît le projet ; mesurer le temps gagné par un repreneur.

## Doutes et limites

- **Un seul projet, petit et propre.** C'est un exemple de tutoriel, bien rangé, de moins de 3 000 lignes. Sur un projet de 200 000 lignes, la rubrique « Modules » ne tient pas en une page au niveau du fichier : il faut descendre au niveau du dossier, et s'appuyer sur la stratégie de T-06.
- **La cible d'une page n'est pas tenue dans mon exemple** (84 lignes). Soit on accepte une page et demie, soit on limite chaque tableau à 5 lignes et on renvoie le reste au rapport. Je penche pour la limite à 5 lignes, sans l'avoir testée.
- **Personne n'a jugé la carte.** Je l'ai écrite et relue seul. Rien ne prouve qu'un repreneur y trouve ce qu'il cherche.
- **Les zones à risque de l'exemple ne sont pas prouvées par exécution.** Celle sur l'index de recherche est marquée « à vérifier » : elle vient de la lecture de `after_commit`, pas d'un essai avec Elasticsearch arrêté.
- **« Aucun calcul d'argent » rend l'exemple moins parlant** pour le cas du porteur (la puissance souscrite). Un second exemple sur un projet de facturation serait utile.
- **Les références parlent de documentation écrite par l'équipe**, pas d'une carte reconstruite par un tiers. Aucune ne traite la reprise de code en tant que telle : l'adaptation est de moi.
- **Le « deux fois » et « dix fois » de l'article ARCHITECTURE.md** est une impression de son auteur, pas un chiffre mesuré : à ne pas citer comme un fait.
- **arc42** : je n'ai lu que la page de vue d'ensemble, pas le détail des 12 sections.
- Les recherches documentaires ont été faites avec un assistant IA, puis vérifiées sur les pages citées.

## Droits

Reformulé, citations courtes seulement. Le projet `microblog` est sous licence MIT (Miguel Grinberg) : la carte décrit son code et en cite des noms de fichiers, sans en recopier. Aucun code de client.
