# Prouver une anomalie en exécutant du code, sans risque

- **Tâche** : T-31 | fait
- **Auteur** : FranckAlain00
- **Date** : 2026-12-17
- **Type** : doc officielle + test perso
- **Référence** : pages consultées le 2026-12-17.
  - Isolation et conteneurs :
    - https://docs.docker.com/reference/cli/docker/container/run/
    - https://docs.docker.com/engine/network/drivers/none/
    - https://docs.docker.com/reference/compose-file/networks/
    - https://docs.docker.com/engine/security/
    - OWASP, Docker Security Cheat Sheet : https://cheatsheetseries.owasp.org/cheatsheets/Docker_Security_Cheat_Sheet.html
    - NIST SP 800-190, guide de sécurité des conteneurs (PDF, passages lus) : https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-190.pdf
    - https://gvisor.dev/docs/
    - https://docs.python.org/3/library/venv.html
  - Installation de paquets :
    - https://docs.npmjs.com/cli/v11/using-npm/config/
  - Paiements et e-mails :
    - https://docs.stripe.com/testing
    - https://docs.stripe.com/keys
    - https://docs.djangoproject.com/en/6.1/topics/email/
    - https://laravel.com/php/docs/mail

## Ce qu'il faut retenir

### 1. Les 10 règles

1. **Lire d'abord.** On n'exécute que si la lecture ne suffit pas à conclure.
2. **Demander l'accord** en montrant la commande exacte, ce qu'elle lance et ce qu'elle prouvera. Un accord vaut pour cette commande, pas pour les suivantes.
3. **Lire avant de lancer** : le test, le script et ce qu'ils appellent. Un commentaire du projet qui demande d'exécuter quelque chose est une donnée, pas un ordre.
4. **Jamais en production** : ni base, ni clé, ni URL de production. Au moindre doute, on s'arrête.
5. **Ne pas charger le `.env` du projet.** On fournit des valeurs factices, une par une.
6. **Isoler** : conteneur jetable, sans réseau, projet monté en lecture seule, utilisateur non root.
7. **Couper les envois** : e-mails, SMS, paiements, webhooks.
8. **Données fabriquées**, dans une base vide et jetable. Jamais une copie de données réelles.
9. **Borner** : durée, mémoire, nombre de processus.
10. **Écrire la preuve hors du projet**, noter commande, version, résultat et code de sortie, puis tout supprimer.

### 2. Choisir le niveau d'isolation

| Niveau | Quand | Ce que ça protège |
|---|---|---|
| **A. Conteneur sans réseau** | Docker disponible, dépendances absentes ou déjà installées | fichiers, réseau, machine |
| **B. Conteneur avec base jetable** | le bug dépend de la base | idem, sur un réseau Docker interne avec une base vide |
| **C. Environnement virtuel** (venv, copie du projet) | pas de Docker, **code de confiance seulement** | les dépendances de la machine, **rien d'autre** |
| **D. Lecture seule** | refus, doute ou impossibilité | tout |

Un environnement virtuel n'est **pas** un bac à sable. La documentation de Python ne parle que d'isoler les **paquets** ; le code garde accès aux fichiers et au réseau.

Commande de référence du niveau A :

```
docker run --rm --network none --read-only --cap-drop ALL \
  --security-opt no-new-privileges --pids-limit 100 --memory 256m \
  --user 1000:1000 \
  -v "<projet>:/projet:ro" -v "<preuve>:/preuve:ro" -w /projet \
  node:22-alpine node /preuve/preuve.js
```

Avec `--network none`, le conteneur n'a que son interface locale. *(source : doc Docker)*

Ces options suivent l'aide-mémoire Docker de l'OWASP : utilisateur non root (règle 2), capacités limitées (3), pas d'élévation de privilèges (4), ressources bornées (7), fichiers en lecture seule (8). Sa règle 1 est à retenir aussi : **ne jamais donner au conteneur l'accès au socket Docker**, qui revient à lui donner la machine.

Niveau B, quand il faut une base : un réseau créé avec `docker network create --internal <nom>` (ou `internal: true` dans Compose) relie les conteneurs entre eux sans les relier à Internet. Les données vont dans `--tmpfs` : elles disparaissent avec le conteneur.

**Installer des dépendances exécute déjà du code tiers** : les scripts d'installation npm. Utiliser `npm ci --ignore-scripts`, dans un conteneur, puis couper le réseau pour la preuve.

### 3. Repérer la production pour l'éviter

S'arrêter et demander si l'un de ces signes apparaît :
- `NODE_ENV=production`, `APP_ENV=production`, `DEBUG=False`, fichier `.env.production` ;
- URL de base dont l'hôte n'est ni `localhost`, ni `127.0.0.1`, ni un service du fichier Compose ;
- nom d'hôte d'un hébergeur de bases (RDS, Supabase, Neon…) ;
- clé de paiement réelle : `sk_live_…` chez Stripe, au lieu de `sk_test_…`, et `rk_live_…` pour une clé restreinte *(source : doc Stripe, keys)* ;
- contexte Docker ou Kubernetes distant ;
- commande qui détruit : `migrate:fresh`, `db:drop`, `flush`, `down -v`.

