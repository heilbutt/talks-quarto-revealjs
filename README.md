# Talks

Infrastructure for my presentations, built on [Quarto](https://quarto.org/) and [reveal.js](https://revealjs.com/).

## Setup

```sh
uv sync
```

This creates `.venv` with the plotting package and Quarto (`quarto-cli` from [PyPI](https://pypi.org/), which
brings Jupyter for the `{python}` cells). Nothing is installed system-wide. For a system Quarto, replace
`quarto-cli` by `jupyter` in the `quarto` dependency group of `pyproject.toml`.

## Working on a talk

A talk is a directory `talks/<date>-<name>/` (git-ignored) with an `index.qmd`: copy an earlier talk,
or start from the front matter below. Work in that directory:

```sh
cd talks/2027-06-14-potato-harvest
uv run talk preview                  # live preview in the browser, re-rendered on every save
uv run talk render                   # -> 2027-06-14-potato-harvest.html (single file, all embedded) and .pdf
uv run talk render --folder          # -> folder 2027-06-14-potato-harvest/ (HTML next to its resources) and .pdf
uv run talk render --zip             # -> that folder as 2027-06-14-potato-harvest.zip, and .pdf
uv run talk render --no-pdf          # without the PDF, also with --folder or --zip
```

- Output is named after the talk directory. Both commands take another source than `index.qmd` as
  argument; its output is named after that file.
- The `--folder` output opens in a browser as it is (`<name>/<name>.html`); the zip unpacks to it.
  `--folder` replaces the folder of an earlier render and stops if the name is taken by something else.
- The PDF has one page per slide, printed from the HTML by a Chromium-based browser (Chrome, Chromium,
  Brave, Edge). `TALK_BROWSER` picks one.
- `talk preview` is `quarto preview`, which writes `index.html` and `index_files/`. Stop it before
  `talk render`, which takes `index_files/` with it.
- Options after `--` go to Quarto: `uv run talk preview -- --port 4000 --no-browser`.

### Front matter

```yaml
---
title: "Potato budget of the canteen"
subtitle: ""                                                # may be empty
author: Hermann Pommerenke
short-author: H. Pommerenke                                 # optional, footer
institute: CERN                                             # optional, title slide
event: "International Potato Appreciation Conference 2027"  # title slide and footer
short-event: "IPAC 2027"                                    # optional, footer only
date: 2027-06-14
format: talk-revealjs+fcc                                   # talk-revealjs+cern | talk-revealjs+fcc
---
```

- `title`, `subtitle`, `author`, `event`, `date` and `format` are mandatory. The render stops with a
  list of the missing ones (`_extensions/talk/check.lua`), also when the format name is mistyped.
- The footer bar shows logo, author, event, date and slide number.
- The title slide, section slides and the footer bar are on the accent colour, with white logos.
- `+fcc` is `+cern` plus the FCC logo (title slide and footer) and the ring of the FCC template on
  the title slide.

Several authors:

```yaml
author:
    - name: H. Pommerenke
      speaker: true                   # bold on the title slide, named in the footer
      affiliations: [CERN]
    - name: R. Östi
      affiliations: [Potato University]
    - name: T. Artiflette
      affiliations: [Potato University, CERN]
short-author: H. Pommerenke et al.    # optional, the footer otherwise names the speaker
```

- Affiliations are numbered in order of first appearance and linked to the authors by superscripts.
  No numbers if all authors share one affiliation.
- `institute` instead of `affiliations` is shown as written, without numbers.
  `author: [R. Östi, G. Nocchi]` works as well.
- Lines break between authors only, never inside a name, and are balanced in length. The list is set
  smaller from 9 and from 17 authors on.

### Slide conventions

- `## Title` starts a slide, `# Title` a section slide on the accent colour (CERN blue at 80 %).
- Eyebrow: the title of the current `# Section` stands above the headline of its slides. Before the
  first section the line stays empty, so headlines do not move; a deck without sections has none.
  `section-eyebrow: false` switches it off.
- Sources: `[Image: Mashing Collaboration, CERN]{.source}` (or a `::: {.source}` block) anywhere on a slide
  puts the text, as written, in muted type of caption size above the footer. Several sources share the line.
- `{footer="false"}` on a heading hides the footer. `{background-color="..."}` sets a slide background,
  also on a `#` heading. Text, muted text, hairlines and the tint behind inline code follow the
  background, dark or light. The footer bar takes the background colour of the slide, with dark
  text and the coloured logos on a light one.
- Links are underlined and turn to the second accent colour under the pointer.
- Helper classes: `.alert`, `.accent`, `.muted`, `.small`, `.box`.

`demo/` is a style gallery of both formats: `uv run quarto render demo`.

## Slide geometry

The slide is the whole 16:9 page, 1600 x 900 px, also in the PDF. All lengths in px:

```
   0 ┌────────────────────────────────────────────────────────────────┐
     │                               40                               │
  40 │      ┌──────────────────────────────────────────────────┐      │
     │      │ SECTION EYEBROW                                  │      │  20, then 12 to the headline
     │      │ Headline                                         │      │
     │      │                                                  │      │
     │  80  │             content area 1440 x 784              │  80  │
     │      │            = talktools.figsize(1, 1)             │      │
     │      │                                                  │      │
     │      │                                                  │      │
 824 │      └──────────────────────────────────────────────────┘      │
     │                               16                               │
 840 ├────────────────────────────────────────────────────────────────┤
     │       logo  Author | Event | Date                      n       │  footer bar, 60: logo 44, 8 above and below
 900 └────────────────────────────────────────────────────────────────┘
     0     80                                               1520  1600
```

- The eyebrow takes 32 px of the content height.
- A source takes 32 px: the content then ends at 792 and the source line sits at 808 to 832.
- Eyebrow and footer share one font size, 16 px (`$talk-small-font-size`); sources and all captions
  share another, about 20 px (`$talk-caption-font-size`), in muted text.
- The footer bar spans the page width. In a window that is not 16:9 it runs on to the window edges.
- The title slide has no footer and a 40 px margin at the bottom as well.
- The variables at the top of `_extensions/talk/base.scss` set all of this. `width`/`height` in
  `_extension.yml` repeat the page size, `SLIDE_WIDTH`/`SLIDE_HEIGHT` in `src/talktools/_matplotlib.py`
  the content area.

## Plots

Figures are made in `{python}` cells of the talk, run by the Python of `.venv` (`#| echo: false` hides
the code, examples in `demo/_content.qmd`), or by scripts that save them:

```python
import talktools

talktools.use()  # matplotlib and plotly defaults in the style of the talk's format
fig, ax = plt.subplots(figsize=talktools.figsize(0.8, 0.6))  # fractions of the content area
...
talktools.save(fig, 'figures/potatoes')  # in a script -> figures/potatoes.svg; a cell shows the figure itself
```

- Styles are named like the formats, `cern` and `fcc` (the same colours at present). In a cell
  `talktools.use()` takes the one of the talk; a script names it, `talktools.use('fcc')`, or gets `cern`.
- `talktools.style()` returns the rcParams for `plt.rc_context(...)`, `talktools.palette()` the colours.
- The default figure size is `talktools.figsize()`, 0.6 of the content area each way (864 x 470 px).
- Figures are transparent SVG, in cells as well. Include saved ones with `![Caption](figures/potatoes.svg)`.
- plotly: `fig.show()` in a cell draws an interactive figure, styled by `talktools.use()`. The default
  size is that of the matplotlib figures; set `width` and `height` in slide pixels in `update_layout`.
  The first plotly figure of a deck has to be in a cell that shows its output, as plotly.js travels
  with it (4.9 MB, inlined once).
- Fragments: [pyfragments](https://github.com/maurosilber/pyfragments) reveals parts of a matplotlib
  figure one click at a time. Give the artists `gid='.fragment-<n>'` (legend entries too), close the
  figure and end the cell with `pyfragments.svg.animate(fig)`. The PDF shows the slide once, with all fragments.
- The colour cycle starts from the brand hues and is checked for colour-blind separation and contrast
  on the slide background. It has seven entries, so facet or label directly beyond that.

## Repository

```
_quarto.yml               project config, mandatory front-matter check
_extensions/talk/         one extension with both formats
  _extension.yml          reveal options shared by the formats; per format the logos, and fcc.scss for +fcc
  theme.scss, base.scss   colour tokens; layout and typography
  fcc.scss                FCC logo sizes and the ring
  talk.lua, talk.js       footer bar, title-slide fields, section slides, eyebrow, sources
  title-slide.html        title slide template
  math.lua, mathjax-config.js   formulas with the bundled MathJax
  check.lua               mandatory front-matter check (project filter)
assets/
  fonts/inter/            Inter (OFL), used by the slides and by matplotlib
  logos/                  CERN and FCC logos
  mathjax/                MathJax 3 single-file build (Apache 2.0)
  branding/               official PowerPoint templates, git-ignored
src/talktools/            plotting styles (matplotlib, plotly) and the `talk` command
talks/<date>-<name>/      one directory per talk with its index.qmd, git-ignored
demo/                     style gallery
```

To change the look: colour tokens are in `_extensions/talk/theme.scss` (mirror colour changes in
`src/talktools/palettes.py`), layout and typography in `_extensions/talk/base.scss`.

## Notes

- Offline: fonts, logos and MathJax are local. Formulas are typeset by the bundled MathJax 3
  (`assets/mathjax/`, SVG output) through `math.lua`. Setting `html-math-method` in the front matter
  switches to Quarto's rendering of that method; `mathjax` and `katex` then load from a CDN when the
  deck opens, and only `mathml` works offline.
- Quarto's own plotly output loads plotly.js, MathJax, require.js and jQuery from CDNs. `talktools.use()`
  replaces it in cells by output that carries plotly.js along (`src/talktools/_plotly.py`). Other HTML
  output of a cell (a pandas table, a widget) still makes Quarto add require.js and jQuery from a CDN.
- `talk render` warns if the deck is not standalone and lists what it loads from the network or from
  files outside it: scripts, stylesheets, images, frames, media, slide backgrounds, CSS fonts and imports.
    - Single HTML: Quarto embeds remote resources during the render, so only what it could not embed is
      listed (a background video never is).
    - `--folder` and `--zip`: all remote resources are listed, and files outside the folder, like an
      image from outside the talk directory.
    - Not seen: what a script loads once the deck is open (Quarto's MathJax and KaTeX, plotly map tiles).
- Logos: the CERN logo is the SVG from the CERN design guidelines site; `fcc-full-navy.png` and
  `fcc-full-white.png` come from fcc.web.cern.ch, the compact `fcc-blue.png` / `fcc-white.png` from the
  official FCC PowerPoint template. The formats use the white variants (`talk-brand` in
  `_extension.yml`), and the blue ones in the footer of slides with a light background colour;
  `fcc-full-navy.png` is not used at present. Their use is subject to the respective
  logo guidelines.
