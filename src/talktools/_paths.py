from pathlib import Path


def _find_root() -> Path:
    for parent in Path(__file__).resolve().parents:
        if (parent / '_quarto.yml').exists():
            return parent
    raise RuntimeError('talktools must be installed in editable mode from the talks repository (automatically with `uv sync`)')


ROOT = _find_root()
FONT_DIR = ROOT / 'assets' / 'fonts' / 'inter'
