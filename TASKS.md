# TASKS

The board of **Vazord**, kept like Jira or Trello and updated in every session ([CLAUDE.md](CLAUDE.md), rule 5).

- The order of **To Do** is the priority order. A finished card is deleted; its history is in [CHANGELOG.md](CHANGELOG.md).
- Card: `### VZ-<id> · <title>`, then `type · priority · size · epic · depends on`, then what "done" means.
- Types: `feature` `ux` `test` `perf` `security` `docs` `ops` `research` `chore`. Priority: `P1` needed for 1.0, `P2` good
  to have in 1.0, `P3` later. Size: `XS` up to 30 minutes, `S` up to 2 hours. Bigger cards are split.
- `owner`: the last step needs the owner in person (their account, a payment, a contract). Everything else is prepared.
- Bugs are not filed: they are fixed in the session that finds them (rule 6).

**Next free ID:** VZ-50

## Milestone 1.0: Vazord is out

Definition of done:

- the game is published on Yandex Games with rewarded ads and cloud saves;
- vazord.com serves the same game from Cloudflare, without the ad placeholder;
- the texts and the store card are in Armenian, Russian and English;
- physics, progress and saves are covered by tests, and every map passes a browser test;
- a mid-range phone holds a smooth run on every map.

Epics: `QA` · `SEC` · `YANDEX` · `SITE` · `PERF` · `LAUNCH` · `GROWTH`

---

## In Progress

_Nothing in progress._

---

## To Do

### VZ-15 · Draft with the archive on Yandex Games
`ops` · `P1` · `XS` · YANDEX · `owner` (sign-in) · depends on: —
- [ ] the draft has a name and the archive from `release`, the automatic check of the build says "Готово", the game opens from the draft

### VZ-16 · Test the draft with the debug panel
`test` · `P1` · `S` · YANDEX · depends on: VZ-15
- [ ] opened with `debug-mode=16` in the address: `IT` (loader), Game Ready and 文 (language) are green
- [ ] language (ru, hy, en), pause and silence on request, all three ad places, progress after a reload
- [ ] signing in to an account in the middle of the game keeps both the progress of the guest and of the account
- [ ] an open tab sees what was earned in another browser: the documentation does not say whether `getData()` keeps a copy

### VZ-10 · Texts of the Yandex Games card
`docs` · `P1` · `S` · YANDEX · depends on: —
- [ ] for every language: name (up to 50 characters, unique in the catalogue), description and "How to play" (100 to 1000 each), short
      description (up to 70), text for search engines (50 to 160)
- [ ] platforms, orientation, age rating 6+ (D-013), up to two categories, languages, up to 20 tags, keywords (lower case, up to 100
      characters in all)
- [ ] the name is the same as `title` in `texts.py`, in every field; no other brand is mentioned; no text is repeated in two fields

### VZ-11 · Icon for the store card
`ux` · `P1` · `S` · YANDEX · depends on: —
- [ ] original art (a screenshot is not accepted) 512×512 PNG; readable at the smallest size
- [ ] no frame, no rounded corners; a name on it, if any, is in the language of the card and complete

### VZ-12 · Cover for the store card
`ux` · `P1` · `S` · YANDEX · depends on: VZ-11
- [ ] original art 800×470 PNG, in the same style as the icon

### VZ-6 · Browser test of all six maps
`test` · `P1` · `S` · QA · depends on: —
- [ ] headless Edge or Chrome opens `#debug`, loads each map and runs 30 seconds with `advance()`; no console errors
- [ ] local only, called from `release`: it is too long for Actions (rule 11)

### VZ-13 · Screenshots made by a script
`chore` · `P1` · `S` · YANDEX · depends on: VZ-6
- [ ] one command makes desktop (16:9) and phone (9:16) screenshots of every map in hy, ru and en; 1280 to 2560 px on the long side, at
      least two of each kind for the card
- [ ] real running fills at least 70% of every picture, in the language of the card

### VZ-46 · Video of the game for the store card
`ux` · `P1` · `S` · YANDEX · depends on: VZ-13
- [ ] required by the console: MP4, 16:9, at least 400 px high, up to 28 seconds and 100 MB; made by a script from a real run
- [ ] real running takes at least 70% of its time

