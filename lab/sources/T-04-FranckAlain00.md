# Erreurs de structure, de syntaxe et de configuration : les repérer avec ou sans outil

- **Tâche** : T-04 | fait
- **Auteur** : FranckAlain00
- **Date** : 2026-12-17
- **Type** : doc officielle + étude + test perso
- **Référence** : pages consultées le 2026-12-17.
  - Étude :
    - [Revue] Xu et al., « Early Detection of Configuration Errors to Reduce Failure Damage », USENIX OSDI 2016 : https://www.usenix.org/system/files/conference/osdi16/osdi16-xu.pdf
  - HTML :
    - Norme HTML (WHATWG), syntaxe : https://html.spec.whatwg.org/multipage/syntax.html
    - Validateur Nu, celui du W3C : https://raw.githubusercontent.com/validator/validator/main/README.md
    - https://html-validate.org/rules/close-order.html
  - JavaScript :
    - https://nodejs.org/api/cli.html
    - https://eslint.org/docs/latest/use/command-line-interface
    - https://raw.githubusercontent.com/import-js/eslint-plugin-import/main/docs/rules/no-unresolved.md
  - Python, PHP, Go :
    - https://docs.astral.sh/ruff/rules/
    - https://phpstan.org/user-guide/rule-levels
    - https://pkg.go.dev/cmd/vet
  - Liens :
    - https://raw.githubusercontent.com/lycheeverse/lychee/master/README.md
  - Configuration :
    - Twelve-Factor App, III. Config : https://12factor.net/config
    - https://laravel.com/php/docs/configuration
    - https://nextjs.org/docs/app/guides/environment-variables
    - https://vite.dev/guide/env-and-mode
    - https://pydantic.dev/docs/validation/latest/concepts/pydantic_settings/
    - https://raw.githubusercontent.com/dotenv-linter/dotenv-linter/master/README.md
    - CWE-1188, valeur par défaut non sûre : https://cwe.mitre.org/data/definitions/1188.html
  - Projets publics testés (version exacte) :
    - https://github.com/gothinkster/node-express-realworld-example-app/tree/30b68e1e881462b2f4164ea09ab4c4f5699c7b0b
    - https://github.com/vercel/commerce/tree/f7521d57d29f0eb3d23c1399cf9bb299d61fcd21
    - https://github.com/fastapi/full-stack-fastapi-template/tree/a79cf1cd4c4b3884b24a9361844726736ae423fb
    - https://github.com/laravel/laravel/tree/238e7861b16b8ee97a20488fc239e4c614e2793e
    - https://github.com/wagtail/bakerydemo/tree/b9db42707b62473786a4583d491ecb36aa327972

## Ce qu'il faut retenir

### 1. L'outil de référence par écosystème

| Écosystème | Commande | Ce qu'elle trouve | Testé ? |
|---|---|---|---|
| **HTML** | `npx html-validate "**/*.html"` | balise non fermée, balise croisée | ✅ |
| **HTML** (W3C) | `docker run --rm -v <dossier>:/data ghcr.io/validator/validator:latest vnu --skip-non-html /data` | conformité à la norme HTML | ✅ (service en ligne du W3C) |
| **JS / TS** | `node --check fichier.js` | syntaxe **seulement** | ✅ |
| **JS / TS** | `npx eslint .` avec la règle `import/no-unresolved` | import relatif cassé. Pour `require()`, activer l'option `commonjs: true`, désactivée par défaut | ✅ (avec le plugin `import-x`) |
| **Python** | `ruff check --select F .` | import inutilisé (F401), redéfinition (F811), nom inconnu (F821) | ✅ |
| **PHP** | `vendor/bin/phpstan analyse -l 0 src` | dès le niveau 0 : classes, fonctions inconnues, mauvais nombre d'arguments | ✅ |
| **Go** | `go vet ./...` | code inatteignable, format `Printf` qui ne correspond pas au type | ✅ |

**Règles d'usage :**
- **Réutiliser la configuration du projet** si elle existe. Ne pas imposer un style : garder les erreurs, ignorer la mise en forme.
- Ne jamais lancer `--fix` : DeepAudit ne modifie rien sans accord.
- Un outil absent ne s'installe pas dans le projet audité. On passe à la méthode manuelle et on le dit dans la couverture.
- **Le validateur en ligne envoie la page à un service externe** : ne jamais l'utiliser sur le code d'un client. Prendre la version locale.
- **« La syntaxe est bonne » ne veut pas dire « ça marche »** : voir l'essai 2.

### 2. Comparer la configuration lue et la configuration documentée, pas à pas

