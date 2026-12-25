# Decisions

Choices made without asking ([CLAUDE.md](CLAUDE.md), rule 12). Newest first: what, why, what else was possible.

## D-009 · 2026-12-25 · What "newer" means for a save
A save is newer only when something in it has changed: opening the game is not playing. Its time is always later than the save it
is based on, so a slow clock does not matter. The daily gift belongs to what never shrinks: the higher step and the later day win.
Two losses remain and are cards, not fixes, because they need a new saved value and syncing during play: drams earned while
the cloud could not be read (VZ-39) and a tab left open while another device plays (VZ-40).

## D-008 · 2026-12-25 · The GitHub repository is public
The owner's decision; it replaces D-003. Before the change every version of every file, all commit messages and authors were
checked for secrets and private details: nothing was found. No licence is given, so all rights stay with the owner.

## D-007 · 2026-12-25 · Code comments stay Russian, documents are English
The code was written with Russian comments, and one language per file reads better. Rule 7 asks for English documents,
so CLAUDE.md, README, TASKS, CHANGELOG, DECISIONS, rules, skills and commit messages are English.
Other option: translate every comment. A large change with nothing for the player.

## D-006 · 2026-12-25 · Bugs in an unfinished card do not wait for the card
A bug is fixed at once (rule 6). A missing feature, a missing test or a missing hardening step is a card.

## D-005 · 2026-12-25 · `owner` cards
Rule 12 says never to hand work to the owner. Some steps are impossible without them: signing in to their account,
paying, accepting a contract, holding their phone. These cards are marked `owner` and prepared up to that step.

## D-004 · 2026-12-25 · `studio/` keeps Python 3.13
Blender's Python module (`bpy` 5.3.1) is published only for Python 3.13. The game itself follows the system (3.15).
Revisit when `bpy` supports the system version (`update-deps` checks it).

## D-003 · 2026-12-25 · The GitHub repository is private (replaced by D-008)
The board holds launch and income plans, and a public repository cannot be made secret again. A private one can be opened
later. The price is Actions minutes, so CI is one short job that runs only when code changes.

## D-002 · 2026-12-25 · 1.0 means Yandex Games and our own site
The launch plan had two steps, Yandex Games and then vazord.com. Together they are the first complete release. Google ads,
CrazyGames and the Microsoft Store come after 1.0.

## D-001 · 2026-12-24 · Yandex Games first, then our own site
The owner's decision. The platform already has players and ads; a new domain has neither. Poki does not fit while the game
is published anywhere else: it wants web exclusivity.
