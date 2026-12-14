"""End-to-end `talk build` of a throwaway talk, slow and deselected by default: run with `pytest -m build`.

The talk is built in a copy of the Quarto project (_quarto.yml, _extensions/, assets/) in a temporary directory,
so the outputs never touch the user's own builds. The PDF is only built when TALK_BROWSER is set.
"""

import base64
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

import pytest

from talktools.cli import external_references

ROOT = Path(__file__).resolve().parents[1]
BIN = Path(sys.executable).parent
TALK = BIN / 'talk'
# lookup of talktools.cli.quarto_command, without its sys.exit
QUARTO = shutil.which('quarto', path=str(BIN)) or shutil.which('quarto')
NAME = 'talk'

SOURCE = """\
---
title: "Build test"
author: Test Author
date: 2027-01-01
format: talk-revealjs+cern
---

```{python}
#| include: false
import matplotlib.pyplot as plt
import talktools

talktools.use()
```

## A figure

```{python}
fig, ax = plt.subplots(figsize=talktools.figsize(0.4, 0.4))
ax.plot([0, 1, 2], [0, 1, 4])
```
"""

pytestmark = [
    pytest.mark.build,
    pytest.mark.skipif(QUARTO is None or not TALK.is_file(), reason='quarto or `talk` not found, run `uv sync`'),
]


@pytest.fixture(scope='module')
def talk_dir():
    # a copy of the project: Quarto only finds the extension for files in project.render (talks/**/*.qmd),
    # and talks/ of the repository holds the user's talks
    with tempfile.TemporaryDirectory(prefix='talk-build-') as tmp:
        project = Path(tmp)
        shutil.copy(ROOT / '_quarto.yml', project)
        for folder in ('_extensions', 'assets'):
            shutil.copytree(ROOT / folder, project / folder, ignore=shutil.ignore_patterns('.DS_Store', 'branding'))
        path = project / 'talks' / 'build-test'
        path.mkdir(parents=True)
        (path / f'{NAME}.qmd').write_text(SOURCE, encoding='utf-8')
        yield path


def build(talk_dir: Path, *options: str) -> None:
    result = subprocess.run(
        [str(TALK), 'build', f'{NAME}.qmd', *options],
        cwd=talk_dir,
        capture_output=True,
        text=True,
        timeout=600,
        check=False,
    )
    assert result.returncode == 0, f'talk build failed:\n{result.stdout}\n{result.stderr}'
    assert 'not standalone' not in result.stderr, result.stderr


def test_build_single_html(talk_dir):
    build(talk_dir, '--no-pdf')
    html = talk_dir / f'{NAME}.html'
    assert html.is_file()
    assert external_references(html, None) == []
    # the matplotlib figure, embedded like the logos
    images = re.findall(r'data:image/svg\+xml;base64,([A-Za-z0-9+/=]+)', html.read_text(encoding='utf-8'))
    assert any(b'matplotlib' in base64.b64decode(image) for image in images)


def test_build_folder(talk_dir):
    build(talk_dir, '--folder', '--no-pdf')
    assert (talk_dir / NAME / f'{NAME}.html').is_file()
    assert not (talk_dir / f'{NAME}_files').exists()


def test_build_zip(talk_dir):
    build(talk_dir, '--zip', '--no-pdf')
    with zipfile.ZipFile(talk_dir / f'{NAME}.zip') as archive:
        assert f'{NAME}/{NAME}.html' in archive.namelist()


@pytest.mark.skipif(
    not os.environ.get('TALK_BROWSER'),
    reason='set TALK_BROWSER to a Chromium-based browser that works headless to test the PDF',
)
def test_build_pdf(talk_dir):
    build(talk_dir)
    pdf = talk_dir / f'{NAME}.pdf'
    assert pdf.read_bytes().startswith(b'%PDF')
