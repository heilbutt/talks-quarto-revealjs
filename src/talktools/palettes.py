"""Colours of the talk themes.

The ink colours mirror the tokens in ``_extensions/<style>/theme.scss`` (the cern-fcc-* formats reuse
them); change them in both places.
The ``cycle`` is the categorical colour order for plots. Each one starts from the brand hues and was
checked against its slide background for colour-vision-deficiency separation and >= 3:1 contrast,
so keep the order and do not cycle past the last entry.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Palette:
    name: str
    dark: bool
    bg: str
    fg: str
    muted: str
    rule: str
    surface: str
    heading: str
    accent: str
    accent2: str
    cycle: tuple[str, ...]


PALETTES = {
    p.name: p
    for p in (
        Palette(
            name='cern-light',
            dark=False,
            bg='#ffffff',
            fg='#20242c',
            muted='#667085',
            rule='#e2e5ec',
            surface='#f3f5fa',
            heading='#0033a0',
            accent='#0033a0',
            accent2='#e15e32',
            cycle=('#1347b5', '#e05d31', '#019eaf', '#7b3072', '#c28409', '#db7099', '#038002'),
        ),
        Palette(
            name='cern-dark',
            dark=True,
            bg='#0b1226',
            fg='#e8ecf4',
            muted='#8d97ad',
            rule='#232c47',
            surface='#141c36',
            heading='#ffffff',
            accent='#8fb0ff',
            accent2='#61c4d3',
            cycle=('#5089fd', '#e46135', '#0ea1b3', '#914587', '#bf8100', '#d16790', '#018301'),
        ),
    )
}


def palette(style: str) -> Palette:
    """Return the palette of a talk style ('cern-light' or 'cern-dark')."""
    try:
        return PALETTES[style]
    except KeyError:
        raise ValueError(f'unknown style {style!r}, choose from {sorted(PALETTES)}') from None
