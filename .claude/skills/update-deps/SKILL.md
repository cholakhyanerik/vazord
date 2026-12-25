---
name: update-deps
description: Update Python, uv, packages, the vendored three.js and GitHub Actions in Vazord, and adapt the code (rules 1 and 2). Use when the session report names something old or vulnerable, or when asked to update.
---

# Update dependencies

1. **uv.** It lives in the system Python: `"$(uv python find --system --no-project)" -m pip install --upgrade uv`. Then `uv_build` in `[build-system]`
   gets the range of the new uv (`>=X.Y.0,<X.(Y+1).0`).
2. **Python (rule 1).** System version against `.python-version`. A new minor version: change `.python-version` and `requires-python`, then
   `uv sync`. Only a new patch: `uv sync` is enough.
3. **Packages.** `uv lock --upgrade`, `uv sync`, then raise the lower bounds in `pyproject.toml` to what is locked now. Read the release notes of
   every major version, and of any Flask or ruff update.
4. **three.js.** The vendored file is an exact bundle of the npm package. In a temporary folder outside the repo:
   ```bash
   npm pack three@<version> && tar xzf three-<version>.tgz
   npx --yes esbuild@<latest> package/build/three.module.js --bundle --minify --format=esm --legal-comments=inline --outfile=three.min.js
   ```
   Copy `three.min.js` and the package's `LICENSE` (as `three.LICENSE.txt`) to `src/vazord/static/vendor/`. Read the migration guide for the
   versions in between. `stage.js` and `models.js` change shader chunks by text: check that every `replace()` still finds its place.
5. **GitHub Actions.** For each action in `.github/workflows/`:
   ```bash
   gh api repos/<owner>/<repo>/releases/latest --jq .tag_name
   gh api -H "Accept: application/vnd.github.sha" repos/<owner>/<repo>/commits/refs/tags/<tag>
   ```
   Pin that SHA with the full version in the comment.
6. **Studio.** `bpy` on PyPI: does it support the system Python now? If yes, move `studio/` to it (D-004 in `DECISIONS.md`).
7. **Security.** `uv audit --frozen --preview-features audit-command` finds nothing.
8. **Check.** Tests, ruff, and after a three.js update every map in a real browser. Then `finish-task` with `chore(deps): …`.
