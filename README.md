# vanilla-palette

Build pixel-art palettes and see how each ramp shades a sphere. The editor runs
offline in a browser, with its font and palette embedded in one HTML file.

## Run the app
Latest version directly in [github pages](https://vanilla-tools.github.io/vanilla-palette/)

1. [Download vanilla-palette.html](https://github.com/vanilla-tools/vanilla-palette/releases/latest/download/vanilla-palette.html).
2. Double-click the downloaded file to open it in your browser.

That one file is the entire app. You can use it offline without installing
anything. On the [Releases page](https://github.com/vanilla-tools/vanilla-palette/releases),
choose **vanilla-palette.html** under **Assets**. The source archives are for
contributors.

## Try a ramp

1. Choose **inperfect-128** from **Presets…**. Under **Ramps**, drag **Light**
   and toggle **Dither between steps** to compare the shading.
2. Select a swatch, change its hex value and choose **Done**. Use **Undo** in
   the top bar to return to the previous palette.
3. Try **Generator** for a new ramp or **Harmony** for matching colors. Check
   brightness and near duplicates in **Analysis**, explore the palette in
   **3D space**, or preview how colors may blend together in **Color vision**.
4. Under **Export**, choose **JSON** to keep the ramp names and grouping, or
   **JASC .pal** for a flat list of colors. Choose **Save file**.

The sole preset has 16 named ramps of eight colors each. Download the
[inperfect-128 JASC palette](palettes/inperfect-128.pal) for other editors.

## Bring your own colors

Use **Load file** for JASC `.pal`, GIMP `.gpl`, hex lists, palette JSON, PNG or
GIF. Or choose **Paste colors**, paste `#181623 #4e4d5c #8b8c9d #f3f4fc` and
select **Use these colors**. Flat imports take up to 512 colors and split them
by **Ramp length**. Change the length and choose **Re-split** to regroup them.

**Export** also offers GIMP, hex, Paint.NET, CSS, SCSS, CSV, SVG and LaTeX,
plus PNGs of the swatches, spheres and brightness table.

## Keep your work

The app remembers the working palette when browser storage is available.
**Save palette** adds it to the **Saved** list or updates the open entry.
Choose **Save as new** there to keep a variation.

**Back up important work before moving the file, switching browsers or clearing
site data.** In **Saved**, choose **Save backup file** to download the list and
working palette as JSON. **Load backup file** merges entries into the list.
If the browser blocks storage, export your palette before closing the page.

## Development

When contributing from a fresh clone, enable the repository hooks once
with `git config --local core.hooksPath .githooks`. Each `git commit`
increments the patch in [VERSION](VERSION) and rebuilds the app. Merges
that need a commit pause for `git commit` so they include the new version.
See the [Git workflow](PROJECT.md#git-workflow) for details.

### Build from source

To preview changes to the [HTML template](src/index.html) or the palette,
run this command from the repository root with Python 3.

```sh
python3 tools/build.py
```

Open `dist/vanilla-palette.html` in your browser. The build uses the Python
standard library to embed the version and palette and remove preview-only
code. Git ignores the generated `dist/` directory.

Each push to `main`, including a merged pull request, triggers the
[release workflow](.github/workflows/release.yml). It builds and tests the
app before attaching `vanilla-palette.html` to a GitHub release.

### Browser tests

For the browser suite, set up a virtual environment once. These commands use
a POSIX shell.

```sh
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install playwright
python3 -m playwright install chromium --only-shell
python3 tests/run_all.py
```

The suite rebuilds the app, runs Chromium with desktop and phone viewports,
and writes screenshots and sample downloads under `tests/out/`. Run it with
the default site settings. It simulates configured links and an itch.io frame.

### Hosting a copy

For a hosted build, find `const SITE` in the source. Set `itch` to your
HTTPS itch.io project URL and optionally set `home` for **More tools**.
The tip link defaults to the project URL plus `/purchase`. Set `tip` to
override it with another HTTPS URL. Leave all three empty to hide the links.
Rebuild and use `dist/vanilla-palette.html` as the standalone page.

See [PROJECT.md](PROJECT.md) for maintenance, storage compatibility and font
regeneration. The project uses the [MIT license](LICENSE).