### VZ-47 · Fill in the store card
`ops` · `P1` · `XS` · YANDEX · `owner` (sign-in) · depends on: VZ-10, VZ-11, VZ-12, VZ-13, VZ-15, VZ-46
- [ ] every required field is filled in; the question about AI is answered truthfully; "publish by myself after moderation" is ticked

### VZ-48 · Shop signs without wine
`chore` · `P1` · `S` · YANDEX · depends on: —
- [ ] «ԳԻՆԻ» and «ԳԻՆԵՏՈՒՆ» in `studio/city.py` become shops without alcohol: a 6+ game may not mention it (2.7)
- [ ] baked again for day, dusk and night, as far as the maps need them: `tuff_b`, `tuff_d`, `mash_b`, `mash_d`, `north_b`, `north_c`

### VZ-3 · Test purchases and upgrades
`test` · `P1` · `XS` · QA · depends on: —
- [ ] nothing is bought twice or without enough drams; prices follow the level; `perks()` matches `garage.py`

### VZ-4 · Test the running physics
`test` · `P1` · `S` · QA · depends on: —
- [ ] time in the air is the same at every jump level; the base jump clears every `low` obstacle; a slide passes every `high` one
- [ ] a side hit is forgiven once per recovery time; lavash and a spare life each take one hit

### VZ-5 · Prove that every pattern can be run at top speed
`test` · `P1` · `S` · QA · depends on: VZ-4
- [ ] a bot without upgrades passes every route of every pattern at `speedMax` on the fastest map
- [ ] a pattern that is too tight is fixed in the same session

### VZ-7 · Security headers for the Flask site
`security` · `P1` · `S` · SEC · depends on: VZ-6
- [ ] `Content-Security-Policy` without inline scripts, `X-Content-Type-Options`, `Referrer-Policy`, no framing
- [ ] the inline `style` of the icon sheet moves to `style.css`; the browser test still passes

### VZ-8 · Limit how often a score can be sent
`security` · `P1` · `S` · SEC · depends on: —
- [ ] too many posts from one address get 429; honest play never reaches the limit
- [ ] the table keeps a bounded number of runs per map, so the database cannot be flooded

### VZ-41 · Contract with Yandex Games
`ops` · `P1` · `XS` · YANDEX · `owner` (contract and bank details) · depends on: —
- [x] payout details are sent in the partner interface of the Yandex Advertising Network
- [ ] the offer is accepted before the trial period of two months ends: after it ads stop until it is

### VZ-17 · Play the draft on a real phone
`test` · `P1` · `XS` · YANDEX · `owner` (their phone) · depends on: VZ-16
- [ ] an emulated mid-range phone is clean first; then smoothness, sound and swipes are confirmed on the phone

### VZ-18 · Turn on monetisation
`ops` · `P1` · `XS` · YANDEX · depends on: VZ-15, VZ-41
- [ ] rewarded video is on in the draft; Yandex creates the ad blocks by itself after the game is published, no site is added by hand
- [ ] it is checked on yandex.ru and on yandex.com: the documentation describes separate ads for each

### VZ-19 · Send to moderation and publish
`ops` · `P1` · `XS` · YANDEX · depends on: VZ-3, VZ-4, VZ-5, VZ-16, VZ-17, VZ-18, VZ-47, VZ-48
- [ ] the game is public; remarks of the moderators are fixed (the queue for a new developer can take several weeks)
- [ ] sent only when nothing is left to fix: after a refusal the next try waits 24 hours, then 2, 4, 8 and 16 days
- [ ] new games are accepted in a limited number a day (December 2026): if the button is closed, try again on another day

### VZ-20 · Worker with static assets for the site
`ops` · `P1` · `S` · SITE · depends on: VZ-7
- [ ] `deploy/` holds the Wrangler config and a locked Wrangler; one command builds `dist/site` with `--ads off` and deploys it
- [ ] the game runs on the `workers.dev` address

### VZ-21 · Headers and cache for the site
`security` · `P1` · `XS` · SITE · depends on: VZ-20
- [ ] the same security headers as the Flask site; the cache never serves old code after a deploy

### VZ-22 · Privacy page
`docs` · `P1` · `S` · SITE · depends on: VZ-20
- [ ] hy, ru and en; says what is kept in the browser and the cloud save (also the random name of the device), what the leaderboard
      stores and what ad networks do

### VZ-42 · Show the game in the European Union
`research` · `P2` · `XS` · YANDEX · `owner` (accepts the terms) · depends on: VZ-22
- [ ] the terms are read: duties about privacy and which contacts become public; the choice is made in Organization → Distribution

