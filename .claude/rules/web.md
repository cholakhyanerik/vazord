---
paths:
  - "deploy/**"
  - ".github/**"
---

# Hosting, stores and CI

## Cloudflare (rule 16)
- The site is the exported build (`--export dist/site --ads off`) as static assets of a Worker. The domain, DNS and later the
  leaderboard (D1) are there too.
- The Wrangler config is in `deploy/`; Wrangler is locked in `package-lock.json` and installed with `npm ci --ignore-scripts`.
- Secrets only through `wrangler secret`; a token never goes into a file or a command line.
- Files have no hash in their names: `index.html`, JavaScript and CSS are always revalidated, only fonts may be cached for long.
- Check today's limits and flags in Cloudflare's documentation before changing the config.

## Microsoft Store (rule 18)
- The owner's developer account exists. The way there is an installable web app packed as MSIX. No signing files in the repo.

## GitHub Actions (rule 11)
- One Ubuntu job, only when code, tests or tooling change, cancelled by a newer push, at most five minutes.
- The repository is public, so this job does not use up the shared minutes, but it could become private again: keep it small. No schedules, no matrix, no browser tests, no deploys from CI.
- Run the checks locally before a push, push once per task, look at the run once.
- Actions are pinned to a full commit SHA with the version in a comment; `permissions: contents: read`; no `pull_request_target`.
