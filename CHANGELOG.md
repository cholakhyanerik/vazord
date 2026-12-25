# Changelog

Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). Versions: [SemVer](https://semver.org/).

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
