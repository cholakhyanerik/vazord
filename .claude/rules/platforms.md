---
paths:
  - "src/vazord/static/js/platform.js"
  - "src/vazord/static/js/ads.js"
  - "src/vazord/static/js/store.js"
  - "src/vazord/export.py"
---

# Platforms, ads and saves

## Platforms
- The rest of the game does not know where it runs: it calls the methods of `platform.js` (`ready`, `play`, `rest`, `onHold`, cloud).
- If the Yandex SDK does not answer in 8 seconds, the game goes on as a plain site.
- Yandex Games: `index.html` in the root of the archive, ASCII file names without spaces, under 100 MB unpacked, `/sdk.js` loaded
  before the game, sound and game stop on `game_api_pause`. `export_yandex()` and `test_web.py` check the build.
- The licence for Yandex Games is not exclusive (clause 1.1, confirmed by support): the same game may be on our site and elsewhere.
- `LoadingAPI.ready()` is called once, when the menu can be used. `GameplayAPI.start/stop` surround real running only.

## Ads
- Only for a reward and only after the player's tap. None between runs. The reward is named first and is never random.
- Three places: `revive`, `double`, `gift` (at most three a day). A reward is given only when the platform says it is earned.
- `demo` is a placeholder for tests: a build that people see uses `yandex` or `off`.
- A new network is a provider in `ads.js` with `ready(place)` and `show(place)`.

## Saves
- The browser always keeps the progress (`vazord.*` keys); a platform with a cloud keeps a copy.
- Write to the cloud only after it has been read, at most 30 seconds before: otherwise an old device or an open tab erases newer
  progress. Limits of Yandex Games in five minutes: 20 `getPlayer`, 100 `getData`, 100 `setData`; 200 KB for a player.
- All reads go through `meet()`: one at a time and 30 seconds apart, also after a failure, or an outage would use up the limit.
- `onNews()` in `store.js` calls the game when progress came from another device. `Progress.restore()` must run at once in it: an old sum
  saved later would be booked as spent drams.
- `merge()` never takes away what was earned. A new saved key goes into `PROGRESS` in `store.js` with a check of its value, and into
  the right group of `merge()`. Without a check it is neither loaded nor sent.
- Saves are untrusted: a value that fails its check is dropped, because an error at start would lock the player out for good.
- The purse is one account per device (`purse`: earned, spent); `coins` is their sum. Change drams only with `save('coins', n)`: it writes
  the difference to the account of this device. The numbers of an account never go down. What `merge()` itself writes goes to `shared`.
- The name of the account is random and lives in the browser. It goes only into the player's own cloud save.
- `savedAt` moves only when a value has changed (the menu saves the character at every start, and that is not playing) and never back.
- `synced` means that a real cloud has been read (`hasCloud`). The site, or an SDK that did not answer, never sets it.
- `localStorage` may be blocked or full (a game inside another page, a private window), so `load()` prefers `memory`.
- Language, sound and name are settings of the device and do not go to the cloud.

## Names
- The game is Vazord, «Վազորդ», «Вазорд», the same everywhere. Never mention Subway Surfers or any other brand in names,
  descriptions or keywords.
