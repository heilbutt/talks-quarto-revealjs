"""`talk` command: live preview and final build of a talk.

Run it in the directory of a talk, e.g. `uv run talk preview` and `uv run talk build`.
For outputs, `<name>` is the name of the directory for `index.qmd`, else the name of the source file.
"""

import argparse
import contextlib
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from html.parser import HTMLParser
from pathlib import Path
from typing import NoReturn
from urllib.parse import unquote, urlsplit

from talktools._pdf import print_pdf

# Chromium-based browsers that can print the deck to PDF, first match wins
BROWSERS = (
    '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
    '/Applications/Chromium.app/Contents/MacOS/Chromium',
    '/Applications/Brave Browser.app/Contents/MacOS/Brave Browser',
    '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge',
    'google-chrome',
    'chromium',
    'chromium-browser',
    'brave-browser',
    'microsoft-edge',
)

# when browser opens a deck, it loads: the files of these attributes and of srcset lists,
# and in scripts, styles and style attributes the URLs of CSS url() and @import and of module imports
ATTRIBUTES = ('src', 'data-src', 'poster', 'data-background-image', 'data-background-video', 'data-background-iframe')
TAG_ATTRIBUTES = (
    ('link', 'href'),
    ('object', 'data'),
    # SVG
    ('image', 'href'),
    ('image', 'xlink:href'),
    ('use', 'href'),
    ('use', 'xlink:href'),
)
IMPORTS = re.compile(r"""(?:url\(\s*["']?|@import\s+["']?|\bimport\b[^"';]{0,200}?["'])(https?://[^"')\s]+)""")
SRCSET_URL = re.compile(r'[\s,]*(\S+)')

# cells run in the Python of `talk`, also when it is started without `uv run`
ENV = {'QUARTO_PYTHON': sys.executable, **os.environ}


def fail(message: str) -> NoReturn:
    sys.exit(f'talk: {message}')


def quarto_command(*args: str) -> list[str]:
    # the Quarto of the project environment, also when `talk` runs without `uv run`, else one on the PATH
    executable = shutil.which('quarto', path=str(Path(sys.executable).parent)) or shutil.which('quarto')
    if executable is None:
        fail('quarto not found, run `uv sync` or install Quarto')
    return [executable, *args]


def find_source(name: str | None) -> Path:
    path = Path(name or 'index.qmd')
    if not path.is_file():
        fail(f'{path} not found, run `talk` in the directory of a talk or name its .qmd file')
    return path.resolve()


def find_browser() -> str:
    candidates = (os.environ['TALK_BROWSER'],) if os.environ.get('TALK_BROWSER') else BROWSERS
    for candidate in candidates:
        executable = candidate if Path(candidate).is_file() else shutil.which(candidate)
        if executable:
            return executable
    fail('no Chromium-based browser found for the PDF export, set TALK_BROWSER to its executable or pass --no-pdf')


def srcset_urls(srcset: str) -> list[str]:
    """URLs of a srcset list, e.g. `a.png 1x, b.png 2x`. As in the HTML spec, a URL runs to the next whitespace
    (commas included, as in data: URLs) less trailing commas, which end its candidate; else its descriptors do."""
    urls = []
    position = 0
    while match := SRCSET_URL.match(srcset, position):
        url, position = match[1], match.end()
        if url.endswith(','):
            url = url.rstrip(',')
        else:
            comma = srcset.find(',', position)
            position = len(srcset) if comma < 0 else comma
        if url:
            urls.append(url)
    return urls


class References(HTMLParser):
    def __init__(self):
        super().__init__()
        self.found = set()

    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if not value:
                continue
            if key in ATTRIBUTES or (tag, key) in TAG_ATTRIBUTES:
                self.found.add(value)
            elif key == 'srcset':
                self.found.update(srcset_urls(value))
            elif key == 'style':
                self.found.update(IMPORTS.findall(value))

    def handle_data(self, data):
        if self.lasttag in ('script', 'style'):
            self.found.update(IMPORTS.findall(data))


def external_references(html: Path, folder: Path | None) -> list[str]:
    """What the deck loads from the network or from files outside its folder.
    This keeps a talk from being standalone (nothing for single embedded HTML file)."""
    parser = References()
    parser.feed(html.read_text(encoding='utf-8', errors='replace'))
    parser.close()
    for css in folder.rglob('*.css') if folder else ():
        parser.found.update(IMPORTS.findall(css.read_text(encoding='utf-8', errors='replace')))

    def included(reference: str) -> bool:
        if reference.startswith(('data:', 'about:', '#')):
            return True
        parts = urlsplit(reference)
        if folder is None or parts.scheme or parts.netloc:
            return False
        file = (folder / unquote(parts.path)).resolve()
        return file.is_relative_to(folder.resolve()) and file.exists()

    return sorted(reference for reference in parser.found if not included(reference))


