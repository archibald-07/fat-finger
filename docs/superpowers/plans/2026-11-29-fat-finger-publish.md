# Fat Finger Publication Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Publier Fat Finger V1 sur GitHub avec une CI affichant de vrais résultats de tests, et mettre en ligne un site statique d'une page avec installation et lien vers le repo.

**Architecture:** Le repo public contient le code, un workflow GitHub Actions qui exécute pytest à chaque push/tag, et un dossier `site/` servi par GitHub Pages. Le site est un HTML unique sans build. Le token GitHub est utilisé uniquement en variable d'environnement pour les appels API et le push ; il n'est jamais écrit dans un fichier du repo.

**Tech Stack:** GitHub REST API, GitHub Actions, GitHub Pages, HTML/CSS statique, pytest.

**Spec:** `docs/superpowers/specs/2026-11-29-fat-finger-site-design.md`

## Global Constraints

- Token PAT GitHub pour `archibald-07`, utilisé comme `$GH_TOKEN` en environnement uniquement.
- Aucun token, clé d'exchange ou secret dans git, les logs, le journal SQLite ou le site.
- V1 strictement testnet ; le site porte la mention « réduit le risque, ne garantit rien ».
- Commande d'installation affichée : `pip install git+https://github.com/archibald-07/fat-finger.git@v1.0.0`.
- Résultats de tests réels uniquement : badge GitHub Actions, aucun chiffre codé en dur sans source.
- Repo public, tag `v1.0.0` poussé.
- Hébergement statique : GitHub Pages via `/site` sur `main`. Netlify plus tard si token fourni.

## Review Focus

1. Token exposé dans un fichier ou l'historique git → vérifier `git log -p` et `git status` avant fin ; aucun `github_pat_` ne doit apparaître.
2. Commande d'installation fausse → test `test_readme_install_command` épingle la commande exacte.
3. Site qui laisse croire à un compte réel → test `test_site_warns_testnet_only` épingle l'avertissement.
4. CI qui n'exécute pas les vrais tests → test `test_ci_runs_pytest` épingle la commande `pytest` dans le workflow ; le statut réel est vérifié via l'API après push.
5. Lien repo mort ou mauvais tag → test `test_site_links_repo_tag` épingle l'URL `tree/v1.0.0`.

---

## File Structure

```text
Projets/fat-finger/
├── README.md                         # modifié : badge CI + commande GitHub
├── .github/workflows/tests.yml       # créé : vrai pytest sur push/tag
├── site/index.html                   # créé : page statique unique
├── docs/superpowers/specs/...        # déjà écrit
└── tests/
    ├── test_docs.py                  # créé : README, badge, commande
    ├── test_release.py               # créé : workflow CI
    └── test_site.py                  # créé : contenu du site
```

---

### Task 1 — README vérifiable

**Files:**
- Modify: `README.md`
- Test: `tests/test_docs.py`

**Interfaces:**
- Consumes: tag `v1.0.0`, owner `archibald-07`, repo `fat-finger`.
- Produces: `README.md` contenant le badge CI et la commande d'installation exacte.

- [ ] **Step 1: Write the failing test**

```python
def test_readme_install_command():
    text = Path("README.md").read_text(encoding="utf-8")
    assert "pip install git+https://github.com/archibald-07/fat-finger.git@v1.0.0" in text


def test_readme_has_ci_badge():
    text = Path("README.md").read_text(encoding="utf-8")
    assert "actions/workflows/tests.yml/badge.svg" in text
```

- [ ] **Step 2: Run test to verify it fails**

Run: `.venv/bin/python -m pytest tests/test_docs.py -v`
Expected: FAIL avec `AssertionError`.

- [ ] **Step 3: Update `README.md`**

Remplacer le bloc Installation par la commande GitHub ci-dessus ; ajouter en tête le badge Actions pointant vers `https://github.com/archibald-07/fat-finger/actions/workflows/tests.yml/badge.svg`. Conserver l'avertissement testnet.

- [ ] **Step 4: Run test to verify it passes**

Run: `.venv/bin/python -m pytest tests/test_docs.py -v`
Expected: 2 passed.

- [ ] **Step 5: Commit**

`git add README.md tests/test_docs.py && git commit -m "docs: verified install command and CI badge"`

### Task 2 — CI avec vrais tests

**Files:**
- Create: `.github/workflows/tests.yml`
- Test: `tests/test_release.py`

**Interfaces:**
- Consumes: `pyproject.toml` avec extras `test`, `dashboard`, `exchange`.
- Produces: workflow `tests.yml` exécutant `.venv/bin/python -m pytest -v` sur push et tag.

- [ ] **Step 1: Write the failing test**

```python
def test_ci_runs_pytest():
    text = Path(".github/workflows/tests.yml").read_text(encoding="utf-8")
    assert "python -m pytest -v" in text
    assert "on:" in text and "push:" in text
```

- [ ] **Step 2: Run test to verify it fails**

Run: `.venv/bin/python -m pytest tests/test_release.py -v`
Expected: FAIL avec `FileNotFoundError`.

- [ ] **Step 3: Create the workflow**

Python 3.12 via `actions/setup-python@v5`, `pip install -e ".[test,dashboard,exchange]"`, puis `python -m pytest -v`. Déclencheurs : `push` sur `main` et sur les tags `v*`.

- [ ] **Step 4: Run test to verify it passes**

Run: `.venv/bin/python -m pytest tests/test_release.py -v`
Expected: 1 passed.

- [ ] **Step 5: Commit**

