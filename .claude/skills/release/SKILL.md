---
name: release
description: Build and check Vazord for Yandex Games and for the site. Use when a new version should reach players, or when the archive for the console is needed.
---

# Release

1. The work is finished and pushed (`finish-task`), and CI is green.
2. **Yandex Games.** `uv run vazord --yandex` → `dist/vazord-yandex.zip`. The build stops when a file name or the size breaks their rules.
3. **Site.** Delete `dist/site`, then `uv run vazord --export dist/site --ads off`. An old folder keeps files the new version no longer has.
4. **Try both builds.** Serve the folder (`uv run python -m http.server <port> --directory dist/site`) and open it in a real browser: menu, each map, a run,
   three languages, no errors in the console. Stop the server.
5. **Upload.** Yandex Games: a new version of the draft in the console, a check with the debug panel, then moderation. Site: the deploy command in `deploy/`.
   A step that needs the owner's sign-in is prepared and becomes an `owner` card (rule 12).
6. **Tag.** `git tag v<version>` and `git push origin v<version>` for a version that players receive.
7. Open the published game once and play a short run.
