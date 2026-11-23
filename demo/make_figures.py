"""Figures of the style gallery: run with `uv run python demo/make_figures.py`."""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

import talktools

FIGURES = Path(__file__).parent / 'figures'

temperature = np.linspace(5, 300, 600)
# variety, resonant oven temperature, peak crispiness, quality factor
potatoes = [('Charlotte', 60, 1.0, 12), ('Agria', 110, 0.7, 25), ('Bintje', 170, 0.5, 40), ('King Edward', 240, 0.35, 60)]


def crispiness(t, t0, peak, q):
    return peak / (1 + 1j * q * (t / t0 - t0 / t))


for name in talktools.PALETTES:
    talktools.use(name)

    fig, ax = plt.subplots(figsize=talktools.figsize(0.8, 0.62))
    for variety, t0, peak, q in potatoes:
        ax.plot(temperature, crispiness(temperature, t0, peak, q).real, label=rf'{variety}, $T_\mathrm{{r}} = {t0}$ °C, $Q = {q}$')
    ax.set(xlabel='Oven temperature (°C)', ylabel=r'Crispiness Re $K$ (a.u.)', title='Roast potato resonances', xlim=(0, 300))
    ax.legend()
    talktools.save(fig, FIGURES / f'{name}-lines')
    plt.close(fig)
