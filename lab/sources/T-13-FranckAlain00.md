# Le format d'un bon rapport d'audit

- **Tâche** : T-13 | fait
- **Auteur** : FranckAlain00
- **Date** : 2026-12-17
- **Type** : rapports publics analysés + doc officielle
- **Référence** : pages consultées le 2026-12-17.
  - Rapports d'audit publics :
    - Trail of Bits, *cURL Security Assessment*, 20 décembre 2022 : https://raw.githubusercontent.com/trailofbits/publications/master/reviews/2022-12-curl-securityreview.pdf
    - Cure53, *Pentest-Report Forward Email Code, Nodemailer, Infra*, 08.2026, 41 pages : https://cure53.de/pentest-report_forward-email-2.pdf
  - Guides officiels :
    - OWASP, Web Security Testing Guide, structure d'un rapport : https://wstg.owasp.org/latest/18-Reporting/01-Reporting_Structure/
    - NIST SP 800-115, § 8.2 « Reporting » (PDF) : https://nvlpubs.nist.gov/nistpubs/Legacy/SP/nistspecialpublication800-115.pdf
    - Google, comment écrire un commentaire de revue : https://google.github.io/eng-practices/review/reviewer/comments.html
  - Outil :
    - SonarQube Server 2026.6, *quality gates* : https://docs.sonarsource.com/sonarqube-server/quality-standards-administration/managing-quality-gates/introduction-to-quality-gates

## Ce qu'il faut retenir

### 1. Trois modèles analysés

**Trail of Bits, audit de cURL**

| Ce qui marche | Ce qui gêne pour nous |
|---|---|
| Le résumé compte les anomalies par gravité **et** par catégorie | Le lecteur traverse présentation, mentions et sommaire avant le résumé (page 5) |
| Chaque fiche a la même forme : gravité, difficulté, type, identifiant, cible, description, scénario, recommandations | Trop long pour un projet de petite équipe |
| La recommandation sépare **court terme** (corriger) et **long terme** (éviter que ça revienne) | |
| Une section *Coverage Limitations* dit ce qui **n'a pas** été audité | |
| Une gravité « indéterminée » est assumée quand on ne sait pas | |

**Cure53, audit de Forward Email**

| Ce qui marche | Ce qui gêne pour nous |
|---|---|
| Le titre dit tout : identifiant, lieu, problème, gravité | Anomalies rangées dans l'ordre de **découverte**, pas par gravité : la 2ᵉ est « Low », la critique suivante est la 9ᵉ de la liste |
| Fichier, lignes et **commit exact** : le lien reste juste même si le code change | La conclusion, qui porte le jugement, arrive à la fin |
| Extrait du code fautif, puis preuve d'exploitation | |
| Une note de correction sous les anomalies, vérifiée par l'auditeur | |
| Vulnérabilités séparées des « points divers » | |

**SonarQube**

| Ce qui marche | Ce qui gêne pour nous |
|---|---|
| Une seule question en tête : le projet est-il prêt à sortir ? Réponse : réussi ou échoué | Un seuil dit **que** ça échoue, pas ce que ça change pour le client |

### 2. Ce que demandent les guides officiels

| Guide | Ce qu'il demande | Ce qu'on en garde |
|---|---|---|
| **OWASP WSTG** | Un résumé pour les dirigeants, sans jargon, centré sur l'effet pour l'entreprise ; puis un tableau des anomalies ; puis une fiche par anomalie avec identifiant, titre, impact, risque, description et correction | Le découpage « décider » puis « agir » |
| **OWASP WSTG** | **Masquer les données sensibles**, et fournir de quoi **reproduire** (commande, petit script) | Règles 9 et 10 ci-dessous ; la preuve exécutable de T-31 |
| **OWASP WSTG** | En cas de nouveau passage, rappeler les anomalies précédentes et leur état | Le rapport de suivi de T-29 |
| **NIST SP 800-115** | Un rapport a plusieurs publics, donc parfois plusieurs formats. Il sert aussi de **point de comparaison** pour mesurer les progrès | Une page lisible par tous, les détails ensuite |
| **Google** | Expliquer **pourquoi**, et indiquer la gravité pour distinguer l'obligatoire du détail | Le champ « Effet », et le tri par gravité |

### 3. Les règles pour DeepAudit

1. **Le verdict en première ligne**, pas en conclusion.
2. **Trier par gravité**, puis par confiance. Jamais par ordre de découverte.
3. **Titre = conséquence**, pas technique : « Le client est facturé sur l'ancienne puissance », pas « mauvaise lecture d'attribut ».
4. **Même forme pour chaque fiche** : titre, gravité, confiance, lieu, preuve, effet, correctif, identifiant.
5. **Figer le commit audité** en tête du rapport.
6. **Une cause = une fiche**, avec tous ses emplacements.
7. **Détail proportionnel** : fiche complète pour critique et majeure, une ligne pour mineure, liste groupée pour le nettoyage.
8. **Dire ce qui n'a pas été vérifié**, et pourquoi.
9. **Rester court et permettre de vérifier** : une page pour décider, les fiches pour agir, avec la commande qui reproduit le bug quand elle existe.
10. **Ne jamais recopier un secret** trouvé : donner son emplacement et le masquer.

### 4. Le modèle

