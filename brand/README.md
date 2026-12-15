# Brand images

`build.py` draws the GitHub images of Remote First Jobs as SVG, with every text outlined to paths in DM Sans and
DM Mono (`fonts/`, SIL Open Font License):

- `banners/`: README heroes, 1280x400, dark and light, one per repository.
- `social/`: social previews, 1280x640, dark and light.
- `diagrams/`: the how-it-works diagram of the API, RSS and MCP READMEs.
- `../profile/assets/`: the organization profile hero.
- `badges/logo-datauri.txt`: the logo as a shields.io data URI.

Each repository commits a copy of its hero SVGs and, for the API, RSS and MCP repositories, its diagram SVGs under
`.github/assets/`. Its social preview is `social/<repo>-social-dark.png` from `render.sh`, uploaded by hand in the repository's
Settings, Social preview. Use `org-social-dark.png` for the `.github` repository and `jobs-social-dark.png` for
`remote-jobs`. The profile page uses `../profile/assets/org-hero-{dark,light}.svg` separately.

## Render

Needs Python 3 and `rsvg-convert` (librsvg). From this folder:

```sh
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt && .venv/bin/python build.py && sh render.sh
```

`render.sh` writes the PNG copies next to each SVG. `badges.sh` downloads the badge row from shields.io into `badges/` and lists each URL in
`badges/urls.txt`.