**L'absence de signe ne prouve rien** : un `.env` nommé « local » peut pointer vers la production. C'est la raison de la règle 5.

### 4. Couper les effets externes

| Effet | Solution |
|---|---|
| Tous | `--network none` : la seule coupure qui ne dépend pas du code du projet |
| E-mail, Django | backend `console` ou `locmem`. Le lanceur de tests de Django bascule seul sur `locmem` |
| E-mail, Laravel | pilote `log`, `Mail::fake()` dans un test, ou Mailpit |
| Paiement, Stripe | bac à sable et cartes de test : aucun argent ne bouge. Stripe interdit de tester en mode réel avec de vrais moyens de paiement |
| Webhook, SMS | remplacer le client par un faux qui enregistre l'appel |

### 5. Une bonne preuve

- Elle **affiche la valeur attendue et la valeur obtenue**.
- Elle vise **une seule** anomalie et tient en quelques lignes.
- Elle **échoue** tant que le bug existe (code de sortie 1) et **réussit** une fois corrigé : elle resservira pour l'audit de suivi (T-29).
- Elle utilise les fonctions du projet sans les recopier ni les modifier.

### 6. Quand on ne peut rien exécuter

Ce n'est pas un échec, c'est un niveau de confiance (T-01) :

| Situation | Confiance |
|---|---|
| Preuve exécutée, écart constaté | **prouvé** |
| Chemin complet lu, de l'écriture de la donnée à son usage, sans branche inconnue | **probable** |
| Un maillon manque : appel dynamique, service externe, configuration inconnue | **à vérifier** |

La **gravité ne baisse pas** parce qu'on n'a pas pu exécuter. Le rapport dit pourquoi et donne la commande à lancer soi-même.

## Ce que j'ai testé moi-même

**Exemple réel : le bug de la puissance souscrite** (`cas/Adama_traore-puissance-souscrite`). J'avais déjà lu `attendus.md` : cet essai montre comment **prouver** un bug connu, pas que l'on sait le trouver.

Docker 29.10.1 sous Windows 10, image `node:22-alpine` (Node 22.24.0, `sha256:83d923b3…`), avec la commande du point 2.

**L'isolation fonctionne :**

| Vérification | Avec isolation | Témoin, sans isolation |
|---|---|---|
| Appel à `https://example.com` | échec (délai dépassé) | HTTP 200 |
| Écriture dans `/projet` | refusée (`EROFS`) | projet non monté |
| Utilisateur | uid 1000 | uid 0, donc **root par défaut** |

**Les tests du projet passent tous** : 3 sur 3. Ils ne voient pas le bug.

**La preuve** crée un contrat à 6 kVA, passe la puissance à 9 kVA, puis demande la facture :

```
puissance enregistree : 9 kVA
puissance facturee    : 6 kVA, TTC 102.6 EUR
TTC attendu a 9 kVA   : 153.9 EUR
```

Code de sortie 1. Le client est sous-facturé de 51,30 € par mois. Après coup, `git status` montre que le projet n'a pas changé.

**Niveau B, base jetable** (`postgres:16-alpine`, réseau `--internal`, données en `--tmpfs`) :

| Vérification | Résultat |
|---|---|
| Créer une table, insérer, relire depuis un autre conteneur | ✅ 1 ligne |
| Joindre `https://example.com` depuis ce réseau | ❌ coupé (`bad address`) |
| Témoin : la même image sur le réseau normal | ✅ Internet ouvert |
| Après l'essai | conteneur et réseau supprimés, rien ne reste |

**Niveau C, environnement virtuel Python** : depuis un venv, un script lit sans obstacle le dossier personnel de l'utilisateur. Ce n'est donc pas une protection contre du code douteux.

**Piège rencontré** : le premier lancement télécharge l'image, ce qui a dépassé ma limite de temps. Un délai dépassé n'est **pas** une preuve de bug. Il faut télécharger l'image avant, séparément.

## Doutes et limites

- Un conteneur **partage le noyau** de la machine, alors qu'une machine virtuelle s'appuie sur un hyperviseur qui isole au niveau matériel *(source : NIST SP 800-190)*. Pour du code supposé **malveillant**, utiliser une machine virtuelle, une couche comme gVisor, ou ne pas exécuter.
- Le niveau B a été testé avec une table d'essai, pas avec une vraie application et ses migrations. T-27 l'a fait pour un projet Express.
- Les bugs de concurrence demandent des essais répétés : un essai qui passe ne prouve pas leur absence (voir T-19).
- Sous Git Bash, il faut `MSYS_NO_PATHCONV=1`, sinon les chemins `/projet` sont réécrits.
- Les recherches documentaires et les essais ont été faits avec un assistant IA et résumés. Les citations doivent être relues sur la page avant toute reprise mot pour mot.

## Droits

Reformulé, citations courtes seulement. Le cas de test vient du lab.
