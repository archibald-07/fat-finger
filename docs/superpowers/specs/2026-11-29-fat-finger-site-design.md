# Design court — publication Fat Finger V1 et site statique

## Intention

Rendre la V1 vérifiable et découvrable : repo GitHub public avec de vrais résultats de tests, site statique de présentation avec installation et lien vers le code, puis publication TikTok/Reddit.

## Objectifs

- Publier `archibald-07/fat-finger` au tag `v1.0.0`.
- Afficher de vrais résultats de tests (CI GitHub Actions), jamais un nombre inventé.
- Site d'une page : ce que fait le produit, les 4 règles, l'installation, le lien repo, l'avertissement « réduit le risque, ne garantit rien ».
- Commande d'installation honnête : `pip install git+https://github.com/archibald-07/fat-finger.git@v1.0.0`.

## Non-objectifs

- Publier sur PyPI (il faut un token PyPI distinct) : le paquet sera seulement prêt.
- Déployer sur Netlify tant qu'aucun token Netlify n'est fourni.
- Modifier le code de la V1 ou ajouter des fonctionnalités.

## Anti-objectifs

- Token GitHub écrit dans un fichier, un log, le journal SQLite ou git.
- Chiffre de tests codé en dur sans source vérifiable.
- Site qui laisse croire que la V1 peut passer sur compte réel.

## Contraintes

- Le token fourni est un PAT GitHub pour `archibald-07`.
- Repo public : l'utilisateur veut que d'autres puissent analyser le code.
- Tests réels locaux avant publication : `35 passed` au dernier run complet.
- V1 strictement testnet.

## Approaches

1. **Repo public + GitHub Pages + install GitHub** (retenue). Le token GitHub suffit pour pousser le code, activer GitHub Pages et fournir une CI. GitHub Pages est un hébergeur statique ; Netlify pourra être ajouté plus tard avec son propre token.
2. **Repo public + PyPI** : donne `pip install fat-finger`, mais nécessite un compte et un token PyPI. Reporté.
3. **Repo privé + site public** : écarté, le lien « analyser le code » serait inutile.

## Décisions de l'auteur (appel succinct)

- Hébergement : GitHub Pages maintenant, Netlify seulement si un token Netlify est fourni.
- CI : `pytest` sur push et tag, avec badge de statut dans le README et sur le site.
- Site : un seul fichier HTML statique avec CSS intégré, sans framework ni build.
- Visibilité du repo : publique.

## Ce qui reste à faire (plan ensuite)

1. Mettre à jour `README.md` avec la commande d'installation GitHub et le badge CI.
2. Ajouter `.github/workflows/tests.yml`.
3. Créer `site/index.html` avec les sections ci-dessus.
4. Pousser le repo sur GitHub avec le tag `v1.0.0`.
5. Activer GitHub Pages et vérifier l'URL en ligne.
6. Remettre le token à l'utilisateur pour publication TikTok/Reddit (aucune publication automatique sans connexion).