### VZ-23 · Page title, description and link preview in three languages
`feature` · `P2` · `S` · SITE · depends on: VZ-20
- [ ] description, Open Graph and `hreflang` in hy, ru and en (today the description is only Russian)

### VZ-24 · Buy vazord.com
`ops` · `P1` · `XS` · SITE · `owner` (payment) · depends on: VZ-20
- [ ] registered at Cloudflare; it was free on 2026-12-25

### VZ-25 · Open the site
`ops` · `P1` · `XS` · SITE · depends on: VZ-21, VZ-22, VZ-24
- [ ] vazord.com opens the game on a computer and a phone, in three languages, without ad buttons

### VZ-26 · Measure the first load
`perf` · `P1` · `XS` · PERF · depends on: VZ-6
- [ ] bytes and seconds to the menu for every map on a mid-range phone profile; a budget is written in `frontend.md`

---

## Backlog

### VZ-27 · Bring the first load into the budget
`perf` · `P2` · `S` · PERF · depends on: VZ-26
- [ ] the free maps load within the budget from VZ-26

### VZ-28 · Leaderboard on Cloudflare
`feature` · `P2` · `S` · SITE · depends on: VZ-25
- [ ] a Worker with D1 answers `/api/scores` with the same checks as `scores.py`, including the limit from VZ-8

### VZ-29 · Leaderboard in the exported build
`feature` · `P2` · `XS` · SITE · depends on: VZ-28
- [ ] `--export` can switch the table on; without it the build works as before

### VZ-30 · Do players come back?
`research` · `P1` · `S` · LAUNCH · depends on: VZ-19
- [ ] two to three weeks of next-day returns are written down; if they are low, cards improve the game, not the ads

### VZ-31 · Release 1.0
`chore` · `P1` · `XS` · LAUNCH · depends on: VZ-19, VZ-25
- [ ] the definition of done above holds; version 1.0.0, changelog, tag

---

## After 1.0

### VZ-32 · Apply for Google H5 Games Ads
`ops` · `P3` · `XS` · GROWTH · `owner` (account and contract) · depends on: VZ-25
- [ ] sent once the site has regular players

### VZ-33 · Google H5 Games Ads in the game
`feature` · `P3` · `S` · GROWTH · depends on: VZ-32
- [ ] a provider in `ads.js` with `ready()` and `show()`; rewarded only

### VZ-34 · Trial launch on CrazyGames
`research` · `P3` · `S` · GROWTH · depends on: VZ-19
- [ ] requirements and SDK are read; a build passes their check. Earning starts only after a good trial

### VZ-35 · Play offline and install as an app
`feature` · `P3` · `S` · GROWTH · depends on: VZ-25
- [ ] web manifest and service worker; the free maps start without internet; an update never mixes old and new files

### VZ-36 · Package for the Microsoft Store
`ops` · `P3` · `S` · GROWTH · depends on: VZ-35
- [ ] an MSIX built from the installed app passes the Store's checks (rule 18)

### VZ-37 · Microsoft Store listing
`docs` · `P3` · `S` · GROWTH · depends on: VZ-36
- [ ] texts and screenshots in hy, ru and en

### VZ-38 · Fourth character: the snake
`feature` · `P3` · `S` · GROWTH · depends on: VZ-6
- [ ] `_snake.py` becomes `snake.py` with gear for all four qualities; seen running in the browser

### VZ-49 · A second landmark on Mashtots Avenue
`feature` · `P3` · `S` · GROWTH · depends on: VZ-48
- [ ] a building people know, such as the Nairi cinema, stands on the left side, where only houses are now (D-013)

### VZ-43 · Refund a purchase made twice
`feature` · `P3` · `S` · QA · depends on: —
- [ ] the same character, map or level bought on two devices before they met costs the player only once

### VZ-44 · Join the accounts of forgotten devices
`chore` · `P3` · `S` · QA · depends on: —
- [ ] the save stays small when a browser is cleared again and again; no drams are lost or doubled by joining
- [ ] a save that the platform refuses because of its size is noticed, not swallowed

### VZ-45 · Storage of the platform on iOS
`feature` · `P2` · `XS` · YANDEX · depends on: —
- [ ] on Yandex Games the browser copy goes through `ysdk.getStorage()`, which the documentation recommends for iOS; old saves are kept
