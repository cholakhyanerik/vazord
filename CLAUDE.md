# CLAUDE.md: Vazord

Instructions for Claude Code. This file loads into every session, so it holds only the owner's rules, the
architecture and pointers (rule 17). The details are in `.claude/rules/*.md` and load with the files they describe.

## The project

**Vazord** (Վազորդ, "runner") is a 3D endless runner through Yerevan that plays in the browser, on a computer and on
a phone: three lanes, jumps, slides, dram coins and Mount Ararat on the horizon.

- **Goal:** release on Yandex Games first (players and ads are already there), then on our own site, vazord.com.
- **Income:** rewarded ads only, and only when the player taps the button.
- **Content:** 6 maps, 3 characters with visible upgrades, daily gift, daily goals, Armenian word of the day.
- **Stack:** Python 3.15 · Flask + waitress · SQLite · plain ES modules + three.js (vendored, no build step) ·
  uv · pytest · ruff.
- **Repo:** `github.com/cholakhyanerik/vazord`, public, branch `main`. The road to 1.0 is in [TASKS.md](TASKS.md).

## Architecture

Python describes the game, the browser plays it. `app.game_content()` packs all content into one JSON inside the
page; the JavaScript never hard-codes characters, maps, prices or texts.

```
src/vazord/
  __init__.py      command line: server, --export, --yandex, --ads, --debug
  app.py           Flask app, game_content(), /api/scores
  export.py        the serverless build: a folder for any host, or the Yandex Games archive
  scores.py        leaderboard in SQLite, one per map; refuses impossible runs
  rules.py         balance: speed, jump, gaps, bonus times
  characters/      one file = one character (CHARACTER); _gear.py and _snake.py are helpers, not characters
  places/          one file = one part of Yerevan (PLACE); maps.py joins places into maps
  patterns.py      obstacle patterns; an impassable one fails at start
  obstacles.py · garage.py · progress.py · light.py · model.py · texts.py (hy, ru, en)
  templates/index.html   the only page
  static/js/       main.js ties it together · runner.js physics · track.js road · city.js + scenery.js street ·
                   stage.js camera and light · progress.js + store.js progress and cloud · platform.js · ads.js
  static/city/     finished buildings, trees, cars and skies, made in studio/
studio/            Blender workshop that draws the city; the game does not need it; its own Python 3.13
store/             texts of the store card, field by field, ready to paste
tests/             pytest: content, server and builds, hooks, repository rules
.claude/           agents/, skills/, hooks/, rules/, settings.json
```

## Commands

```bash
uv sync                          # install exactly what uv.lock says
uv run vazord                    # the game on http://localhost:8000, and on the phone over Wi-Fi
uv run vazord --debug            # restart on every change
uv run vazord --yandex           # dist/vazord-yandex.zip for Yandex Games
uv run vazord --export dist/site --ads off   # the site without a server
uv run pytest                    # all tests, a few seconds
uv run ruff format . && uv run ruff check .
uv run --no-project python .claude/skills/cleanup/cleanup.py   # remove junk
```

## The owner's rules (always follow)

1. **The language version matches the system.** `.python-version` and `requires-python` follow the system Python;
   when it is updated, update the project (`update-deps`). `studio/` stays on the version Blender ships for.
   *Why:* one interpreter to maintain, always with the newest features and fixes.
2. **Dependencies first.** Before the work, check every dependency, update what is old and adapt the code
   (`update-deps`; the SessionStart hook reports it). *Why:* small updates are cheap, late ones break things.
3. **Always write optimised code.** Reuse objects through pools, create nothing in the frame loop, add no dependency
   the platform already covers. *Why:* the game must run smoothly on a cheap phone.
4. **New code never breaks old code.** What worked keeps working: saved progress, prices already paid, the command
   line, the score API. Tests stay green (the Stop hook runs them). *Why:* players lose trust with their progress.
5. **[TASKS.md](TASKS.md) is the board,** in Jira/Trello style, with cards as small as possible. Every session:
   update and improve cards, delete finished ones. *Why:* any session can pick up where the last one stopped.
6. **Bugs are fixed in the session that finds them,** never filed. New features and improvements go to TASKS.md,
   which is always current. *Why:* filed bugs pile up and reach players.
7. **After every task:** changelog, version, README, and a better CLAUDE.md or rules file. Always in **English**
   (`finish-task`). *Why:* the documents stay as current as the code.
8. **Commit and push after every task, without asking** (`gh` is signed in). Never force-push.
   *Why:* finished work is never lost.
