# RunnerForge: maintenance guide

Running and strength training plan, in Spanish. An installable web app (PWA) with no server and no build framework.

- Live: https://dufforth.github.io/runnerforge/
- Published by GitHub Pages from branch `main`, root folder. Every push to `main` goes live in a few minutes.
- `index.html` in this repository is the main copy of the app. Edit it here.

## Files

| File | Purpose |
|---|---|
| `index.html` | The whole app: markup, styles and code |
| `sw.js` | Service worker: offline use and updates. `VERSION` names the cache |
| `manifest.webmanifest` | Name, colours and icons of the installed app |
| `icons/` | Install icons, generated from the tab icon inside `index.html` |
| `tools/build.py` | Regenerates the icons and adds the PWA tags if they are missing |

## Must not change

- **The storage key `planRunner.v1`** (localStorage). All user data is stored under it, only on each user's device. Renaming it makes everyone's data disappear from the app.
- **The shape of the saved data**, unless the new code also reads data saved by older versions.
- **The address**: the repository name, its owner and the Pages settings. Saved data belongs to `dufforth.github.io`, and installed apps belong to `/runnerforge/`.
- **`start_url`, `scope` and `id`** in the manifest.
- The repository is public: no personal data, passwords or keys in files or commits.

## Release

1. `git pull`, then edit `index.html`.
2. If the logo changed: `python tools/build.py index.html`. It needs Python, Pillow and Google Chrome; set the `CHROME` environment variable if Chrome is not in the default Windows folder.
3. Raise `VERSION` in `sw.js` (for example `pr-v6` to `pr-v7`), so installed apps drop the old cache.
4. Run the upgrade test below.
5. Commit and push to `main` once the owner of the change approves it.
6. Check that https://dufforth.github.io/runnerforge/sw.js shows the new `VERSION`.

## Upgrade test

It proves that existing users keep their data.

1. Save the published version as a temporary file: `git show origin/main:index.html > _old.html`
2. Serve the folder: `python -m http.server 8770`
3. Open `http://localhost:8770/_old.html`, create a test profile and log at least one run.
4. Open `http://localhost:8770/`. The profile and the run must still be there.
5. Open every screen: `#hoy`, `#plan`, `#registrar`, `#fuerza`, `#progreso`, `#logros`, `#perfil`. None may show `undefined`, `NaN` or the "Algo salió mal" screen, and the browser console must have no errors.
6. Stop the server, reload: the app must still open offline.
7. Delete `_old.html` and clear the site data for `localhost:8770`.

## Undo a bad release

`git revert <commit>`, raise `VERSION` again (never reuse or lower a number) and push.
