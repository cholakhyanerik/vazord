# Decisions

Choices made without asking ([CLAUDE.md](CLAUDE.md), rule 12). Newest first: what, why, what else was possible.

## D-014 · 2026-12-26 · How the game is presented in the catalogue
The card is a file in the repository, one block per field of the console, so tests can check it and the owner only pastes. The name is
one word without a subtitle: it must be the same in the game, and "Vazord: run through Yerevan" would not fit the menu; what kind of
game it is stands in the short description and the keywords. Categories: "Аркады" and "Казуальные", where similar runners are; not
"Детские", because the game is not made only for children. The tags are twenty that are true for the game: popular ones such as "без
скачивания" fit every game there and tell the player nothing. Keywords are Russian and English, the letters people type in that search.
Other option: write the texts straight into the console. Then nobody notices when they stop matching the game.

## D-013 · 2026-12-26 · One game for every platform, by the strictest rules
Yandex Games forbids images of religion and any reference to it (3.4.5), so the Blue Mosque left the Mashtots map, also on our own
site: two versions of a street would have to be drawn, tested and photographed twice. The model stays in the git history. The rating
will be 6+: a cat among cars without harm fits it, but alcohol may not even be mentioned there, so the wine shop signs change before
the game is sent (VZ-48). Other option: 12+, where such a sign is allowed; it would close the game to its youngest players.
The title is written in the player's language only. It used to be Armenian with Latin below, but the name must be the same in the
game and in the card of each language (5.1.3). Other option: one Latin name everywhere; players search in their own letters.

## D-012 · 2026-12-25 · The store card before the remaining tests
The queue for moderation can take weeks for a new developer, and a draft can be tested with the real SDK at once. So the draft, its
texts, pictures and video come before VZ-3 to VZ-5; those tests are still done before the game is sent (VZ-19). Other option: all
tests first. The queue would then start later for no gain.

## D-011 · 2026-12-25 · An open tab reads the cloud before it writes
What was read less than 30 seconds ago is trusted, so a write goes out at once; otherwise the cloud is read and merged first. This
stays inside the limits of Yandex Games: 20 `getPlayer`, 100 `getData` and 100 `setData` in five minutes. If the read fails, nothing
is written and it is tried again after 30 seconds; the browser keeps the progress. A browser that stores nothing writes when the page
closes even without a fresh read: its own drams would be lost for good, the other device still has its copy. Daily goals of one day
are joined, not taken from the newer device (this changes D-009). Other option: ask the cloud on a timer all the time. It spends
requests while nobody plays.

## D-010 · 2026-12-25 · The purse is an account per device
Every device writes only its own account: how much it earned and spent. The numbers only grow, so accounts merge by the larger
number, any number of times, in any order and without clocks; the purse is their sum. If the same drams were spent on two devices
offline, the debt is forgiven. That and the sum of an old save go to one account, `shared`, because several devices may write them
at once. Browsers that refuse to store anything use the account `guest`; one that is cleared later starts a new account (VZ-44).
Accepted for now: the same thing bought on two devices that had not met is paid for twice (VZ-43).
Other option, first written on the card: keep the purse of the last meeting with the cloud and add the difference. A write that
arrived without the device knowing it would then be counted twice.

## D-009 · 2026-12-25 · What "newer" means for a save
A save is newer only when something in it has changed: opening the game is not playing. Its time is always later than the save it
is based on, so a slow clock does not matter. The daily gift belongs to what never shrinks: the higher step and the later day win.
Drams earned while the cloud could not be read are solved by D-010, a tab left open while another device plays by D-011.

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