```markdown
# Audit DeepAudit : <projet>

**Verdict : <LIVRABLE | LIVRABLE AVEC RÉSERVES | PAS LIVRABLE>**
<Une phrase : pourquoi.>

Commit `<hash>` · <date> · <n> critiques, <n> majeures, <n> mineures, <n> nettoyages

## Les 3 priorités
1. <Action> (<identifiant>)
2. …
3. …

## Anomalies critiques et majeures

### <ID> · <La conséquence en une phrase>
- **Gravité** : … · **Confiance** : prouvé | probable | à vérifier · **Famille** : …
- **Où** : `fichier:ligne`
- **Preuve** : <code cité, ou valeur attendue / valeur obtenue>
- **Effet** : <ce que vit l'utilisateur ou l'entreprise>
- **Correctif minimal** : <le plus petit changement>
- **Pour éviter que ça revienne** : <test ou règle, facultatif>

## Anomalies mineures
| ID | Problème | Où | Correctif |

## Nettoyage
<Liste groupée.>

## Couverture
- **Lu** : <n> fichiers sur <n>
- **Exécuté** : <commandes lancées, ou « rien »>
- **Non vérifié** : <quoi, et pourquoi>
```

### 5. Exemple rempli

Sur `cas/Adama_traore-puissance-souscrite`. Les valeurs viennent de l'essai de T-31 et de la lecture du code.

> # Audit DeepAudit : energie-facturation-mini
>
> **Verdict : PAS LIVRABLE**
> Les factures sont fausses dès qu'un client change de puissance, de remise ou de tarif.
>
> 3 critiques, 1 majeure, 0 mineure, 0 nettoyage
>
> ## Les 3 priorités
> 1. Facturer la puissance actuelle (DA-01)
> 2. Respecter une remise à 0 (DA-02)
> 3. Vider le cache des tarifs quand un tarif change (DA-03)
>
> ## Anomalies critiques et majeures
>
> ### DA-01 · Le client est facturé sur son ancienne puissance
> - **Gravité** : critique · **Confiance** : prouvé · **Famille** : logique métier
> - **Où** : `src/services/billingService.js:13`
> - **Preuve** : passage de 6 à 9 kVA. Attendu 153,90 € TTC, obtenu 102,60 €. La facture lit `contract.initialPowerKva`, figée à la création ; la mise à jour écrit `sub.powerKva`.
> - **Effet** : 51,30 € perdus par mois pour ce client, sans aucune erreur affichée.
> - **Correctif minimal** : lire la puissance de l'abonnement (1 ligne).
> - **Pour éviter que ça revienne** : un test qui change la puissance puis facture.
>
> ### DA-02 · Une remise supprimée continue de s'appliquer
> - **Gravité** : critique · **Confiance** : probable · **Famille** : logique métier
> - **Où** : `src/services/billingService.js:14`
> - **Preuve** : `contract.discountRate || DEFAULT_DISCOUNT_RATE` remplace 0 par 5 %.
> - **Effet** : 5 % de remise accordés à tort.
> - **Correctif minimal** : remplacer `||` par `??`.
>
> ### DA-03 · Un nouveau tarif n'est pas pris en compte
> - **Gravité** : critique · **Confiance** : probable · **Famille** : logique métier
> - **Où** : `src/services/tariffService.js`, `updatePlanTariff`
> - **Preuve** : le cache `tariffCache` est rempli à la lecture et jamais vidé à la mise à jour.
> - **Effet** : ancien prix facturé jusqu'au redémarrage.
> - **Correctif minimal** : `tariffCache.delete(planCode)` après la mise à jour.
>
> ### DA-04 · L'historique renvoie la première puissance, pas la dernière
> - **Gravité** : majeure · **Confiance** : probable · **Famille** : logique métier
> - **Où** : `src/services/billingService.js`, `getEffectivePowerFromHistory`
> - **Preuve** : la fonction renvoie `entries[0]`, alors que les changements sont ajoutés à la fin.
> - **Effet** : puissance périmée pour tout écran ou calcul qui l'utilise.
> - **Correctif minimal** : prendre l'entrée la plus récente.
>
> ## Couverture
> - **Exécuté** : les 3 tests du projet (tous verts) et la preuve de DA-01, en conteneur sans réseau.
> - **Non vérifié** : DA-02, DA-03 et DA-04 sont lues, pas exécutées.

## Ce que j'ai testé moi-même

- Les deux PDF ont été téléchargés et lus en texte : structure, résumé, une partie des fiches, couverture, correction et conclusion. Je n'ai pas lu chaque fiche en entier.
- Le modèle a été rempli une fois, ci-dessus. Il n'a pas encore été montré à quelqu'un qui découvre le projet.

## Doutes et limites

- Les guides OWASP et NIST cités visent eux aussi la sécurité. Seul celui de Google porte sur la qualité du code en général.
- Les deux rapports sont des audits de **sécurité** écrits par des humains. Je n'ai pas trouvé, ni beaucoup cherché, de rapport public centré sur la logique métier.
- L'exemple reprend un cas dont les anomalies étaient déjà connues.
- À trancher par le porteur : identifiant lisible (`DA-01`) dans le rapport, avec l'empreinte de T-29 en plus pour le suivi.
- Les recherches documentaires et les essais ont été faits avec un assistant IA et résumés. Les citations doivent être relues sur la page avant toute reprise mot pour mot.

## Droits

Structure analysée et reformulée. Le rapport Trail of Bits interdit la reproduction sans accord : aucun passage n'en est copié.