`git add .github/workflows/tests.yml tests/test_release.py && git commit -m "ci: run real pytest suite on push and tags"`

### Task 3 — Site statique

**Files:**
- Create: `site/index.html`
- Test: `tests/test_site.py`

**Interfaces:**
- Consumes: règles et commandes du README.
- Produces: page unique avec installation, 4 règles, lien repo tagué, avertissement.

- [ ] **Step 1: Write the failing tests**

```python
def test_site_links_repo_tag():
    text = Path("site/index.html").read_text(encoding="utf-8")
    assert "github.com/archibald-07/fat-finger/tree/v1.0.0" in text


def test_site_warns_testnet_only():
    text = Path("site/index.html").read_text(encoding="utf-8")
    assert "réduit le risque, ne garantit rien" in text
    assert "testnet" in text.lower()


def test_site_shows_install_command():
    text = Path("site/index.html").read_text(encoding="utf-8")
    assert "pip install git+https://github.com/archibald-07/fat-finger.git@v1.0.0" in text
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `.venv/bin/python -m pytest tests/test_site.py -v`
Expected: FAIL avec `FileNotFoundError`.

- [ ] **Step 3: Create `site/index.html`**

HTML unique avec CSS intégré, sans framework. Sections : titre, ce que fait V1, tableau des 4 règles, commande d'installation, lien repo `tree/v1.0.0`, avertissement exact. Aucun script, aucune clé, aucun token.

- [ ] **Step 4: Run tests to verify they pass**

Run: `.venv/bin/python -m pytest tests/test_site.py -v`
Expected: 3 passed.

- [ ] **Step 5: Commit**

`git add site/index.html tests/test_site.py && git commit -m "feat: static presentation site"`

### Task 4 — Push GitHub et tag

**Files:** aucun fichier source ; opérations réseau.

**Interfaces:**
- Consumes: `$GH_TOKEN`, remote local sans secret.
- Produces: repo public `archibald-07/fat-finger`, tag `v1.0.0` distant.

- [ ] **Step 1: Créer le repo via API**

`curl -fsS -X POST -H "Authorization: Bearer $GH_TOKEN" -H "Accept: application/vnd.github+json" https://api.github.com/user/repos -d '{"name":"fat-finger","private":false,"description":"Garde-fou local pour ordres de trading — V1"}'`
Expected: JSON avec `"full_name": "archibald-07/fat-finger"`.

- [ ] **Step 2: Configurer un remote sans secret puis pousser**

`git remote add origin https://github.com/archibald-07/fat-finger.git`
`git -c http.extraHeader="Authorization: Bearer $GH_TOKEN" push origin main --tags`
Expected: `main` et `v1.0.0` créés sur GitHub. Le token n'est jamais écrit dans `.git/config`.

- [ ] **Step 3: Vérifier via API**

`curl -fsS -H "Authorization: Bearer $GH_TOKEN" https://api.github.com/repos/archibald-07/fat-finger/git/refs/tags/v1.0.0`
Expected: JSON avec `ref: refs/tags/v1.0.0`.

- [ ] **Step 4: Vérifier l'absence de secret dans git**

`.venv/bin/python -m pytest -q && git log -p | grep -c github_pat_ || true`
Expected: tests verts, `0` occurrence du token.

### Task 5 — Pages en ligne et statut CI réel

**Files:** aucun fichier source ; opérations réseau.

**Interfaces:**
- Consumes: repo public avec `site/index.html` sur `main`.
- Produces: URL Pages publique et statut réel du dernier run Actions.

- [ ] **Step 1: Activer GitHub Pages**

`curl -fsS -X PUT -H "Authorization: Bearer $GH_TOKEN" -H "Accept: application/vnd.github+json" https://api.github.com/repos/archibald-07/fat-finger/pages -d '{"source":{"branch":"main","path":"/site"}}'`
Expected: JSON avec `status: built` ou `building`.

- [ ] **Step 2: Récupérer l'URL et vérifier le contenu**

`curl -fsS https://api.github.com/repos/archibald-07/fat-finger/pages | python3 -c 'import json,sys; print(json.load(sys.stdin)["html_url"])'`
Puis `curl -fsSL <url> | grep -F "pip install git+https://github.com/archibald-07/fat-finger.git@v1.0.0"`
Expected: HTTP 200 et commande présente.

- [ ] **Step 3: Vérifier le vrai résultat CI**

`curl -fsS -H "Authorization: Bearer $GH_TOKEN" "https://api.github.com/repos/archibald-07/fat-finger/actions/runs?per_page=1" | python3 -c 'import json,sys; r=json.load(sys.stdin)["workflow_runs"][0]; print(r["name"], r["status"], r["conclusion"])'`
Expected: `success`. Si `failure`, lire les logs via l'API et corriger avant de terminer.

- [ ] **Step 4: Nettoyage**

`unset GH_TOKEN` ; rappeler à l'utilisateur de révoquer le PAT après vérification.

---

## Self-Review (fait)

- Chaque section du design a une tâche : repo public (tâche 4), CI réelle (2), site (3), Pages (5), commande propre (1), PyPI reporté (contrainte).
- Les 5 cas de Review Focus ont chacun un test ou une vérification API dans la tâche propriétaire.
- Aucun résultat de test inventé : le badge et l'API Actions sont les seules sources.
- Le token n'apparaît dans aucun fichier : il est fourni par `$GH_TOKEN` et envoyé uniquement via en-tête HTTP.
- Aucune dépendance ajoutée au code V1 ; seulement des fichiers de release et de site.
