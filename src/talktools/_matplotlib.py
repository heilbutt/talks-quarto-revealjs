from functools import cache
from pathlib import Path

import matplotlib as mpl
from cycler import cycler
from matplotlib import font_manager

from talktools._paths import FONT_DIR
from talktools.palettes import palette

BASE_STYLE = Path(__file__).with_name('base.mplstyle')

# slide content area of the talk formats (width/height in _extension.yml), at 96 px per inch
SLIDE_WIDTH = 1440 / 96
SLIDE_HEIGHT = 810 / 96


@cache
def register_fonts() -> None:
    """Make the bundled fonts known to matplotlib, no system installation needed."""
    for path in sorted(FONT_DIR.glob('*.ttf')):
        font_manager.fontManager.addfont(path)


def style(name: str) -> dict:
    """rcParams of a talk style, e.g. for ``plt.rc_context(talktools.style('cern-light'))``."""
    p = palette(name)
    register_fonts()
    rc = dict(mpl.rc_params_from_file(BASE_STYLE, use_default_template=False))
    rc.update(
        {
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
            # the figure colour shows through; transparent also where savefig(transparent=True) does not apply (inline backend)
            'axes.facecolor': 'none',
            'savefig.facecolor': p.bg,
            'legend.labelcolor': p.fg,
        }
    )
    return rc


def figsize(width: float = 0.6, height: float = 0.6) -> tuple[float, float]:
    """Figure size in inches, given as fractions of the slide content area."""
    return (width * SLIDE_WIDTH, height * SLIDE_HEIGHT)
