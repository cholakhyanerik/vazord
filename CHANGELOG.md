# Changelog

Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). Versions: [SemVer](https://semver.org/).

## [0.1.8] - 2026-12-26

### Added
- Texts of the page on Yandex Games in Armenian, Russian and English, with tags, keywords and the note for the moderators:
  [store/yandex.md](store/yandex.md) (VZ-10).
- Tests of these texts: length, repeats, refused words, the numbers of maps and characters, and their names.

### Fixed
- The talents of Tsiran and Crema are written in correct Armenian («30 %-ով ավելի երկար»).
- On the lowest phones held sideways the word «Նպատակներ» no longer sticks out of its button.
- The README called two characters by their Russian names; in English they are Crema and Whiskers.

## [0.1.7] - 2026-12-26

The game was checked point by point against the requirements of Yandex Games (VZ-9).

### Changed
- The title of the game is written in the player's language: Վազորդ, Вазорд or Vazord.
- Mashtots Avenue is without the Blue Mosque: the platform allows no religious buildings. The map has a new picture with the
  covered market.
- On a very wide or very narrow window of a computer the game keeps its shape and leaves coloured margins.
- Buttons and labels are readable as soon as the page opens, before the street has loaded.

### Fixed
- Drams, the record and the goals of a run are no longer lost when the page is reloaded or closed on the way.
- Signing in to a Yandex account in the middle of the game could overwrite the progress saved in that account. Now it is read
  first and both are joined.
- The menu and the garage fit into low windows and the smallest phones, also in Armenian; before, the lower buttons were cut.
- In a browser that stores nothing, drams earned before the cloud answered are added to the purse instead of being lost.
- A long press on a picture no longer opens the menu of the browser on an iPhone, and pictures cannot be dragged with the mouse.

## [0.1.6] - 2026-12-25

### Added
- Tests of the daily goals, the gift, the ad gifts and the word of the day, with the real content of the game (VZ-2).

## [0.1.5] - 2026-12-25

### Fixed
- A tab left open no longer overwrites what was earned on another device in the meantime. It reads the cloud again before it
  writes and when the player comes back to it; the menu, the garage and the finish show the new sums at once (VZ-40).
- When the cloud does not answer at the start, the game asks again every 30 seconds instead of staying offline until the next start.
- Daily goals, letters and ad gifts of one day are shared by all devices of a player: a reward is paid once, and the counters of
  both devices are kept.
- The second chance cannot be bought with drams that were spent on another device a moment ago.

## [0.1.4] - 2026-12-25

### Changed
- Drams earned on several devices add up, also when a device was offline. Before, the device played last replaced the purse
  of the others. Drams spent offline stay spent (VZ-39).
- Opening the game on two devices in turn no longer writes to the cloud when nothing is new, and two devices with equal dates
  no longer overwrite each other's choice of character for ever.

## [0.1.3] - 2026-12-25

### Added
- Tests of the browser code run with `uv run pytest`, starting with saves on two devices (VZ-1).

### Changed
- The cloud is written only when there is something new, not at every start.

### Fixed
- Progress in the cloud could be lost on Yandex Games:
  - a browser whose own storage is blocked or full started the game from zero and then wrote that over the cloud;
  - after a session in which the Yandex SDK did not answer, a new device could replace a larger purse with its own;
  - a device that was only opened without a connection counted as the newer one and took back drams earned elsewhere;
  - a device with a slow clock lost what was played on it.
- The daily gift no longer falls back to an earlier step and is not given twice a day when a player changes devices. A clock
  that was once set ahead no longer blocks the gift on every device.
- A damaged save no longer stops the game from starting: only the damaged part is dropped.

## [0.1.2] - 2026-12-25

### Changed
- The GitHub repository is public. The documents say so and name what must never be written in them.

## [0.1.1] - 2026-12-25

### Added
- `CLAUDE.md` with the owner's 19 rules, path-scoped details in `.claude/rules/`, the board `TASKS.md`, `DECISIONS.md` and
  this changelog.
- Claude Code tooling: four subagents, six skills and four hooks (session report, commit guard, edit checks, stop checks).
- Tests for the hooks, the repository rules and the syntax of the browser code.
- CI on GitHub Actions: one short job, only when code changes.

### Changed
- The README is in English and shorter; the launch plan moved to `TASKS.md`. The studio README is in English too.

### Fixed
- The arrow buttons and the language switch had labels for screen readers that ignored the chosen language. They are now
  translated into Armenian, Russian and English.

## [0.1.0] - 2026-12-25

### Added
- The game: six maps of Yerevan, three characters with visible upgrades, daily gift, goals and word of the day.
- Builds for Yandex Games (SDK, rewarded video, cloud saves) and for any static host.
- Leaderboard per map on Flask and SQLite.
