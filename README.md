# Talks

Infrastructure for my CERN, FCC and Yachting Club CERN presentations.

Stack: [Quarto](https://quarto.org/), [reveal.js](https://revealjs.com/), optionally for plotting: [Matplotlib](https://matplotlib.org/), [Plotly](https://plotly.com/). Built with help from [Claude Code](https://claude.com/product/claude-code).

Table of contents: <!-- Auto-generated using "Markdown All in One" Code extension -->
- [Talks](#talks)
  - [Setup](#setup)
  - [Working on a talk](#working-on-a-talk)
    - [Building](#building)
    - [Previewing](#previewing)
  - [Deck and slide conventions](#deck-and-slide-conventions)
    - [Front matter](#front-matter)
    - [Several authors and affiliations](#several-authors-and-affiliations)
    - [Slide title](#slide-title)
    - [Sections and eyebrows](#sections-and-eyebrows)
    - [Sources](#sources)
    - [Hide footer or logo](#hide-footer-or-logo)
    - [Custom background](#custom-background)
    - [Other formatting](#other-formatting)
  - [Slide layout](#slide-layout)
    - [Geometry](#geometry)
    - [Colors](#colors)
  - [Plots](#plots)
    - [Matplotlib and fragments](#matplotlib-and-fragments)
    - [Plotly](#plotly)
  - [Repository](#repository)
  - [Offline support](#offline-support)
  - [References](#references)


## Setup

Easiest with [uv](https://docs.astral.sh/uv/) (personal opinion!), other package managers are of course possible. All dependies come from [PyPI](https://pypi.org/).

```sh
uv sync
```

This creates `.venv` with the plotting package and Quarto (`quarto-cli`), which
brings Jupyter for the `{python}` cells. Nothing is installed system-wide.

For a system Quarto, replace `quarto-cli` by `jupyter` in the `quarto` dependency group of `pyproject.toml`.

## Working on a talk

A talk is a directory `talks/<name>/` (git-ignored) with an `index.qmd`: copy an earlier talk, a demo from `demo/`,
or start from the front matter below. Work in that directory:

```sh
mkdir -p talks/2027-07-14-potato-harvest
cd talks/2027-07-14-potato-harvest
uv run talk preview           # live preview in the browser, re-rendered on every save
uv run talk build             # -> 2027-07-14-potato-harvest.html (single file, all embedded) and .pdf
uv run talk build --folder    # -> folder 2027-07-14-potato-harvest/ (HTML next to its resources) and .pdf
uv run talk build --zip       # -> that folder as 2027-07-14-potato-harvest.zip, and .pdf
uv run talk build --no-pdf    # without the PDF, can be combined with --folder or --zip
```

Options after `--` are passed to Quarto. For example: `uv run talk preview -- --port 4000 --no-browser`.

### Building

Output is named after the talk directory by default. Both commands take another source than `index.qmd` as
  argument. The output is then named after that file.

The `--folder` output opens in a browser as it is (`<name>/<name>.html`). `--folder` replaces the folder of an earlier build and stops if the name is taken by something else.

The `--zip` output is a compressed version of the `--folder` output.

The PDF has one page per slide, printed from the HTML by a Chromium-based browser. Browsers are defined in `TALK_BROWSER` constant.

### Previewing

`talk preview` is a thin wrapper around `quarto preview`, which writes `index.html` and `index_files/`. Stop it before `talk build` to avoid conflicts.

## Deck and slide conventions

`demo/` is a style gallery of the formats: `uv run quarto render demo`.

### Front matter

```yaml
---
title: "Potato budget of the canteen"
subtitle: "How many potatoes are enough?"                   # optional, title slide
author: Hermann Pommerenke
short-author: H. Pommerenke                                 # optional, footer
institute: CERN                                             # optional, title slide
event: "International Potato Appreciation Conference 2027"  # optional, title slide and footer
short-event: "IPAC 2027"                                    # optional, footer instead of event
date: 2027-06-14
format: talk-revealjs+fcc                                   # talk-revealjs+cern | talk-revealjs+fcc | talk-revealjs+ycc
---
```

- `title`, `author`, `date` and `format` are mandatory. The render stops with a list of the missing properties or when the format is mistyped (`_extensions/talk/check.lua`).
- Everything else is optional. What is left out (or left empty) is not shown, the rest of the layout stays as it is.
- The footer bar shows logo (not `+ycc`), author, event (if there is one), date and slide number.
- `+cern` format: title slide, section slides, and the footer bar are on the accent colour with white logos.
- `+fcc` format is the same as `+cern` format plus the FCC logo (title slide and footer) and the ring on the title slide.
- `+ycc` format (Yachting Club CERN) has the colours and layout of the `+cern` format, with white title and section slides for the red logo. Footer bar has no logo. YCC logo is in the top right corner of every non-title slide.

### Several authors and affiliations

In the frontmatter:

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

- Affiliations are numbered in order of first appearance and linked to the authors by superscripts. No numbers if all authors share one affiliation.
- `institute` instead of `affiliations` is shown as written, without numbers.
- `author: [R. Östi, G. Nocchi]` works as well.
- Lines break between authors only and balanced in length. The list is set in smaller font size from 9 and from 17 authors on.

### Slide title

`## Slide title` (level 2 heading) starts a slide.

### Sections and eyebrows

`# Section` (level 1 heading) starts a section and inserts a section slide on the accent color (`+ycc`: white, with footer bar and logo).

The title of the current `# Section` is placed above headline of its slides. Before the first section the line stays empty, so headlines do not jump. A deck without sections has no eyebrows and no space is reserved (`+ycc`: the space is kept, so the content starts below the logo).

Switch off eyebrows completely with `section-eyebrow: false`.

### Sources

`[Image: Mashing Collaboration, CERN]{.source}` (or a `::: {.source}` block) anywhere on a slide puts the text, as written, in muted type of figure caption size above the footer. Several sources share the line.

### Hide footer or logo

Use `{footer="false"}` on a heading to drop the footer bar, `{logo="false"}` to drop the logo in the corner (`+ycc`).

The headline keeps its place and width without the logo. A slide without headline has no such clearance: its content starts beside the logo.

### Custom background

`{background-color="..."}` sets a slide background, also possible on a section (`# ...`) heading.

Text, muted text, hairlines and the tint behind inline code follow the background, dark or light. The footer bar takes the background colour of the slide, with dark text and logos on a light background.

### Other formatting

Links are underlined and turn to the second accent colour under the pointer.

Helper classes for manual formatting:
- `.accent`: main accent to draw attention
- `.alert`: accent 2 and bold, to *really* draw attention
- `.muted`: e.g. less important side info
- `.small`: it's small
- `.box`: box to summarize key message

## Slide layout

### Geometry

The slide is the whole 16:9 page, 1600 x 900 px, also in the PDF. All lengths in px:

```
   0 ┌────────────────────────────────────────────────────┐
     │                         40                         │
  40 │      ┌──────────────────────────────────────┐      │
     │      │ SECTION EYEBROW                      │      │  20, 12 to headline
     │      │ Headline                             │      │
     │      │                                      │      │
     │  80  │       content area 1440 x 784        │  80  │
     │      │      = talktools.figsize(1, 1)       │      │
     │      │                                      │      │
     │      │                                      │      │
 824 │      └──────────────────────────────────────┘      │
     │                         16                         │
 840 ├────────────────────────────────────────────────────┤
     │       logo  Author | Event | Date          n       │  60 (logo 44, 2x8 pad)
 900 └────────────────────────────────────────────────────┘
     0     80                                   1520  1600
```

- Eyebrow takes 32 px of the content height.
- Source takes 32 px: the content then ends at 792 and the source line sits at 808 to 832.
- Eyebrow and footer both have 16 px font size(`$talk-small-font-size`).
- Sources and all captions both vae (about) 20 px (`$talk-caption-font-size`).
- Footer bar spans the page width. In a window that is not 16:9 it runs on to the window edges.
- `+ycc`: the footer bar has no logo but keeps its height. The logo in the corner is 135 px high (15 % of the page, `$talk-slide-logo-height`), 20 px from the top and 40 px from the right edge, so it ends at 155, just above the content below a one-line headline. Eyebrow and headline end 24 px left of it.
- Ritle slide has no footer and a 40 px margin at the bottom as well.

To modify the dimensions:
- Modify `_extensions/talk/base.scss` to set the dimensions
- Set `width`/`height` in `_extension.yml` to repeat the page size
- Set `SLIDE_WIDTH`/`SLIDE_HEIGHT` in `src/talktools/_matplotlib.py` to the content area so figures get the correct reference dimensions.

### Colors

To change the look:
- Color tokens are in `_extensions/talk/theme.scss`.
- Mirror color changes in `src/talktools/palettes.py`.
- Mirror layout and typography in `_extensions/talk/base.scss`.

## Plots

Figures can be made directly in `{python}` cells of the talk. They are run by the Python in `.venv` (`#| echo: false` hides the code, examples in `demo/_content.qmd`). Alternatively, import `talktools` into scripts to save them in matching style.

- Styles are named like the formats, `cern`, `fcc` and `ycc` (same colors).
- In a cell within a `.qmd` file, `talktools.use()` automatically uses the style of the talk.
- In a script specify the format: `talktools.use('fcc')`.
- Color cycle starts from the brand hues and is checked for colour-blind separation and contrast on the slide background. It has seven entries, so facet or label directly beyond that.

### Matplotlib and fragments

```python
import talktools
import matplotlib.pyplot as plt

talktools.use()  # defaults in the style of the talk's format, otherwise specify
fig, ax = plt.subplots(figsize=talktools.figsize(0.8, 0.6))  # fractions of the content area
...
talktools.save(fig, 'figures/potatoes')  # in a script -> figures/potatoes.svg
```

- `talktools.style()` returns the rcParams for `plt.rc_context(...)`, `talktools.palette()` the colours.
- The default figure size is `talktools.figsize()`, 0.6 of the content width and height.
- Figures are transparent SVG. Include saved figures with `![Caption](figures/potatoes.svg)`.

Fragments:
- [pyfragments](https://github.com/maurosilber/pyfragments) reveals parts of a matplotlib figure one click at a time.
- Give the artists `gid='.fragment-<n>'` (including legend entries), close the figure and end the cell with `pyfragments.svg.animate(fig)`. 
- The PDF shows the slide once with all fragments.

### Plotly

- `fig.show()` in a cell draws an interactive figure, styled by `talktools.use()`. 
- Default size is that of the matplotlib figures; set `width` and `height` in slide pixels in `update_layout`.
- The first plotly figure of a deck *must be in a cell that shows its output*. `plotly.js` is inlined there once, adds about 4.9 MB to the deck.

## Repository

```
_quarto.yml                     project config, front-matter check
_extensions/talk/               one extension with formats and styles
  _extension.yml                reveal options shared by the formats, per-format the logos
  theme.scss, base.scss         color tokens, layout, typography
  fcc.scss                      FCC logo sizes and the decorative ring
  talk.lua, talk.js             footer, slide logo, title fields, section slides, eyebrow, sources
  title-slide.html              title slide template
  math.lua, mathjax-config.js   formulas with the bundled MathJax
  check.lua                     front-matter check (project filter)
assets/
  fonts/inter/                  Inter font (OFL), used by the slides and matplotlib
  logos/                        CERN, FCC and YCC logos
  mathjax/                      MathJax 3 single-file build (Apache 2.0)
src/talktools/                  plotting styles (matplotlib, plotly), and `talk` command
tests/                          pytest suite for talktools
talks/<date>-<name>/            one directory per talk with its index.qmd, git-ignored
demo/                           style gallery
```

### Development

```bash
uv run pytest                   # unit tests, a few seconds
uv run pytest -m build          # only the end-to-end build of a throwaway talk (slow, needs Quarto); PDF only with TALK_BROWSER set
uv run ruff check               # lint
uv run ruff format              # format
uv run ty check                 # type check
```

## Offline support

- Fonts, logos and MathJax are local.
- Formulas are typeset by the bundled MathJax 3 (`assets/mathjax/`, SVG output) through `math.lua`. Setting `html-math-method` in the front matter switches to Quarto's rendering of that method; `mathjax` and `katex` then load from a CDN when the deck opens, and only `mathml` works offline.
- Quarto's own plotly output loads plotly.js, MathJax, require.js and jQuery from CDNs. `talktools.use()` replaces it in cells by output that carries plotly.js along (`src/talktools/_plotly.py`). Other HTML output of a cell (e.g. pandas table, widgets) still makes Quarto add require.js and jQuery from a CDN.
- `talk build` warns if the deck is not standalone and lists what it loads from a CDN: scripts, stylesheets, images (also `srcset` and SVG `<image>`/`<use>`), frames, media, slide backgrounds, CSS fonts and imports (also in `style` attributes).
    - Single HTML: Quarto embeds remote resources during the render, so only what it could not embed is listed (e.g. a background video is never embedded).
    - `--folder` and `--zip`: all remote resources and files outside the folder are listed.
    - Not seen: what a script loads once the deck is open (e.g. Quarto's MathJax and KaTeX, plotly map tiles).

## References

Logo usage is subject to the respective logo guidelines.

- CERN logo: SVG from the [CERN design guidelines](https://design-guidelines.web.cern.ch/) site
- Large FCC logos: PNGs from [FCC website](https://fcc.web.cern.ch)
- Compact FCC logos: from the [official FCC PowerPoint template](https://twiki.cern.ch/twiki/bin/view/FCC/TemplatesDocumentTools). The formats use the white variants 
- YCC logo: PNG of the Yachting Club CERN roundel, 649 x 649 px

Note on the FCC logos:
- SVG versions traced from the original PNGs. The ring fades with the angle like CSS `conic-gradient`, not supported in SVG. Workaround: fade is a small bitmap of the gradient, cut to the ring by a clip path. All edges are vector.
- WEBP are versions: lossless, scaled down from the originals to 300 px per inch in the PDF (96 slide pixels per inch, so 3.125 times the slide pixels).
