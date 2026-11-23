"""`talk` command: live preview and final render of a talk.

Run it in the directory of a talk, e.g. `uv run talk preview` and `uv run talk render`.
"""

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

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

# `talk preview` renders the talk through a link of this name, which keeps its output
# (quarto_preview.html, quarto_preview_files/) apart from the files of `talk render`.
# Quarto names the resource directory after the source file, whatever the output is called,
# and does not preview a file whose name starts with an underscore.
PREVIEW = 'quarto_preview'


def fail(message: str):
    sys.exit(f'talk: {message}')


def quarto_command(*args: str) -> list[str]:
    # the second lookup finds the Quarto of the project environment when `talk` runs without `uv run`
    executable = shutil.which('quarto') or shutil.which('quarto', path=str(Path(sys.executable).parent))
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


def remove(path: Path) -> None:
    if path.is_dir() and not path.is_symlink():
        shutil.rmtree(path)
    else:
        path.unlink(missing_ok=True)


def cmd_preview(args: argparse.Namespace, quarto_args: list[str]) -> None:
    qmd = find_source(args.file)
    link = qmd.with_name(f'{PREVIEW}.qmd')
    if link.exists() and not link.is_symlink():
        fail(f'{link.name} is in the way, `talk preview` needs that name for itself')
    link.unlink(missing_ok=True)
    link.symlink_to(qmd.name)
    process = subprocess.Popen(quarto_command('preview', link.name, *quarto_args), cwd=qmd.parent)
    try:
        process.wait()
    except KeyboardInterrupt:
        # Ctrl-C reaches Quarto as well, let it shut down
        process.wait()
    finally:
        for path in (link, link.with_suffix('.html'), link.with_name(f'{PREVIEW}_files')):
            remove(path)
    # Quarto ends with 130 on Ctrl-C, which is the regular way to stop the preview
    sys.exit(0 if process.returncode in (0, 130) else process.returncode)


def cmd_render(args: argparse.Namespace, quarto_args: list[str]) -> None:
    qmd = find_source(args.file)
    browser = find_browser() if args.pdf else None
    # index.qmd is named after its directory, so the files of different talks can be told apart
    name = qmd.parent.name if qmd.name == 'index.qmd' else qmd.stem
    html = qmd.with_name(f'{name}.html')
    options = ['--output', html.name]
    if args.standalone:
        options += ['-M', 'embed-resources:true']
    result = subprocess.run(quarto_command('render', qmd.name, *options, *quarto_args), cwd=qmd.parent, check=False)
    if result.returncode != 0:
        sys.exit(result.returncode)
    if browser:
        pdf = html.with_suffix('.pdf')
        print_pdf(browser, html, pdf)
        print(f'Output created: {pdf.name}')


def main() -> None:
    parser = argparse.ArgumentParser(
        prog='talk',
        description='Live preview and final render of a talk, run in the directory of the talk.',
        epilog='Options after `--` go to Quarto, e.g. `talk preview -- --port 4000 --no-browser`.',
    )
    commands = parser.add_subparsers(dest='command', required=True)

    preview = commands.add_parser('preview', help=f'live preview in the browser, rendered to {PREVIEW}.html and {PREVIEW}_files/')
    preview.set_defaults(run=cmd_preview)

    render = commands.add_parser('render', help='render to <directory name>.html and .pdf, self-contained')
    render.add_argument('--no-pdf', dest='pdf', action='store_false', help='only write the HTML file')
    render.add_argument('--no-standalone', dest='standalone', action='store_false', help='keep the resources next to the HTML file, in index_files/')
    render.set_defaults(run=cmd_render)

    for command in (preview, render):
        command.add_argument('file', nargs='?', help='source of the talk, index.qmd by default')

    argv, quarto_args = sys.argv[1:], []
    if '--' in argv:
        split = argv.index('--')
        argv, quarto_args = argv[:split], argv[split + 1 :]
    args = parser.parse_args(argv)
    args.run(args, quarto_args)