**Pourquoi ça compte :**
- Dans les logiciels étudiés par Xu et al., **14,0 % à 93,2 %** des réglages critiques (fiabilité, disponibilité) n'ont **aucun contrôle dédié au démarrage**. L'erreur reste cachée jusqu'au jour où le réglage sert. *(OSDI 2016, constat 1)*
- Chez l'entreprise étudiée, ces erreurs cachées font **75 %** des incidents de configuration les plus graves. *(même étude, tableau 1)*
- Twelve-Factor demande de séparer strictement configuration et code, avec un test simple : pourrait-on publier le code à l'instant sans exposer d'identifiants ? *(12factor.net/config)*

**Conséquence pour DeepAudit** : signaler aussi une variable obligatoire **lue tard** (pendant une requête) sans être contrôlée au démarrage.

1. **Lister ce que le code lit.** Chercher :
   - JS : `process.env.X`, `process.env['X']`, `import.meta.env.X`, et la forme déstructurée `const { X } = process.env` ;
   - Python : `os.environ['X']`, `os.environ.get('X')`, `os.getenv('X')`, **et les champs des classes `BaseSettings`** (pydantic : le nom du champ est celui de la variable, sans tenir compte des majuscules) ;
   - PHP : `env('X')`, `getenv('X')`, `$_ENV['X']` ; Go : `os.Getenv("X")` ; Ruby : `ENV['X']`, `ENV.fetch('X')` ; Java : `System.getenv("X")` ; Prisma : `env("X")`.
2. **Lister ce qui est documenté** : clés de `.env.example`, même commentées, puis noms cités dans le README et `docs/`.
3. **Repérer les accès dynamiques** (`process.env[nom]`, boucle sur `os.environ`). S'il y en a, la comparaison est incomplète : baisser la confiance.
4. **Lues mais non documentées.** Pour chacune, regarder si le code a une valeur de repli :
   - pas de repli → le projet casse chez un nouveau venu : **majeure**, ou critique si rien ne démarre ;
   - repli technique (port, délai) → ne pas signaler, ou une seule ligne groupée ;
   - repli sur un **secret** → **critique**, voir B-dr-spook-valeurs-de-repli (faiblesse répertoriée : CWE-1188).
5. **Documentées mais jamais lues.** Chercher le nom dans **tout** le dépôt. Trois explications :
   - lue par le framework ou un outil → rien à signaler ;
   - reste d'une ancienne version → nettoyage ;
   - **la valeur est écrite en dur dans le code** à la place → très grave si c'est un secret.
6. **Comparer dev et production** : mêmes clés dans chaque `.env.*` et dans le fichier Compose ; mode debug coupé en production.

**Trois pièges de framework :**
- **Laravel** : après `config:cache`, le `.env` n'est plus chargé. Un appel à `env()` **hors** de `config/` ne renvoie alors plus que les variables du système. C'est un bug qui n'apparaît qu'en production. *(source : doc Laravel, configuration)*
- **Next.js** : les variables `NEXT_PUBLIC_…` sont figées **au build**, et un accès dynamique n'est pas remplacé. Changer la variable sans reconstruire ne fait rien. *(source : doc Next.js, environment variables)*
- **Vite** : toute variable `VITE_…` est **copiée dans le code envoyé au navigateur**. Une clé secrète ainsi nommée est publique : critique. *(source : doc Vite, env and mode)*

`dotenv-linter` vérifie la forme des fichiers `.env` (clé en double, caractère invisible…). Je n'ai pas vu dans son README de comparaison avec le code : il complète la méthode, il ne la remplace pas.

### 3. Liens et chemins cassés

1. Extraire `src`, `href`, `url(…)` des pages et styles, et les chemins relatifs des `import` et `require`.
2. Écarter les URL externes, les ancres et tout ce qui contient du gabarit (`{{ }}`, `<%= %>`, `${ }`).
3. Chemin commençant par `/` : le chercher dans le **dossier public** (`public/`, `static/`), pas à la racine du disque.
4. Import sans extension : essayer les extensions de la stack et `index.*`.
5. Chemin introuvable : **vérifier que ce n'est pas une route** avant de conclure.
6. Respecter la **casse** : `Logo.png` et `logo.png` sont le même fichier sous Windows, pas sous Linux.

Pour les liens externes et le Markdown, `lychee` convient ; son option `--offline` limite la vérification aux fichiers locaux.

**Balises** : ne pas signaler `<br>`, `<img>`, `<input>`… sans fermeture. La norme HTML interdit même de leur en mettre une. *(source : WHATWG)*

### 4. Gravité (échelle T-01)

