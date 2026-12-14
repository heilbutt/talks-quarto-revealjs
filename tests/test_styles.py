"""Plotting styles: in sync with the SCSS of the talk formats, and accepted by matplotlib and plotly."""

import dataclasses
import json
import re
from pathlib import Path

import matplotlib as mpl
import plotly.io as pio
import pytest
from matplotlib import font_manager
from matplotlib.figure import Figure

import talktools
from talktools._matplotlib import FONT_DIR, SLIDE_HEIGHT, SLIDE_WIDTH
from talktools.palettes import PALETTES

EXTENSION = Path(__file__).resolve().parents[1] / '_extensions' / 'talk'

# Palette field -> SCSS token in theme.scss; `cycle` has no counterpart
TOKENS = {
    'bg': 'talk-bg',
    'fg': 'talk-fg',
    'muted': 'talk-muted',
    'rule': 'talk-rule',
    'surface': 'talk-surface',
    'heading': 'talk-heading',
    'accent': 'talk-accent',
    'accent2': 'talk-accent-2',
}


def scss(filename: str, name: str) -> str:
    """Value of `$name` in an SCSS file, with references to other variables of the file resolved."""
    text = (EXTENSION / filename).read_text(encoding='utf-8')
    found = re.search(rf'^\${re.escape(name)}:\s*([^;]+?)(?:\s*!default)?;', text, re.MULTILINE)
    if not found:
        pytest.fail(f'${name} not found in {filename}')
    return re.sub(r'\$([\w-]+)', lambda ref: scss(filename, ref[1]), found[1])


def px(value: str) -> int:
    """`900px` or `1600px - 2 * 80px`, as far as base.scss needs it."""
    if found := re.fullmatch(r'(\d+)px', value):
        return int(found[1])
    if found := re.fullmatch(r'(\d+)px - (\d+) \* (\d+)px', value):
        return int(found[1]) - int(found[2]) * int(found[3])
    pytest.fail(f'cannot evaluate {value!r}')


def test_palette_fields_mapped():
    assert {f.name for f in dataclasses.fields(talktools.Palette)} - set(TOKENS) == {'cycle'}


# all formats share the colours of theme.scss, fcc.scss adds none
@pytest.mark.parametrize('name', sorted(PALETTES))
@pytest.mark.parametrize(('field', 'token'), TOKENS.items())
def test_palette_matches_theme_scss(name, field, token):
    assert getattr(PALETTES[name], field).lower() == scss('theme.scss', token).lower()


def test_slide_size_matches_base_scss():
    assert SLIDE_WIDTH * 96 == px(scss('base.scss', 'talk-content-width')) == 1440
    assert SLIDE_HEIGHT * 96 == px(scss('base.scss', 'talk-content-height')) == 784


def test_every_format_has_a_palette():
    # regex rather than PyYAML, which is not a dependency
    text = (EXTENSION / '_extension.yml').read_text(encoding='utf-8')
    formats = set(re.findall(r'^\s+revealjs\+(\w+):', text, re.MULTILINE))
    assert formats == {'cern', 'fcc', 'ycc'}
    assert formats <= set(PALETTES)


def test_current_style_outside_quarto(monkeypatch):
    monkeypatch.delenv('QUARTO_EXECUTE_INFO', raising=False)
    assert talktools.current_style() == 'cern'
    assert talktools.palette() is PALETTES['cern']


def execute_info(target: str) -> str:
    return json.dumps({'format': {'identifier': {'target-format': target}}})


@pytest.mark.parametrize(
    ('content', 'expected'),
    [
        (execute_info('talk-revealjs+fcc'), 'fcc'),
        (execute_info('talk-revealjs+ycc'), 'ycc'),
        (execute_info('html'), 'cern'),
        ('{"format": {}}', 'cern'),
        ('[]', 'cern'),
        ('not json', 'cern'),
        (None, 'cern'),  # no file
    ],
)
def test_current_style_in_quarto(monkeypatch, tmp_path, content, expected):
    info = tmp_path / 'execute-info.json'
    if content is not None:
        info.write_text(content, encoding='utf-8')
    monkeypatch.setenv('QUARTO_EXECUTE_INFO', str(info))
    assert talktools.current_style() == expected
    assert talktools.palette() is PALETTES[expected]


def test_palette_unknown():
    with pytest.raises(ValueError, match=r"'nope'.*\['cern', 'fcc', 'ycc'\]"):
        talktools.palette('nope')


def test_figsize():
    assert talktools.figsize() == pytest.approx((0.6 * SLIDE_WIDTH, 0.6 * SLIDE_HEIGHT))
    assert talktools.figsize(1, 1) == pytest.approx((15, 784 / 96))
    assert talktools.figsize(0.5, 0.25) == pytest.approx((7.5, 784 / 96 / 4))


@pytest.mark.parametrize('name', sorted(PALETTES))
def test_style_is_valid_rc(name):
    with mpl.rc_context(talktools.style(name)):  # validates every entry
        assert tuple(mpl.rcParams['figure.figsize']) == pytest.approx(talktools.figsize())
        assert mpl.rcParams['axes.prop_cycle'].by_key()['color'] == list(PALETTES[name].cycle)


def test_register_fonts():
    talktools.register_fonts()
    bundled = {Path(f.fname) for f in font_manager.fontManager.ttflist if f.name == 'Inter'}
    assert set(FONT_DIR.glob('*.ttf')) <= bundled


@pytest.fixture
def plotly_defaults():
    template, renderer, templates = pio.templates.default, pio.renderers.default, set(pio.templates)
    yield
    pio.templates.default, pio.renderers.default = template, renderer
    for name in set(pio.templates) - templates:
        del pio.templates[name]


@pytest.mark.usefixtures('plotly_defaults')
def test_use(monkeypatch):
    monkeypatch.delenv('QUARTO_EXECUTE_INFO', raising=False)  # a script, not a {python} cell
    renderer = pio.renderers.default
    with mpl.rc_context():
        assert talktools.use('fcc') is PALETTES['fcc']
        assert mpl.rcParams['text.color'] == PALETTES['fcc'].fg
    assert pio.templates.default == 'talk'
    assert pio.renderers.default == renderer


def test_save(tmp_path):
    fig = Figure(figsize=(1, 1))  # no pyplot, nothing to close
    fig.add_subplot().plot([0, 1])
    written = talktools.save(fig, tmp_path / 'figures' / 'line', formats=('svg', 'png'))
    assert written == [tmp_path / 'figures' / 'line.svg', tmp_path / 'figures' / 'line.png']
    assert all(path.stat().st_size > 0 for path in written)
