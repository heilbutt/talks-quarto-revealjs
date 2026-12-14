"""Plotting styles that match the Quarto talk formats.

Example:

    import talktools

    # matplotlib and plotly defaults in the style of the talk; in a script use('cern'), use('fcc') or use('ycc')
    talktools.use()
    fig, ax = plt.subplots(figsize=talktools.figsize(0.6, 0.55))
    ...
    talktools.save(fig, 'figures/potatoes')  # -> figures/potatoes.svg, or let a {python} cell show it
"""

import os
from pathlib import Path

import matplotlib as mpl

from talktools._matplotlib import figsize, register_fonts, style
from talktools.palettes import PALETTES, Palette, current_style, palette

__all__ = ['PALETTES', 'Palette', 'current_style', 'figsize', 'palette', 'register_fonts', 'save', 'style', 'use']


def use(name: str | None = None) -> Palette:
    """Make a talk style ('cern', 'fcc', 'ycc') the matplotlib and plotly default; returns its palette.
    In a {python} cell of a talk the style follows the format of the talk, elsewhere it is 'cern'."""
    from talktools._plotly import use as use_plotly

    name = name or current_style()
    mpl.rcParams.update(style(name))
    cell = 'QUARTO_EXECUTE_INFO' in os.environ  # in a {python} cell of a talk, not in a script or a notebook
    if cell:
        # figures as talktools.save() writes them. inline backend would crop and fill in the figure color
        from matplotlib_inline.backend_inline import set_matplotlib_formats

        set_matplotlib_formats('svg', bbox_inches=None, facecolor='none')
    use_plotly(name, offline=cell)
    return palette(name)


def save(fig, path: str | Path, formats: tuple[str, ...] = ('svg',), **kwargs) -> list[Path]:
    """Save a matplotlib figure for a slide, once per entry of `formats`.
    Extra keyword arguments go to `savefig`."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    written = [path.with_suffix(f'.{fmt}') for fmt in formats]
    for target in written:
        fig.savefig(target, **kwargs)
    return written
