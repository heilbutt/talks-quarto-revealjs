from pathlib import Path

import pytest

from talktools.cli import external_references, srcset_urls

URL = 'https://example.org/x.png'


def scan(folder: Path, body: str, *, embedded: bool = False) -> list[str]:
    html = folder / 'deck.html'
    html.write_text(f'<!doctype html><html><body>{body}</body></html>', encoding='utf-8')
    return external_references(html, None if embedded else folder)


@pytest.mark.parametrize(
    'body',
    [
        f'<img src="{URL}">',
        f'<section data-src="{URL}"></section>',
        f'<video poster="{URL}"></video>',
        f'<section data-background-image="{URL}"></section>',
        f'<section data-background-video="{URL}"></section>',
        f'<section data-background-iframe="{URL}"></section>',
        f'<link rel="stylesheet" href="{URL}">',
        f'<object data="{URL}"></object>',
        f'<img srcset="{URL} 2x">',
        f'<picture><source srcset="{URL} 800w"></picture>',
        f'<svg><image href="{URL}"/></svg>',
        f'<svg><image xlink:href="{URL}"/></svg>',
        f'<svg><use href="{URL}"/></svg>',
        f'<div style="background-image: url({URL})"></div>',
        f'<style>body {{ background: url({URL}) }}</style>',
        f'<style>body {{ background: url( "{URL}" ) }}</style>',
        f"<style>@import '{URL}';</style>",
        f'<style>@import url({URL});</style>',
        f'<script type="module">import {{ x }} from "{URL}";</script>',
    ],
)
def test_reported(tmp_path, body):
    assert scan(tmp_path, body) == [URL]


@pytest.mark.parametrize(
    'body',
    [
        f'<a href="{URL}">link</a>',
        f'<div data="{URL}"></div>',
        '<img src="data:image/png;base64,AAAA">',
        '<iframe src="about:blank"></iframe>',
        '<link rel="stylesheet" href="#theme">',
        f'<p>url({URL})</p>',
        '<svg><use href="#icon"/></svg>',
        '<div style="color: red"></div>',
    ],
)
def test_not_reported(tmp_path, body):
    assert scan(tmp_path, body) == []


def test_embedded_reports_local_paths(tmp_path):
    (tmp_path / 'img.png').touch()
    body = f'<img src="img.png"><img src="data:image/png;base64,AAAA"><img src="{URL}">'
    assert scan(tmp_path, body, embedded=True) == [URL, 'img.png']


@pytest.mark.parametrize(
    ('reference', 'reported'),
    [
        ('img.png', False),
        ('sub/my%20file.png', False),
        ('img.png?v=1#top', False),
        ('missing.png', True),
        ('../outside.png', True),
        (URL, True),
        ('//example.org/x.png', True),
    ],
)
def test_folder(tmp_path, reference, reported):
    folder = tmp_path / 'deck'
    (folder / 'sub').mkdir(parents=True)
    for file in (folder / 'img.png', folder / 'sub' / 'my file.png', tmp_path / 'outside.png'):
        file.touch()
    assert scan(folder, f'<img src="{reference}">') == ([reference] if reported else [])


def test_css_files_in_folder(tmp_path):
    css = tmp_path / 'site_libs' / 'theme' / 'theme.css'
    css.parent.mkdir(parents=True)
    css.write_text("@import 'https://fonts.example.org/font.css';\nh1 { background: url(local.png) }", encoding='utf-8')
    assert scan(tmp_path, '') == ['https://fonts.example.org/font.css']


def test_sorted_and_unique(tmp_path):
    body = '<img src="https://b.org/1"><img src="https://a.org/1"><img src="https://b.org/1"><style>url(https://a.org/1)</style>'
    assert scan(tmp_path, body) == ['https://a.org/1', 'https://b.org/1']


def test_srcset_in_folder(tmp_path):
    (tmp_path / 'small.png').touch()
    assert scan(tmp_path, '<img srcset="small.png 1x, large.png 2x">') == ['large.png']


@pytest.mark.parametrize(
    ('srcset', 'urls'),
    [
        ('a.png', ['a.png']),
        ('a.png 1x, b.png 2x', ['a.png', 'b.png']),
        ('a.png 100w,b.png 200w', ['a.png', 'b.png']),
        ('a.png, b.png', ['a.png', 'b.png']),
        ('a.png,b.png', ['a.png,b.png']),  # one URL, as in the browser
        ('data:image/png;base64,AAAA 1x, b.png 2x', ['data:image/png;base64,AAAA', 'b.png']),
        (' ,, ', []),
    ],
)
def test_srcset_urls(srcset, urls):
    assert srcset_urls(srcset) == urls