9. **Security is a top priority.** The repo is public and its history stays visible: no secrets, private details, income
   figures or partner names in files, cards and commits (the guard hook scans every commit for secrets and details);
   everything from a browser is untrusted; no player data leaves the game beyond what the player sends.
   *Why:* anyone on the internet can open the game.
10. **Clean up after the push:** temporary files, caches, scratch (`cleanup`). *Why:* junk ends up in builds.
11. **Save GitHub Actions minutes.** One short job, path filters, checks run locally first.
    *Why:* the owner's many repositories share one free limit.
12. **Work on your own.** Rely on yourself, ask no one, wait for no answer, never hand work to the owner. If
    something is unclear, choose the most sensible option, write it and the reason in [DECISIONS.md](DECISIONS.md)
    and go on. Only what needs the owner in person (signing in to their account, paying, accepting a contract) is
    an `owner` card, prepared up to that last step. *Why:* the work moves without waiting.
13. **Use the project's subagents, skills and hooks** (below). Subagents run on the session's model and effort:
    `model: inherit`, no `effort` field. *Why:* one level of quality, chosen by the owner.
14. **Three languages by default: Armenian (AM, code `hy`), Russian (`ru`), English (`en`)** for everything a player
    sees. *Why:* these are the languages of the players.
15. **Follow the project's design,** and improve the UI and UX where possible. *Why:* one recognisable look: the
    colours of Yerevan's stone, pomegranate and gold.
16. **Web means Cloudflare:** hosting, domain, DNS and storage. *Why:* the owner runs every web project there.
17. **CLAUDE.md stays short:** about 200 lines, 400 at most. *Why:* it loads in full every time; a long file eats
    the context and its rules are followed worse.
    - Here: these rules with the same numbers, the architecture, pointers. No history: that is CHANGELOG and git.
    - Features, pitfalls and rules of one folder go to `.claude/rules/*.md`. `paths:` in the frontmatter is
      required, or the file loads in every session. No `@import`: it saves nothing.
    - The README is short lists too. `tests/test_repo_rules.py` checks all of this.
18. **Microsoft Store:** the owner already has a developer account with a published app, so Vazord can go there
    without a new registration. *Why:* one more channel with almost no extra cost.
19. **Follow the best practices of the language:** modern Python 3.15 and modern JavaScript, typed and simple.
    *Why:* code that is easy to read is easy to change.

## How a task runs

1. `start-task`: read the session report, take the top card of To Do, move it to In Progress.
2. Do it by the matching rules files, with tests. `add-content` helps with characters, places and maps.
3. `finish-task`: checks → `code-reviewer` (and `security-auditor`, `translator` when they apply) → TASKS → version →
   CHANGELOG → README → rules → commit → push → `cleanup` → short report.

## Where the details are

| Rules file (`.claude/rules/`) | Loads with | What is in it |
| --- | --- | --- |
| `python.md` | `**/*.py`, `pyproject.toml` | style, versions, uv |
| `content.md` | characters, places, maps, patterns, prices | contracts and limits of the game content |
| `frontend.md` | `static/js`, CSS, the template | render loop, world bend, design tokens, screens |
| `platforms.md` | `platform.js`, `ads.js`, `store.js`, `export.py`, `store/**` | Yandex Games, ads, cloud saves, store card |
| `server.md` | `app.py`, `scores.py` | API, validation, database |
| `i18n.md` | `texts.py` and every file with names | three languages, typography |
| `studio.md` | `studio/**` | Blender, light, file formats |
| `tests.md` | `tests/**` | what is covered and how |
| `web.md` | `deploy/**`, CI | Cloudflare, Microsoft Store, GitHub Actions |
| `docs.md` | the documents, `.claude/**` | formats of the board, changelog, rules, agents |

## Claude Code tooling (`.claude/`)

| Kind | Name | Use |
| --- | --- | --- |
| agent | `code-reviewer` | read-only review before a commit |
| agent | `security-auditor` | read-only audit of the server, builds, saves, CI |
| agent | `translator` | texts in hy, ru, en |
| agent | `test-engineer` | writes tests and finds gaps |
| skill | `start-task`, `finish-task` | the path of a task |
| skill | `update-deps` | rules 1 and 2 |
| skill | `add-content` | a new character, place or map |
| skill | `release` | builds for Yandex Games and the site |
| skill | `cleanup` | rule 10 |
| hook | `session_start.py` | Python, dependencies, audit, CI, board |
| hook | `guard.py` | stops force pushes, `--no-verify`, secrets and private details in commits |
| hook | `post_edit.py` | ruff, JavaScript syntax, limits of CLAUDE.md and rules |
| hook | `stop_check.py` | tests and lint before a turn ends; reminds about unshipped work |
