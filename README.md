# Talks

Infrastructure for my presentations built on [Quarto](https://quarto.org/) / [reveal.js](https://revealjs.com/).

## Setup

All dependencies come from [PyPi](https://pypi.org/). The installation is described here using [uv](https://docs.astral.sh/uv/), but other package managers are of course possible.

To install:

```sh
uv sync
```

This creates `.venv` with the plotting package and Quarto itself (`quarto-cli`). Nothing is installed system-wide. (Remove the `quarto` dependency group in `pyproject.toml` if you prefer a system Quarto.)

## Working on a talk

Start a new talk by copying an existing talk directory to `talks/<date>-<name>/` and editing its
`index.qmd`. `talks/` is not under version control. Work in the directory of the talk:

```sh
cd talks/2027-06-14-potato-harvest
uv run talk preview                  # live preview in the browser, re-rendered on every save
uv run talk render                   # -> 2027-06-14-potato-harvest.html and .pdf, both self-contained
uv run talk render --no-pdf          # HTML only
uv run talk render --no-standalone   # HTML plus index_files/ instead of a single file
```

- The rendered files are named after the talk directory. Both commands take another source than
  `index.qmd` as argument, which is then rendered to files of its own name.
- The PDF has one page per slide and is printed from the HTML by a Chromium-based browser (Chrome,
  Chromium, Brave, Edge); set `TALK_BROWSER` to pick one.
- `talk preview` renders to `quarto_preview.html` and `quarto_preview_files/` through a link
  `quarto_preview.qmd`, and removes all three when it is stopped with Ctrl-C. It can keep running
  during `talk render`.
- Options after `--` go to Quarto: `uv run talk preview -- --port 4000 --no-browser`.

The front matter of a talk:

```yaml
---
title: "Potato budget of the canteen"
subtitle: ""                                                # required, may be empty
author: Hermann Pommerenke
short-author: H. Pommerenke                                 # optional, footer
institute: CERN                                             # optional, title slide
event: "International Potato Appreciation Conference 2027"  # title slide and footer
short-event: "IPAC 2027"                                    # optional, footer only
date: 2027-06-14
format: cern-fcc-dark-revealjs                              # cern-light | cern-dark | cern-fcc-light | cern-fcc-dark
---
```

`title`, `subtitle`, `author`, `event`, `date` and `format` are mandatory: without them the render
stops with an error that lists the missing fields (`_extensions/_common/check.lua`). The footer shows
logo, author, event, date and slide number.

The `cern-fcc-*` formats are the CERN formats plus the FCC logo next to the CERN logo (title slide and
footer) and the ring of the FCC template on the title slide.

Slide conventions:

- `## Title` starts a slide, `# Title` a section slide on the brand colour
- `{footer="false"}` on a heading hides the footer, `{background-color="..."}` sets a slide background
  (the footer switches between its light and dark variant automatically)
- helper classes: `.alert`, `.accent`, `.muted`, `.small`, `.box`

`demo/` is a style gallery of all four formats: `uv run python demo/make_figures.py && uv run quarto render demo`.

## Plots

```python
import talktools

talktools.use('cern-dark')  # matplotlib rcParams
fig, ax = plt.subplots(figsize=talktools.figsize(0.8, 0.6))  # fractions of the slide area
...
talktools.save(fig, 'figures/potatoes')  # -> figures/potatoes.svg
```

- styles: `cern-light` and `cern-dark`, also for the `cern-fcc-*` formats
- `talktools.style(name)` returns the rcParams for `plt.rc_context(...)`, `talktools.palette(name)` the colours
- figures are saved transparent; include them with `![Caption](figures/potatoes.svg)`
- the colour cycles start from the brand hues and are checked for colour-blind separation and contrast
  on their slide background; they have seven entries, so facet or direct-label beyond that

## Layout

```
_quarto.yml               project config, mandatory front-matter check
_extensions/
  _common/                shared by all formats: base.scss, talk.lua, talk.js, math.lua, check.lua, title-slide.html,
                          fcc.scss (FCC logo sizes and ring)
  cern-light/ cern-dark/  _extension.yml (logos, reveal options) + theme.scss (colour tokens)
  cern-fcc-light/         _extension.yml only: themes layered as base.scss, ../cern-*/theme.scss, fcc.scss
  cern-fcc-dark/
assets/
  fonts/inter/            Inter (OFL), used by the slides and by matplotlib
  logos/                  CERN and FCC logos
  mathjax/                MathJax 3 single-file build (Apache 2.0)
  branding/               official PowerPoint templates, git-ignored
src/talktools/            plotting styles and the `talk` command
talks/<date>-<name>/      one directory per talk with its index.qmd, git-ignored
demo/                     style gallery
```

To change a look, edit the tokens in `_extensions/cern-*/theme.scss` and mirror colour changes in
`src/talktools/palettes.py`. Layout and typography live in `_extensions/_common/base.scss`. The slide
size (1440 x 810 plus 10 % margin) is set in each `_extension.yml` and in `base.scss`.

## Notes

- Decks work without a network connection: fonts, logos and MathJax are all local. Formulas
  are typeset by the bundled MathJax 3 (`assets/mathjax/`, SVG output) through `_common/math.lua`
  instead of Quarto's default, which loads MathJax from a CDN. `local-mathjax: false` in a talk's
  front matter switches back to Quarto's `html-math-method`.
- `talk render` writes a single self-contained HTML file. With `--no-standalone` a rendered talk is
  the HTML file plus `index_files/` and `figures/`; copy all three.
- The repository can live in a folder synced by a cloud client (CERNBox), which then carries the
  talks to other computers. The client has to skip hidden files, so that `.venv` and `.git` stay
  local: run `uv sync` on every computer, and use git on one of them only. Add `quarto_preview*` to
  the ignore list of the client.
- Interactive plotly figures are not supported, because a page embedded with `<iframe>` does not survive
  the single-file render. Pandoc inlines the page as a data URI but not the `plotly.min.js` it loads, and
  with plotly.js inlined (about 5 MB) the page stays blank too: Chromium does not load a data URI above
  2 MB into a frame. It only works with a script that unpacks the page into `srcdoc` on load, at about
  8 MB of `index.html` per figure.
- Logos: the CERN logo is the SVG from the CERN design guidelines site; `fcc-full-*.png` come from
  fcc.web.cern.ch, the compact `fcc-blue.png` / `fcc-white.png` from the official FCC PowerPoint template.
  Their use is subject to the respective logo guidelines.
