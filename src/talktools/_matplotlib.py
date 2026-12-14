from functools import cache
from pathlib import Path

import matplotlib as mpl
from cycler import cycler
from matplotlib import font_manager

from talktools.palettes import palette

BASE_STYLE = Path(__file__).with_name('base.mplstyle')


def _find_root() -> Path:
    for parent in Path(__file__).resolve().parents:
        if (parent / '_quarto.yml').exists():
            return parent
    raise RuntimeError(
        'talktools must be installed in editable mode from the talks repository (automatically with `uv sync`)'
    )


FONT_DIR = _find_root() / 'assets' / 'fonts' / 'inter'

# content area of the slides ($talk-content-width/-height in _extensions/talk/base.scss), at 96 px per inch
SLIDE_WIDTH = 1440 / 96
SLIDE_HEIGHT = 784 / 96


@cache
def register_fonts() -> None:
    """Make the bundled fonts known to matplotlib, no system installation needed."""
    for path in sorted(FONT_DIR.glob('*.ttf')):
        font_manager.fontManager.addfont(path)


def figsize(width: float = 0.6, height: float = 0.6) -> tuple[float, float]:
    """Figure size in inches, given as fractions of the slide content area."""
    return (width * SLIDE_WIDTH, height * SLIDE_HEIGHT)


def style(name: str | None = None) -> dict:
    """rcParams of a talk style, e.g. for ``plt.rc_context(talktools.style())``."""
    p = palette(name)
    register_fonts()
    rc = dict(mpl.rc_params_from_file(BASE_STYLE, use_default_template=False))
    rc.update(
        {
            'figure.figsize': figsize(),
            'axes.prop_cycle': cycler(color=p.cycle),
            'text.color': p.fg,
            'axes.labelcolor': p.fg,
            'axes.titlecolor': p.fg,
            'axes.edgecolor': p.muted,
            'xtick.color': p.muted,
            'ytick.color': p.muted,
            'xtick.labelcolor': p.fg,
            'ytick.labelcolor': p.fg,
            'grid.color': p.rule,
            'figure.facecolor': p.bg,
            # the figure colour shows through;
            # transparent also where savefig(transparent=True) does not apply (inline backend)
            'axes.facecolor': 'none',
            'savefig.facecolor': p.bg,
            'legend.labelcolor': p.fg,
        }
    )
    return rc
