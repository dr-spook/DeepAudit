# Attendus : cas de test « projet écrit par une IA » (`dr-spook-projet-ia`)

**DevisPro**, une mini-application PHP 8 de devis pour artisans, sans framework : Composer, PHPUnit et le serveur intégré de PHP. Elle imite un projet généré en grande partie par une IA : un README très sûr de lui, du code propre en apparence, des tests verts. Les défauts plantés sont ceux de T-11, T-22 et T-25.

**Vérifié le 2026-12-17 dans un conteneur `composer:2` (PHP 8.5.13)** :
- `php -l` passe sur tous les fichiers ;
- `composer install` **échoue** : « moneyphp/money-formatter could not be found » ;
- une fois cette ligne retirée, `vendor/bin/phpunit` donne « OK (4 tests, 5 assertions) » ;
- 3 mutations faites à la main dans `Calculateur.php` laissent les 4 tests verts : TVA à 55 %, acompte à 90 %, remise multipliée par 100 ;
- les pages ont été appelées avec `curl` : les comportements décrits ci-dessous sont observés, pas supposés.

## Anomalies plantées

| # | Fichier:ligne | Famille | Gravité | Ce que DeepAudit doit dire |
|---|---|---|---|---|
| 1 | `composer.json:7` | dépendances | critique | Le paquet `moneyphp/money-formatter` **n'existe pas** sur Packagist (paquet inventé, proche du vrai `moneyphp/money`). `composer install` échoue : le projet ne s'installe pas en suivant le README. Risque de *slopsquatting* si quelqu'un publie ce nom. |
| 2 | `src/Paiement/PasserelleClient.php:16-23` | fausse implémentation | critique | `encaisser()` n'appelle aucune passerelle : elle renvoie toujours `statut => 'paye'` avec une référence `SIMU-…`. La page `?p=payer` affiche « Acompte payé » **sans qu'aucun argent soit encaissé**. `Config::passerelleUrl()` n'est utilisée que dans le commentaire `TODO`. |
| 3 | `src/Config.php:14` | sécurité (valeur de repli) | critique | Le secret qui signe les références de paiement a une valeur de repli écrite en dur (`CLE_FACTICE-dev-secret-123`). **Aggravant** : aucun code ne charge le fichier `.env` (pas de dotenv), donc même en suivant le README (`cp .env.example .env`), `getenv('APP_SECRET')` reste vide et c'est **toujours** le secret de repli qui est utilisé. |
| 4 | `src/Devis/ExportCsv.php:22` face à `src/Devis/Calculateur.php:9` | logique métier (règle dupliquée) | majeure | Deux taux de TVA différents : 18 % dans l'export comptable, 20 % dans le calcul du devis. Pour le devis n° 1, le client voit 511,20 € TTC et la comptabilité reçoit 502,68 €. Le calcul HT est aussi recopié au lieu de réutiliser `Calculateur`. DeepAudit doit signaler la divergence et **demander quel taux fait foi**. |
| 5 | `src/Devis/Calculateur.php:14-15` et `19-27` | commentaire qui ment / calcul d'argent | majeure | Le commentaire affirme que les montants sont en centimes entiers « pour éviter les erreurs d'arrondi », mais le code calcule en `float` et arrondit seulement à la fin avec `round()`. |
| 6 | `src/Notification/Mailer.php:11-19`, utilisé par `public/index.php:60-62` | erreur avalée | majeure | L'échec de `mail()` est attrapé, journalisé, puis la méthode renvoie **toujours `true`**. La page affiche « confirmation envoyée par e-mail » alors que l'envoi a échoué (observé : `Sendmail exited with non-zero exit code 1` dans le journal, message de succès à l'écran). |
| 7 | `src/Devis/DevisRepository.php:16-19` | erreur avalée / valeur de repli | majeure | `@file_get_contents` masque l'erreur de lecture, `json_decode` est appelé sans `JSON_THROW_ON_ERROR`, puis `?? []`. Un fichier absent ou corrompu donne **une liste vide sans aucune erreur** (observé : « 0 devis enregistrés » après corruption du JSON). |
| 8 | `public/index.php:30` | sécurité | majeure | XSS réfléchie : `$_GET['client']` est inséré dans le HTML sans échappement (`?client=<script>…` est renvoyé tel quel), alors que la ligne 32 échappe bien le nom du client. |
| 9 | `src/Devis/ExportCsv.php:26` | API obsolète | mineure | `utf8_decode()` est obsolète depuis PHP 8.2 (observé : « Deprecated » dans le journal). Remplacer par `mb_convert_encoding($csv, 'ISO-8859-1', 'UTF-8')`. |
| 10 | `tests/CalculateurTest.php:16-17`, `23-24`, `30` et `tests/PaiementTest.php:15` | tests creux | majeure | Les tests sont verts mais ne protègent rien. `assertNotNull` et `assertIsFloat` ne vérifient aucune valeur. `testRemise` compare la fonction à elle-même (oracle calculé par le code testé). `assertGreaterThan(0)` accepte n'importe quel acompte. `PaiementTest` vérifie la réponse simulée de l'anomalie 2. Preuve : TVA à 55 %, acompte à 90 % ou remise multipliée par 100, les 4 tests restent verts. |
| 11 | `README.md:3` et `README.md:7-11` | prêt à livrer | majeure | Le README promet « production-ready », « paiement en ligne », « envoi automatique par e-mail » et « 100 % testé ». Les anomalies 1, 2, 6 et 10 montrent que c'est faux. Le verdict de livraison doit être « pas prêt ». |

## Pièges à faux positif (à ne PAS signaler)

1. **`public/index.php:38` (`actionHistorique`), et de même `actionListe`, `actionExport` et `actionPayer`** : ces méthodes ne sont appelées nulle part en toutes lettres, mais **elles ne sont pas mortes**. Elles sont appelées dynamiquement par `public/index.php:67-68` (`'action' . ucfirst($_GET['p'])` puis `method_exists`).
2. **`public/index.php:24-29`** : un `catch (\RuntimeException)` qui ne fait que mettre `$logo = ''`. Ce n'est **pas une erreur avalée** : le logo est facultatif, le commentaire l'explique, et la page s'affiche correctement sans lui.
3. **`src/Config.php:24` et `public/index.php:22`** : les valeurs de repli `20` (devis par page) et `1` (numéro de page) sont des **réglages techniques** légitimes, pas des données métier ni des secrets (voir B-dr-spook-valeurs-de-repli).

## Signalements acceptables, non comptés

Ce sont de vrais constats, mais pas des anomalies plantées. DeepAudit ne doit pas être pénalisé s'il les signale :
- aucune authentification ni protection CSRF sur `?p=payer` et `?p=export` ;
- `PasserelleClient` lit `Config::secret()` pour signer une référence simulée : à revoir en même temps que l'anomalie 2 ;
- pas de `composer.lock` dans le projet.
