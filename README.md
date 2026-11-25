# Talks

Infrastructure for my presentations built on [Quarto](https://quarto.org/) / [reveal.js](https://revealjs.com/).

## Setup

All dependencies come from [PyPi](https://pypi.org/). The installation is described here using [uv](https://docs.astral.sh/uv/), but other package managers are of course possible.

To install:

```sh
uv sync
```

This creates `.venv` with the plotting package and Quarto itself (`quarto-cli`). Nothing is installed system-wide. (Jupyter, which runs the `{python}` cells, comes along with `quarto-cli`: if you prefer a system Quarto, replace `quarto-cli` by `jupyter` in the `quarto` dependency group of `pyproject.toml`.)

## Working on a talk

Start a new talk by copying an existing talk directory to `talks/<date>-<name>/` and editing its
`index.qmd`. `talks/` is not under version control. Work in the directory of the talk:

```sh
cd talks/2027-06-14-potato-harvest
uv run talk preview                  # live preview in the browser, re-rendered on every save
uv run talk render                   # -> 2027-06-14-potato-harvest.html (single file, all embedded) and .pdf
uv run talk render --folder          # -> folder 2027-06-14-potato-harvest/ (HTML next to its resources) and .pdf
uv run talk render --zip             # -> that folder as 2027-06-14-potato-harvest.zip, and .pdf
uv run talk render --no-pdf          # without the PDF, also with --folder or --zip
```

- The rendered files are named after the talk directory. Both commands take another source than
  `index.qmd` as argument, which is then rendered to files of its own name.
- The folder of `--folder` opens in a browser as it is (`<name>/<name>.html`), the zip unpacks to it.
  `--folder` replaces the folder of an earlier render, and stops if a folder of that name is something else.
- The PDF has one page per slide and is printed from the HTML by a Chromium-based browser (Chrome,
  Chromium, Brave, Edge); set `TALK_BROWSER` to pick one.
- `talk preview` is `quarto preview`, which writes `index.html` and `index_files/`. Stop it before
  `talk render`: the render takes the files in `index_files/` with it, and the preview misses them
  until its next re-render.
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

`demo/` is a style gallery of all four formats: `uv run quarto render demo`.

## Plots

Figures are made in `{python}` cells of the talk, run by the Python of `.venv` (`#| echo: false` hides
the code; examples in `demo/_content.qmd`), or by scripts that save them:

```python
import talktools

talktools.use('cern-dark')  # matplotlib and plotly defaults
fig, ax = plt.subplots(figsize=talktools.figsize(0.8, 0.6))  # fractions of the slide area
...
talktools.save(fig, 'figures/potatoes')  # in a script -> figures/potatoes.svg; a cell shows the figure itself
```

- styles: `cern-light` and `cern-dark`, also for the `cern-fcc-*` formats
- `talktools.style(name)` returns the rcParams for `plt.rc_context(...)`, `talktools.palette(name)` the colours
- figures are transparent SVG, in cells as well; include saved ones with `![Caption](figures/potatoes.svg)`
- plotly: `fig.show()` in a cell draws an interactive figure on the slide, styled by `talktools.use()`
  (default size 864 x 486 slide pixels like a matplotlib figure, set `width` and `height` in `update_layout`).
  The first plotly figure of a deck has to be in a cell that shows its output, plotly.js travels with it.
  plotly.js is inlined into the deck once, which adds 4.9 MB to the HTML.
- fragments: [pyfragments](https://github.com/maurosilber/pyfragments) reveals parts of a matplotlib figure
  one click at a time. Give the artists `gid='.fragment-<n>'` (the legend entries too), close the figure and
  end the cell with `pyfragments.svg.animate(fig)`, which puts it on the slide as inline SVG. The PDF shows
  the slide once, with all fragments.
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
src/talktools/            plotting styles (matplotlib, plotly) and the `talk` command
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
  front matter switches back to Quarto's `html-math-method`; its `mathjax` and `katex` are then loaded
  from a CDN when the deck opens, also in the single HTML file, and only `mathml` works offline.
- Quarto's own plotly output loads plotly.js, MathJax, require.js and jQuery from CDNs. `talktools.use()`
  replaces it in cells by output that carries plotly.js along (`src/talktools/_plotly.py`). Any other
  HTML output of a cell (a pandas table, a widget) still makes Quarto add require.js and jQuery from a CDN.
- `talk render` warns if the rendered deck is not standalone, and lists what it loads from the network
  or from files that are not part of it: scripts, stylesheets, images, frames, media, slide backgrounds,
  CSS fonts and imports. For the single HTML, Quarto downloads remote resources during the render and
  embeds them, so only what it could not embed is listed (a background video is never embedded);
  `--folder` and `--zip` list them all, and also files that are not in the folder, like an image from
  outside the talk directory. The warning does not see what a script loads when the deck is open
  (Quarto's MathJax and KaTeX, map tiles of plotly).
- Logos: the CERN logo is the SVG from the CERN design guidelines site; `fcc-full-*.png` come from
  fcc.web.cern.ch, the compact `fcc-blue.png` / `fcc-white.png` from the official FCC PowerPoint template.
  Their use is subject to the respective logo guidelines.