| Cas | Gravité |
|---|---|
| Erreur de syntaxe ou import cassé sur un chemin utilisé | critique si rien ne démarre, sinon majeure |
| Variable obligatoire non documentée | majeure |
| Script introuvable dont dépend une page | majeure |
| Lien interne mort, balise non fermée sans effet grave | mineure |
| Icône manquante, variable documentée mais abandonnée | nettoyage |

## Ce que j'ai testé moi-même

Le 2026-12-17, sous Windows 10, avec Node 26.13, Python 3.14, PHP 8.3 en conteneur et Go 1.27.5. Les pages et fichiers piégés sont écrits pour cet essai.

**Essai 1 : page piégée** (une `<div>` non fermée, un script au mauvais nom, un lien mort)
- `html-validate` 11.29.0 désigne la bonne ligne : `6:2 Unclosed element '<div>'`. Mais cette **seule** erreur produit aussi 5 messages en cascade (`</main>`, `</body>`, `</html>`…). Il faut **remonter à la première cause** et ne signaler qu'une anomalie. Un 7ᵉ message portait sur un attribut `type` recommandé : c'est du bruit.
- Sur la **même page**, le validateur du W3C donne 2 messages seulement, dont la vraie cause : `6.1 Unclosed element "div"`.
- Aucun des deux ne dit rien du script ni du lien cassés : ce n'est pas leur rôle.

**Essai 2 : la syntaxe seule ne suffit pas**
- Un module qui importe un fichier inexistant passe `node --check` (code 0). ESLint 10.17.0 le trouve : `Unable to resolve path to module './calcul.mjs'`.
- Un fichier Python qui utilise un nom inconnu passe `py_compile` (code 0). Ruff 0.17.7 le trouve : `F821 Undefined name`.
- Un fichier PHP avec une fonction inconnue, une classe inconnue, un argument manquant et un `require` vers un fichier absent passe `php -l`. PHPStan 2.4.0 au niveau 0 trouve les **3 premiers**, mais **pas le fichier absent** : la recherche de chemins du point 3 reste nécessaire.
- Un programme Go qui affiche un texte avec `%d` **compile** (code 0). `go vet` signale le mauvais format et une ligne jamais atteinte.

**Essai 3 : liens et imports**, script maison selon la méthode du point 3
- Page piégée : 3 références cassées sur 3 trouvées.
- `node-express-realworld-example-app` : 49 références, aucune alerte. `vercel/commerce` : 37, aucune.
- `full-stack-fastapi-template` (`a79cf1c`) : **un vrai défaut**, `frontend/index.html:5` pointe vers `/vite.svg`, absent de `public/`. Sans lui indiquer le dossier public, le script accusait aussi à tort `favicon.png`.

**Essai 4 : comparaison de configuration** sur 5 projets publics et les 2 cas du lab

| Projet | Lues, non documentées | Documentées, « jamais lues » | Après vérification |
|---|---|---|---|
| Cas `Adama_traore-securite` | 0 | 1 : `API_SECRET_KEY` | **Vraie anomalie critique** : le secret est écrit en dur dans `config.py:11`, donc remplir le `.env` n'a aucun effet |
| `laravel/laravel` | 82 sur 131 | 4 | Les lignes lues affichées ont presque toutes un repli technique : 82 alertes seraient du bruit |
| `full-stack-fastapi-template` | 1 | 11 | Les champs vérifiés sont lus par une classe `BaseSettings` : **faux positifs** de la recherche par motif |
| `vercel/commerce` | 1 | 1 | `COMPANY_NAME` est lue par déstructuration : **faux positif** |
| `bakerydemo` | 31 sur 32 | 8 | Les `CSP_…` sont lues par une boucle : **faux positifs** |

**Conclusion** : la recherche par motif trouve vite les candidats, mais se trompe souvent. Chaque nom doit être recherché dans tout le dépôt avant d'être signalé.

## Doutes et limites

- lychee et dotenv-linter n'ont pas été lancés : ce qui en est dit vient de leur documentation. Le validateur du W3C a été testé en ligne, pas avec la commande Docker du tableau.
- PHPStan en mode normal a dépassé ma limite de temps en conteneur ; il a abouti avec `--debug`, qui n'utilise qu'un processus.
- Les gabarits (EJS, Blade, Twig, Jinja) ne sont pas du HTML pur. Le plus sûr est de valider la page **rendue**, ce qui demande d'exécuter le projet (voir T-31).
- Le seuil entre « repli technique » et « repli dangereux » demande une lecture humaine ou par l'agent.
- Les recherches documentaires et les essais ont été faits avec un assistant IA et résumés. Les citations doivent être relues sur la page avant toute reprise mot pour mot.

## Droits

Reformulé, citations courtes seulement. Aucun code des projets testés n'est copié.
