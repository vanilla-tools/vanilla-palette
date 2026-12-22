# vanilla-palette

Read [AGENTS.md](AGENTS.md) first. [README.md](README.md) covers the user
workflow, [build command](README.md#build-from-source),
[browser tests](README.md#browser-tests) and site settings.

## Mission and architecture

Keep the pixel-art palette editor usable by opening one HTML file offline.
The same file runs on a static site and inside an itch.io frame. No server,
package manager or external assets are required at runtime.

| Path | Role |
| --- | --- |
| [src/index.html](src/index.html) | HTML template with CSS, JavaScript, inline icon and embedded Lab Pixel font |
| [VERSION](VERSION) | App version shown in the footer |
| [palettes/inperfect-128.pal](palettes/inperfect-128.pal) | Color values for the sole built-in preset |
| [tools/build.py](tools/build.py) | Validates and embeds the version and named ramps, then creates `dist/vanilla-palette.html` |
| [tests/run_all.py](tests/run_all.py) | Builds the page, runs the Playwright scenarios and checks their JSON results |

Open the built file to run the app. The template requires both `@@VERSION@@`
and `@@RAMPS@@`. Keep the `@host` markers intact. The preview host can supply
downloads and restore a snapshot. The standalone build strips the host metadata
and both host scripts and uses browser downloads and local storage.

## Where to change behavior

- **Page and state** — The script starts at `const SITE`. `start()` restores
  state or loads the inperfect-128 preset. `TABS`, the `R` renderers and the
  dirty set control which tab repaints. `render()` refreshes the color count,
  invalidates all tabs and saves the working state.
- **Palette** — The JASC file holds 128 RGB triples in display order.
  `read_ramps()` groups them in eights and assigns the 16 names from
  `RAMP_NAMES`. The app stores each color as six hex digits without a hash.
  Loading the preset replaces the working palette and supports undo.
- **File formats** — Follow `parseText()`, `loadJson()` and the file input
  handler for imports, `FORMATS` and the canvas helpers for exports. The
  palette JSON carries ramp names and prefixes each hex color with `#`.
  A library backup is a separate format.
- **Font** — [tools/mkfont.py](tools/mkfont.py) defines the Lab Pixel glyphs.
  Only font work needs FontTools. In the development environment, run
  `python3 -m pip install fonttools`, then `python3 tools/mkfont.py --embed`.
  This creates ignored TTF, WOFF and Base64 files under `tools/font/`
  and embeds the WOFF in the source. The supplied font dates from 21 December
  2026. Regeneration can change header timestamps even with identical glyphs.
  Rebuild and test afterward.

## Compatibility and data

The app version in [VERSION](VERSION) supersedes the hard-coded `1.0` footer.
Incrementing the app version leaves the storage and backup formats unchanged.
Browser data belongs to the user. Test with disposable browser contexts and
synthetic files.

| Key or file | Content |
| --- | --- |
| `sphereLab.v1` | Working ramps, name, controls, export format and optional link to a saved entry |
| `sphereLab.lib.v1` | Saved entries with IDs and timestamps, up to 200 palettes |
| `sphereLab.tip.v1` | Dismissal of the support card |
| `vanilla-palette-backup.json` | Default backup filename. The writer includes `backup: 1`, `working` and `saved` |

Older working state may lack `cur`. The backup reader currently recognizes
an array in `saved` and merges by ID, taking newer timestamps. It can add
distinct working ramps as a saved copy. It does not enforce the backup version.
Keep edits and exports usable when storage is denied. Consult the
[compatibility policy](.agents/policies/versioning-and-compatibility.md)
before changing persisted data, backup formats or public interfaces.

## Verification and delivery

- The build needs only Python 3. See [browser setup](README.md#browser-tests)
  for Playwright and Chromium. There is no separate unit test suite, linter or
  formatter configured.
- For a quick check, run `python3 tools/build.py` and open the result.
  The footer should match `VERSION` and the preset should match the JASC file.
- Run `python3 tests/run_all.py` for browser changes. The scenarios exercise
  desktop and phone layouts, saves and undo, imports, backup merges, blocked
  storage, older state, preview hooks, frame behavior, local files and naming.
  The runner supplies the assertions. Running a scenario alone prints observations.
  Screenshots and test exports stay in `tests/out/`.
- The link and naming fixtures depend on the default `SITE` declaration.
  Keep personal URLs out of the shared download. Check configured builds
  separately. The simulated frame does not verify a live deployment.
- The only distribution file is `dist/vanilla-palette.html`. Keep it out of
  Git. The [release workflow](.github/workflows/release.yml) runs the browser
  suite on the tip of each push to `main`, including merges. It attaches the
  tested file as `vanilla-palette.html` before publishing the release.
- Release tags use `v<version>+<12-character commit SHA>` because hosted merges
  can reuse a version. The app footer still matches `VERSION`. Rerunning the
  same commit skips a published release and can resume a failed draft. Only
  the current tip of `main` is marked latest. Previous releases remain available.

## Git workflow

Enable the tracked hooks once per clone with
`git config --local core.hooksPath .githooks`. Check for existing hooks before
changing this setting. Git stores it locally, so new clones need the same setup.

The initial version was `0.1.0`. The [pre-commit hook](.githooks/pre-commit)
checks the coordination scripts' shell syntax and staged Markdown line endings,
then increments and stages the patch in `VERSION` for each local `git commit`.
Leave the file alone for normal commits. Unstaged version edits block the
commit. If a commit stops after the hook runs, inspect the staged version
before retrying.

The [post-commit hook](.githooks/post-commit) runs `python3 tools/build.py`
using the working tree. Uncommitted source edits can affect this local build.
If the build fails, the commit remains saved. Fix the reported input and run
the build again before using the output.

For a merge commit, use `git merge --no-commit <branch>` and finish with
`git commit`. Git can select the merge tree before running hooks, which would
leave a new version outside that commit. The [merge hook](.githooks/pre-merge-commit)
therefore pauses automatic merge commits with the result staged. Fast-forwards
create no commit. Parallel branches may share numbers. Resolve any `VERSION`
conflict by staging the higher version before committing.

These local hooks do not run on a remote host. Replaying existing commits can
also skip them. Check the resulting tree with `git show HEAD:VERSION`.

Review the committed tree and its `VERSION` before pushing. A push to `main`
triggers publication and requires explicit user authorization. To stop future
automatic releases, disable the release workflow on GitHub with authorization.

## Coordination and decisions

Use the active request or task record for scope, ownership, verification and
completion authority. The user is the decision point unless they delegate it.
Use `.agents/workspace/` for local records when the
[task policy](.agents/policies/task-contracts.md) calls for them. Record a
shared channel in the task only when peers are assigned. For event-triggered
work, follow [staged execution](.agents/policies/staged-execution.md).

The displayed version alone does not establish that a release was published.

## Standing user decisions

- “version should be autoincremeted on each commit…” — 2026-12-21, repository versioning.
- “version contains the app’s version and the app should be in sync with that version.” — 2026-12-21, app builds.
- “only inperfect-128 palette should be preset” — 2026-12-21, built-in palettes.
- “the users downloading the “app” should not run python” — 2026-12-22, standalone distribution.
- “there should be an action, which creates a release, when a new main merge/commit was done. no need for a version checked into the repo” — 2026-12-22, GitHub releases. This supersedes the proposed checked-in HTML download.
