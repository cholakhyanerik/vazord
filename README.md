# Վազորդ (Vazord)

A 3D endless runner through Yerevan that plays in the browser, on a computer and on a phone.

- Three lanes, jumps, slides, dram coins and Mount Ararat on the horizon.
- Six maps with real places: tuff houses, Armenian signs, plane trees, the Opera, the Cascade, Republic Square.
- Light on the buildings is calculated in advance, so the picture is rich and easy for a phone.
- Three characters with their own talents; every upgrade is visible on them.
- Armenian, Russian and English.

> Status: **0.1.8**. The game works; the release on Yandex Games and on vazord.com is being prepared. See [TASKS.md](TASKS.md).

## Start

Only [uv](https://docs.astral.sh/uv/) is needed; it installs Python 3.15 by itself.

```bash
uv sync
uv run vazord
```

- The game opens at http://localhost:8000.
- The console also shows an address for a phone in the same Wi-Fi. If the phone cannot connect, allow Python on private networks in
  the Windows firewall.

| Command | What it does |
| --- | --- |
| `uv run vazord --port 9000` | another port |
| `uv run vazord --host 127.0.0.1` | only this computer |
| `uv run vazord --debug` | restarts when the code changes |
| `uv run vazord --yandex` | the archive for Yandex Games, `dist/vazord-yandex.zip` |
| `uv run vazord --export dist/site --ads off` | a version without a server, for any static host |
| `uv run pytest` | tests; those of the browser code need Node 22.15 or newer |
| `uv run ruff check .` | linter |

## Controls

| | Computer | Phone |
| --- | --- | --- |
| Change lane | ← → or A D | swipe left, right |
| Jump | ↑, W or space | swipe up |
| Slide | ↓ or S | swipe down |
| Pause | P or Esc | button |

- A slide in the air brings you down fast.
- A head-on hit ends the run. A side hit is forgiven once in six seconds, more often with armour.
- The magnet pulls coins, coffee doubles the score, the flying lavash saves you from one crash.

## Maps

| Map | Price | Drams | Speed | Ahead |
| --- | --- | --- | --- | --- |
| City centre: Cascade → Opera → Northern Avenue → Republic Square | free | ×1 | ×1 | Ararat |
| Republic Square | free | ×1 | ×1 | Ararat |
| Northern Avenue | 400 ֏ | ×1.15 | ×1 | the Opera |
| Opera | 800 ֏ | ×1.25 | ×1.04 | the Cascade |
| Mashtots Avenue | 1400 ֏ | ×1.4 | ×1.06 | Matenadaran |
| Cascade at dusk | 2200 ֏ | ×1.6 | ×1.12 | the Cascade |

- The order of the places and the compass directions are real: Ararat is visible only when you run south.
- The last two maps start with harder patterns.
- Every map has its own record, its own line on the road and its own leaderboard.

## Characters

| Who | Price | Talent |
| --- | --- | --- |
| Tsiran, a cat | free | the magnet lasts 30 % longer |
| Crema, a coffee machine | 600 ֏ | coffee lasts 50 % longer |
| Whiskers, a cockroach | 1500 ֏ | the first hit of a run does not count |

Each character has ten levels of every quality. New gear appears at levels three and seven.

| Quality | Level 0 | Level 10 | On the character |
| --- | --- | --- | --- |
| Jump | 2.1 m | 3.3 m, high enough for the roof of a trolleybus | sneakers, then golden ones with wings |
| Agility | 0.16 s per lane | 0.09 s | spoiler |
| Armour | 6 s to recover | 2 s and two forgiven hits (levels 5 and 10) | helmet, or bumpers on the coffee machine |
| Purse | a coin gives 1 ֏ | 1.5 ֏ | a bag of drams |

## Reasons to come back

- **Daily gift:** seven gifts in a circle; a missed day resets nothing.
- **Three goals a day** and a prize for all of them, the same for every player.
- **Word of the day:** Armenian letters lie on the road and are kept until midnight.
- **Upgrades** of the characters and of the magnet, coffee and lavash.
- **Second chance** after a crash, for drams or an ad.
- **Record line** on the road where your longest run ended.

## Ads

Rewarded only, after a tap, in three places: second chance, double drams at the finish, a gift in the menu (up to three a day).

| Build | What it shows |
| --- | --- |
| Yandex Games | rewarded video of the platform |
| ordinary | a five-second placeholder, for testing the screens |
| `--ads off` or `VAZORD_ADS=off` | no ad buttons |

Do not show the ordinary build to people: it has the placeholder.

## Where things are

| Path | What is inside |
| --- | --- |
| `src/vazord/characters/`, `garage.py` | characters, gear, upgrades and prices |
| `src/vazord/places/`, `maps.py`, `light.py` | parts of Yerevan, maps, day, dusk and night |
| `src/vazord/obstacles.py`, `patterns.py`, `rules.py` | obstacles, their patterns, the balance |
| `src/vazord/progress.py` | gifts, goals, words, prices, ads |
| `src/vazord/texts.py` | interface texts in three languages |
| `src/vazord/app.py`, `scores.py` | Flask and the leaderboard in SQLite |
| `src/vazord/static/js/` | graphics, physics, sound and controls in the browser |
| `src/vazord/static/city/` | finished buildings, trees, cars and skies |
| `studio/` | the workshop that draws them; the game does not need it |
| `store/` | texts for the page of the game on Yandex Games, field by field |

- Progress is kept in the player's browser, and on Yandex Games also in the cloud.
- The leaderboard is in `data/vazord.db`; `VAZORD_DB` sets another path.
- A new character is one Python file; the steps are in [`.claude/skills/add-content`](.claude/skills/add-content/SKILL.md).

## Documents

- [TASKS.md](TASKS.md): the board and the road to 1.0
- [CHANGELOG.md](CHANGELOG.md): what changed
- [DECISIONS.md](DECISIONS.md): choices and reasons
- [CLAUDE.md](CLAUDE.md): rules of the project
- [studio/README.md](studio/README.md): how the city is drawn

## Third-party parts

- three.js (MIT) and the fonts Unbounded, Rubik and Noto Sans Armenian (OFL) are in `static/` with their licences, so the game works
  without internet.
- Characters are built from parts in code, and the sound is synthesised in the browser.
