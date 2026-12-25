# Front : 14 contrôles d'erreur, de chargement et d'accessibilité, et ce que les outils voient vraiment

- **Tâche** : T-26 | fait
- **Auteur** : FranckAlain00
- **Date** : 2026-12-25
- **Type** : doc officielle + test perso
- **Référence** : pages consultées le 2026-12-25.
  - Norme :
    - WCAG 2.2, recommandation W3C (version du 12 décembre 2024) : https://www.w3.org/TR/WCAG22/
    - W3C WAI, ce que les outils savent et ne savent pas faire : https://www.w3.org/WAI/test-evaluate/tools/selecting/
    - MDN, zones d'annonce (*live regions*) : https://developer.mozilla.org/en-US/docs/Web/Accessibility/ARIA/Guides/Live_regions
  - Outils :
    - axe-core, README : https://raw.githubusercontent.com/dequelabs/axe-core/develop/README.md
    - axe-core, liste des règles : https://raw.githubusercontent.com/dequelabs/axe-core/develop/doc/rule-descriptions.md
    - `@axe-core/cli`, README : https://raw.githubusercontent.com/dequelabs/axe-core-npm/develop/packages/cli/README.md
    - Lighthouse, README (options de la ligne de commande) : https://raw.githubusercontent.com/GoogleChrome/lighthouse/main/readme.md
    - Lighthouse, calcul de la note d'accessibilité : https://developer.chrome.com/docs/lighthouse/accessibility/scoring
    - Pa11y, README : https://raw.githubusercontent.com/pa11y/pa11y/main/README.md
    - eslint-plugin-jsx-a11y, README : https://raw.githubusercontent.com/jsx-eslint/eslint-plugin-jsx-a11y/main/README.md
    - eslint-plugin-vuejs-accessibility, README : https://raw.githubusercontent.com/vue-a11y/eslint-plugin-vuejs-accessibility/main/README.md
    - eslint-plugin-i18next, README : https://raw.githubusercontent.com/edvardchen/eslint-plugin-i18next/main/README.md
    - eslint-plugin-i18next, règle `no-literal-string` et ses modes : https://raw.githubusercontent.com/edvardchen/eslint-plugin-i18next/main/docs/rules/no-literal-string.md
    - html-validate, README : https://raw.githubusercontent.com/html-validate/html-validate/master/README.md
  - Versions et licences : registre npm, `https://registry.npmjs.org/<paquet>/latest` pour chaque paquet cité.

## Ce qu'il faut retenir

### 1. La réponse courte

- **Les outils voient la moitié.** Sur ma page piégée de 16 défauts, les trois outils qui ouvrent un navigateur en trouvent **8 à eux tous**. Les 8 autres ne se trouvent qu'en lisant le code (voir « Ce que j'ai testé »).
- **Ce que les outils ne voient pas est justement ce que demande le besoin** : le formulaire qui échoue sans message, l'absence d'état de chargement, la liste vide sans texte. Aucun outil testé ne les signale.
- **C'est attendu.** axe-core annonce trouver en moyenne 57 % des problèmes WCAG *(source : README d'axe-core)*. Le W3C écrit que les outils ne peuvent pas tout vérifier et qu'un jugement humain reste nécessaire *(source : W3C WAI)*.
- **DeepAudit fait donc d'abord les contrôles de lecture**, qui marchent sans rien installer. Les outils sont un complément quand la page peut être servie et qu'un navigateur est disponible.

### 2. Les 14 contrôles, avec leur recette

Légende : 📖 = se trouve à la lecture, sans outil ; 🔧 = un outil le trouve ; 🧮 = demande un calcul ou un navigateur.

