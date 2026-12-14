"""Colours of the talk formats.

A style is named like the format it belongs to: `cern` for `talk-revealjs+cern`, `fcc` for
`talk-revealjs+fcc`, `ycc` for `talk-revealjs+ycc` (see `_extensions/talk/_extension.yml`).
The ink colours mirror the tokens in `_extensions/talk/theme.scss`, change them in both places.
The `cycle` is the categorical colour order for plots.
"""

import json
import os
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Palette:
    bg: str
    fg: str
    muted: str
    rule: str
    surface: str
    heading: str
    accent: str
    accent2: str
    cycle: tuple[str, ...]


CERN = Palette(
    bg='#ffffff',
    fg='#20242c',
    muted='#667085',
    rule='#e2e5ec',
    surface='#f3f5fa',
    heading='#385cb4',
    accent='#385cb4',
    accent2='#e15e32',
    cycle=('#1347b5', '#e05d31', '#019eaf', '#7b3072', '#c28409', '#db7099', '#038002'),
)

# one per format; the FCC and YCC formats share the theme of the CERN one
PALETTES = {'cern': CERN, 'fcc': CERN, 'ycc': CERN}
DEFAULT = 'cern'


def current_style() -> str:
    """The style of the talk that is being rendered, in a {python} cell of it; 'cern' anywhere else."""
    info = os.environ.get('QUARTO_EXECUTE_INFO')
    if info:
        try:
            target = json.loads(Path(info).read_text(encoding='utf-8'))['format']['identifier']['target-format']
        except (OSError, ValueError, KeyError, TypeError):
            target = ''
        # talk-revealjs+fcc -> fcc
        for modifier in str(target).split('+')[1:]:
            if modifier in PALETTES:
                return modifier
    return DEFAULT


def palette(style: str | None = None) -> Palette:
    """Return the palette of a style ('cern', 'fcc', 'ycc'), by default of the talk that is being rendered."""
    style = style or current_style()
    try:
        return PALETTES[style]
    except KeyError:
        raise ValueError(f'unknown style {style!r}, choose from {sorted(PALETTES)}') from None
