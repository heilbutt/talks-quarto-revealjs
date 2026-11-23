"""Plotting styles that match the Quarto talk formats (cern-light, cern-dark and their cern-fcc-* variants).

Example:

    import talktools

    talktools.use('cern-dark')  # matplotlib defaults
    fig, ax = plt.subplots(figsize=talktools.figsize(0.6, 0.55))
    ...
    talktools.save(fig, 'figures/potatoes')  # -> figures/potatoes.svg
"""

from pathlib import Path

import matplotlib as mpl

from talktools._matplotlib import figsize, register_fonts, style
from talktools.palettes import PALETTES, Palette, palette

__all__ = ['PALETTES', 'Palette', 'figsize', 'palette', 'register_fonts', 'save', 'style', 'use']


def use(name: str) -> Palette:
    """Make a talk style the matplotlib default; returns its palette."""
    mpl.rcParams.update(style(name))
    return palette(name)


def save(fig, path: str | Path, formats: tuple[str, ...] = ('svg',), **kwargs) -> list[Path]:
    """Save a matplotlib figure for a slide, once per entry of ``formats`` (extra keyword arguments go to ``savefig``)."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    written = [path.with_suffix(f'.{fmt}') for fmt in formats]
    for target in written:
        fig.savefig(target, **kwargs)
    return written