def cmd_preview(args: argparse.Namespace, quarto_args: list[str]) -> None:
    qmd = find_source(args.file)
    process = subprocess.Popen(quarto_command('preview', qmd.name, *quarto_args), cwd=qmd.parent, env=ENV)
    try:
        process.wait()
    except KeyboardInterrupt:
        # Ctrl-C reaches Quarto as well, let it shut down
        process.wait()
    # Quarto ends with 130 on Ctrl-C, which is the regular way to stop the preview
    sys.exit(0 if process.returncode in (0, 130) else process.returncode)


def cmd_build(args: argparse.Namespace, quarto_args: list[str]) -> None:
    qmd = find_source(args.file)
    browser = find_browser() if args.pdf else None
    # index.qmd is named after its directory, so the files of different talks can be told apart
    name = qmd.parent.name if qmd.name == 'index.qmd' else qmd.stem
    folder = qmd.with_name(name)
    if args.folder and folder.exists() and not (folder / f'{name}.html').is_file():
        fail(f'{folder} is in the way, it is not the output of an earlier `talk build --folder`')

    def quarto_render(*options: str) -> None:
        result = subprocess.run(
            quarto_command('render', qmd.name, *options, *quarto_args), cwd=qmd.parent, env=ENV, check=False
        )
        if result.returncode != 0:
            sys.exit(result.returncode)

    with tempfile.TemporaryDirectory() as tmp:
        if args.folder or args.zip:
            # Quarto renders next to the source and then moves the HTML, <source>_files/ and the resources it found
            # to the output directory. The HTML gets its name there: next to the source, <name>.html
            # may be the single HTML of another build.
            output = f'{name}.unpacked.html'
            quarto_render('--output', output, '--output-dir', tmp)
            with contextlib.suppress(OSError):
                qmd.with_name(f'{qmd.stem}_files').rmdir()  # left behind when empty
            staged = next(Path(tmp).rglob(output))
            html = staged.rename(staged.with_name(f'{name}.html'))
            problems = external_references(html, html.parent)
            if args.zip:
                target = qmd.with_name(f'{name}.zip')
                with zipfile.ZipFile(target, 'w', zipfile.ZIP_DEFLATED) as archive:
                    for file in sorted(html.parent.rglob('*')):
                        archive.write(file, Path(name, file.relative_to(html.parent)))
            else:
                if folder.exists():
                    shutil.rmtree(folder)
                shutil.move(html.parent, folder)
                html, target = folder / html.name, folder
            print(f'Output created: {target.name}{"/" if args.folder else ""}')
        else:
            html = qmd.with_name(f'{name}.html')
            quarto_render('--output', html.name, '-M', 'embed-resources:true')
            problems = external_references(html, None)
        if problems:
            print('talk: WARNING, the deck is not standalone, it loads:', *problems, sep='\n  ', file=sys.stderr)
        if browser:
            pdf = qmd.with_name(f'{name}.pdf')
            print_pdf(browser, html, pdf)
            print(f'Output created: {pdf.name}')


def main() -> None:
    parser = argparse.ArgumentParser(
        prog='talk',
        description='Live preview and final build of a talk, run in the directory of the talk. '
        '<name> is the name of that directory for index.qmd, else the name of the source file.',
        epilog='Options after `--` go to Quarto, e.g. `talk preview -- --port 4000 --no-browser`.',
    )
    commands = parser.add_subparsers(dest='command', required=True)

    preview = commands.add_parser('preview', help='live preview in the browser (quarto preview)')
    preview.set_defaults(run=cmd_preview)

    build = commands.add_parser('build', help='build a single <name>.html with all resources embedded, and <name>.pdf')
    form = build.add_mutually_exclusive_group()
    form.add_argument(
        '--folder',
        action='store_true',
        help='instead of the single HTML, write a folder <name>/ with the HTML and its resources',
    )
    form.add_argument('--zip', action='store_true', help='instead of the single HTML, write that folder as <name>.zip')
    build.add_argument('--no-pdf', dest='pdf', action='store_false', help='skip the PDF')
    build.set_defaults(run=cmd_build)

    for command in (preview, build):
        command.add_argument('file', nargs='?', help='source of the talk, index.qmd by default')

    argv, quarto_args = sys.argv[1:], []
    if '--' in argv:
        split = argv.index('--')
        argv, quarto_args = argv[:split], argv[split + 1 :]
    args = parser.parse_args(argv)
    args.run(args, quarto_args)