**A. Erreurs et états (ce que l'utilisateur voit quand ça se passe mal)**

| # | Contrôle | Recette de détection | Correctif minimal | Critère WCAG |
|---|---|---|---|---|
| 1 | **Formulaire dont l'appel échoue sans message** 📖 | Pour chaque envoi de formulaire (`fetch`, `axios`, action de formulaire) : chercher le `catch` et le cas « réponse en erreur ». S'il est vide, ou s'il ne fait que `console.log`, l'utilisateur ne voit rien. Vérifier aussi que le statut de la réponse est lu (voir T-21 et T-22) | Afficher un texte d'erreur près du bouton, dans une zone annoncée (contrôle 5) | — (défaut d'usage) |
| 2 | **Erreur de saisie montrée par la couleur seule** 📖 | Chercher les classes d'erreur ajoutées par le code (`invalid`, `error`, `is-invalid`) et vérifier qu'un **texte** accompagne la bordure rouge | Ajouter un message texte lié au champ par `aria-describedby`, et `aria-invalid="true"` sur le champ | 3.3.1 (A), 1.4.1 (A), 3.3.3 (AA) |
| 3 | **Pas d'état de chargement** 📖 | Dans chaque fichier qui charge des données (`fetch`, `useEffect`, `useQuery`, `axios`) : chercher un indicateur (`loading`, `isLoading`, `pending`, `spinner`, `skeleton`, `aria-busy`). Zéro résultat = suspect, à confirmer en lisant | Un état « chargement » affiché tant que la réponse n'est pas arrivée, et le bouton d'envoi désactivé pendant l'appel (évite le double clic de T-19) | — (défaut d'usage) |
| 4 | **Liste vide sans texte** 📖 | Pour chaque liste affichée par une boucle (`.map(`, `v-for`, `{% for %}`, `@foreach`) : chercher un test sur la longueur ou un bloc « vide » (`length === 0`, `{% empty %}`, `@forelse`, `v-if`) | Une phrase quand la liste est vide (« Aucune commande pour l'instant ») | — (défaut d'usage) |
| 5 | **Message de succès ou d'erreur non annoncé** 📖 | Le code écrit un message dans la page (`textContent =`, état `message`) : vérifier que la zone porte `role="status"`, `role="alert"` ou `aria-live`. Compter ces attributs dans le projet : zéro = suspect | `role="status"` sur la zone de message (ou `role="alert"` pour une erreur). La zone doit exister **vide** dans la page avant qu'on y écrive *(source : MDN)* | 4.1.3 (AA) |
| 6 | **Textes en dur** 📖 🔧 | D'abord regarder si le projet a une bibliothèque de traduction (`i18next`, `vue-i18n`, `gettext`, fichiers `locales/`). **Si oui**, tout texte visible écrit directement dans un composant est une anomalie. **Si non**, ce n'est pas une anomalie : le signaler une fois, en information | Passer le texte par la fonction de traduction du projet | — |

**B. Accessibilité de base**

| # | Contrôle | Recette de détection | Correctif minimal | Critère WCAG |
|---|---|---|---|---|
| 7 | **Image sans texte alternatif** 📖 🔧 | Chercher les balises `<img` qui n'ont pas d'attribut `alt` | `alt="description"`, ou `alt=""` si l'image est décorative | 1.1.1 (A) |
| 8 | **Champ sans libellé** 📖 🔧 | Compter les champs (`<input`, `<select`, `<textarea`) et les libellés (`<label`, `aria-label`, `aria-labelledby`). Un `placeholder` seul **n'est pas** un libellé : il disparaît à la saisie | Un `<label for="id-du-champ">` | 3.3.2 (A), 4.1.2 (A), 1.3.1 (A) |
| 9 | **Bouton ou lien sans nom** 📖 🔧 | Chercher les `<button>` et `<a>` qui ne contiennent qu'une icône (`<svg>`, `<i class=…>`, `<img>`) sans texte ni `aria-label` | `aria-label="Aide"` sur le bouton | 4.1.2 (A) |
| 10 | **Élément cliquable qui n'est pas un bouton** 📖 🔧 | Chercher `onclick` / `onClick` / `@click` sur `div`, `span`, `li`, `td`, `img` : inutilisable au clavier | Remplacer par un `<button>` ou un `<a href>` | 2.1.1 (A) |
| 11 | **Contour de focus supprimé** 📖 | Chercher `outline: none` ou `outline: 0` dans le CSS, sans style de remplacement sur `:focus` ou `:focus-visible` | Retirer la règle, ou ajouter un style `:focus-visible` visible | 2.4.7 (AA) |
| 12 | **Page sans langue ni titre** 📖 🔧 | `<html` sans `lang=` ; `<head>` sans `<title>` (dans le gabarit de base du projet) | `<html lang="fr">` et un `<title>` | 3.1.1 (A), 2.4.2 (A) |
| 13 | **Contraste insuffisant** 🧮 🔧 | Rapport de contraste d'au moins **4,5 pour 1** pour le texte, **3 pour 1** pour le grand texte. À la lecture, on ne peut le calculer que si les deux couleurs sont écrites en clair dans le CSS ; sinon il faut un outil | Foncer la couleur du texte | 1.4.3 (AA) |
| 14 | **Zone cliquable trop petite** 🧮 🔧 | Cible d'au moins **24 × 24 pixels CSS** (nouveau dans WCAG 2.2). Demande un navigateur pour mesurer | Agrandir la zone (`min-width`, `min-height`, `padding`) | 2.5.8 (AA) |

Tous les niveaux et seuils viennent du texte de WCAG 2.2.

### 3. Les outils en ligne de commande

| Outil | Version testée | Licence | Navigateur requis | Ce qu'il fait | Commande |
|---|---|---|---|---|---|
| **axe-core** | 4.14.1 | MPL-2.0 | oui | Le moteur de règles. Marque « à revoir » ce dont il n'est pas sûr | `axe <url> --tags wcag2a,wcag2aa,wcag22aa --exit` avec `@axe-core/cli` (📄 non lancé, il demande un pilote de navigateur à installer) |
| **Lighthouse** | 12.8.2 | Apache-2.0 | oui (Chrome installé) | Une note sur 100 et la liste des contrôles en échec. S'appuie sur axe-core (dépendance de son `package.json`) | `lighthouse <url> --only-categories=accessibility --output=json --output-path=./lh.json --quiet --chrome-flags="--headless"` |
| **Pa11y** | 10.0.0 | LGPL-3.0-only | oui | Deux moteurs au choix : HTML_CodeSniffer (par défaut) et axe. Sort avec le code 2 s'il trouve des erreurs | `pa11y --runner htmlcs --runner axe --standard WCAG2AA --reporter json <url>` |
| **html-validate** | 10.9.0 | MIT | **non** | Lit le fichier HTML sans le charger | `html-validate fichier.html` |
| **eslint-plugin-jsx-a11y** | 6.10.2 | MIT | **non** | Lit le JSX (React). Son README précise qu'il ne voit que le code statique et conseille de le compléter par axe | `eslint src` avec la configuration `recommended` |
| **eslint-plugin-i18next** | 6.1.5 | ISC | **non** | Règle `no-literal-string` : signale les textes en dur dans le JSX | `eslint src` |
| **eslint-plugin-vuejs-accessibility** | 2.6.3 (📄 non lancé) | MIT | non | Même rôle pour Vue | `eslint src` |

Trois pièges d'utilisation, vus pendant le test :

- **axe ne lance pas les règles WCAG 2.2 par défaut.** Sans l'étiquette `wcag22aa`, il ne signale pas la zone cliquable trop petite. Avec, il la signale.
- **La note Lighthouse n'est pas un verdict.** C'est une moyenne pondérée de contrôles « réussi ou échoué », et les contrôles manuels ne comptent pas *(source : page de calcul de Lighthouse)*. Ma page piégée obtient **62 sur 100** alors que son formulaire est inutilisable en cas d'erreur.
- **Les outils à navigateur testent la page telle qu'elle s'affiche au chargement.** Ils ne remplissent pas le formulaire et ne voient donc pas l'écran d'erreur.

### 4. Gravité et faux positifs (échelle T-01)

- **Majeure** : l'utilisateur est bloqué ou trompé. Formulaire qui échoue sans message, champ obligatoire sans libellé, bouton sans nom, action impossible au clavier sur un parcours principal (inscription, paiement).
- **Mineure** : gêne sans blocage. Liste vide sans texte, contraste un peu faible sur un texte secondaire, zone cliquable trop petite, titre de page absent.
- **À ne pas signaler** :
  - `alt=""` sur une image décorative : c'est la bonne pratique, pas un oubli.
  - Un champ avec `aria-label` ou `aria-labelledby` et sans `<label>`.
  - `outline: none` suivi d'un style `:focus-visible` qui le remplace.
  - Les textes en dur dans un projet qui n'a qu'une langue et aucune bibliothèque de traduction.
  - Un chargement géré plus haut : composant parent, `Suspense`, page rendue côté serveur. Lire avant de conclure.
  - Une liste dont le cas vide est traité par le serveur, ou qui ne peut pas être vide.

## Ce que j'ai testé moi-même

**Le projet piégé**, écrit pour ce test : une page `index.html` avec son `app.js`, et le même écran en composant React. 16 défauts plantés, plus 2 pièges à faux positif (`alt=""` décoratif, champ avec `aria-label`). Page servie en local, Chrome 159 sans fenêtre, Node 22.15.0, le 2026-12-25.

| # | Défaut planté | axe-core 4.14.1 | Lighthouse 12.8.2 | Pa11y 10 (HTML_CodeSniffer) | html-validate 10.9.0 | Lecture (recette) |
|---|---|:-:|:-:|:-:|:-:|:-:|
| 1 | Image sans `alt` | ✅ | ✅ | ✅ | ✅ | ✅ |
| 2 | `<html>` sans `lang` | ✅ | ✅ | ✅ | ✅ | ✅ |
| 3 | Pas de `<title>` | ✅ | ✅ | ✅ | ✅ | ✅ |
| 4 | Bouton icône sans nom | ✅ | ✅ | ✅ | ✅ | ✅ |
| 5 | Liste déroulante sans libellé | ✅ | ✅ | ✅ | ❌ | ✅ |
| 6 | Contraste `#aaaaaa` sur blanc | ✅ | ✅ | ✅ | ❌ | 🧮 |
| 7 | Liens de 14 × 14 pixels | ✅ avec `wcag22aa` seulement | ✅ | ❌ | ❌ | ❌ |
| 8 | Champ e-mail avec `placeholder` seul | ❌ | ❌ | ✅ | ❌ | ✅ |
| 9 | `outline: none` sur le focus | ❌ | ❌ | ❌ | ❌ | ✅ |
| 10 | `<div onclick>` | ❌ | ❌ | ❌ | ❌ | ✅ |
| 11 | Erreur de saisie par bordure rouge seule | ❌ | ❌ | ❌ | ❌ | ✅ |
| 12 | Échec de l'API sans message (`catch` vide) | ❌ | ❌ | ❌ | ❌ | ✅ |
| 13 | Pas d'état de chargement | ❌ | ❌ | ❌ | ❌ | ✅ |
| 14 | Liste vide sans texte | ❌ | ❌ | ❌ | ❌ | ✅ |
| 15 | Message de succès sans `role="status"` | ❌ | ❌ | ❌ | ❌ | ✅ |
| 16 | Textes en dur | ❌ | ❌ | ❌ | ❌ | ✅ |
| | **Total** | **6** (7 avec `wcag22aa`) | **7** | **7** | **4** | **14** |

- **Outils à navigateur réunis** : 8 défauts sur 16 (les n° 1 à 8). **Aucun faux positif** sur les deux pièges.
- **Le champ e-mail avec `placeholder` seul** n'est signalé ni par axe ni par Lighthouse. Seul HTML_CodeSniffer le voit (code `H91.InputEmail.Name`). Deux moteurs valent mieux qu'un.
- **Lighthouse** : note 0,62 ; 7 contrôles en échec ; 10 contrôles laissés « manuels » (ordre de tabulation, pièges à focus, contrôles personnalisés…).
- **Pa11y** avec les deux moteurs : 14 lignes, dont 6 doublons entre les moteurs ; code de sortie 2.
- **axe-core** a été lancé par un script de 15 lignes (puppeteer-core 26.3.0 + Chrome installé), pas par `@axe-core/cli`.

**ESLint sur le composant React** (ESLint 9.39.5, configuration `recommended` de jsx-a11y + `i18next/no-literal-string`) : 8 signalements.

- Vus : image sans `alt` ; `<div onClick>` (2 règles : `click-events-have-key-events` et `no-static-element-interactions`) ; lien utilisé comme bouton (`anchor-is-valid`) ; 4 textes en dur.
- **Non vus** : le champ e-mail sans libellé (la règle `control-has-associated-label` existe mais n'est pas dans `recommended`) ; le texte en dur du `placeholder` et de l'`aria-label` (mode par défaut `jsx-text-only` : seul le texte entre balises est signalé ; le mode `jsx-only` vérifie aussi les attributs, d'après la doc de la règle, non lancé ici).
- Aucun faux positif sur `alt=""`.

**Les recettes de lecture**, lancées avec `grep` sur les trois fichiers :

- Image sans `alt` : 2 lignes trouvées (HTML et JSX), l'image décorative est bien ignorée.
- Champs et libellés : 3 champs, 0 `<label>`, 1 `aria-label`, 1 `placeholder`. Le compte suffit à lancer la lecture.
- `outline: none` : 1 ligne. `onclick` sur un `div` : 2 lignes.
- État de chargement : 2 `fetch` par fichier, 0 indicateur. Liste vide : 1 `.map(` par fichier, 0 test de longueur. Zone annoncée : 0 `role="status"` ou `aria-live`.
- Erreur par la couleur : 1 `classList.add("invalid")`, 0 `aria-invalid`, 0 `aria-describedby`.
- **Ce que `grep` ne conclut pas seul** : les recettes 1 à 5 donnent des **suspects**. Il faut lire le fichier pour confirmer. Le contraste (rapport de 2,3 pour 1 pour `#aaaaaa` sur blanc, calculé à la main avec la formule de WCAG) ne se lit que parce que les deux couleurs sont en clair. La taille de 14 pixels se lit dans le CSS ici, mais pas dans un vrai projet avec des classes utilitaires.

## Doutes et limites

- **Une seule petite page**, écrite pour le test. Les taux de détection mesurent les outils sur ces 16 défauts, pas sur un vrai projet, où il y aura plus de bruit et des composants de bibliothèque.
- **Rien n'a été testé avec un lecteur d'écran ni au clavier.** Les contrôles 5, 10 et 11 disent que le code est suspect ; seul un essai réel dit ce que vit l'utilisateur.
- **Passer ces 14 contrôles ne rend pas un site conforme à WCAG 2.2 AA.** DeepAudit ne doit jamais écrire « conforme » ou « accessible » : il liste ce qu'il a vérifié.
- **Versions** : le registre npm annonce Lighthouse 13.9.1 et html-validate 11.30.0, mais `npm install` a posé 12.8.2 et 10.9.0 sur ma machine (Node 22.15.0). Je n'ai pas cherché pourquoi. Les résultats valent pour les versions testées.
- **Le « 57 % » d'axe-core** vient de son éditeur (Deque). Je ne l'ai pas vérifié ; mon test donne 6 sur 16, mais ma page contient volontairement beaucoup de défauts hors de portée des outils.
- **Les contrôles 1, 3 et 4 n'ont pas de critère WCAG.** Ce sont des défauts d'usage, tirés du besoin `B-dr-spook-front-accessibilite`. Leur gravité se juge sur le parcours touché.
- **Les recettes par mots-clés dépendent des noms choisis** (`loading`, `invalid`…). Un projet qui nomme autrement ses états passera à travers : la lecture reste nécessaire.
- **Vue, Svelte, Angular et les gabarits serveur** (Blade, Twig, Django) n'ont pas été testés. Les recettes s'y transposent (`v-for`, `@click`, `{% for %}`), sans preuve ici.
- Les recherches documentaires ont été faites avec un assistant IA, puis vérifiées sur les pages citées.

## Droits

Reformulé, citations courtes seulement. WCAG 2.2 est un document du W3C. Le projet piégé et le script sont écrits pour ce lab et ne contiennent aucun code de client.
