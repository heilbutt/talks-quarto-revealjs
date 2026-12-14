import argparse

import pytest

from talktools import cli


@pytest.fixture
def run(monkeypatch):
    """Runs `talk` with the given arguments, returns the command that ran with its arguments."""
    calls = []
    # main() looks the commands up when it is called, so the module globals can be replaced
    for name in ('cmd_preview', 'cmd_build'):
        monkeypatch.setattr(cli, name, lambda args, quarto_args, name=name: calls.append((name, args, quarto_args)))

    def talk(*argv: str) -> tuple[str, argparse.Namespace, list[str]]:
        monkeypatch.setattr('sys.argv', ['talk', *argv])
        cli.main()
        [call] = calls
        return call

    return talk


def test_preview_defaults(run):
    command, args, quarto_args = run('preview')
    assert command == 'cmd_preview'
    assert args.file is None
    assert quarto_args == []


def test_build_with_quarto_args(run):
    command, args, quarto_args = run('build', '--no-pdf', 'talk.qmd', '--', '--port', '4000', '--no-browser')
    assert command == 'cmd_build'
    assert (args.pdf, args.folder, args.zip, args.file) == (False, False, False, 'talk.qmd')
    assert quarto_args == ['--port', '4000', '--no-browser']


def test_build_defaults(run):
    _, args, quarto_args = run('build', '--zip')
    assert (args.pdf, args.folder, args.zip, args.file) == (True, False, True, None)
    assert quarto_args == []


@pytest.mark.parametrize('argv', [('build', '--folder', '--zip'), (), ('preview', '--port', '4000')])
def test_usage_error(run, argv):
    with pytest.raises(SystemExit) as exit_info:
        run(*argv)
    assert exit_info.value.code == 2


def test_fail():
    with pytest.raises(SystemExit, match=r'^talk: something went wrong$'):
        cli.fail('something went wrong')


def test_find_source(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with pytest.raises(SystemExit, match=r'^talk: index\.qmd not found'):
        cli.find_source(None)
    with pytest.raises(SystemExit, match=r'^talk: talk\.qmd not found'):
        cli.find_source('talk.qmd')
    (tmp_path / 'talk.qmd').touch()
    assert cli.find_source('talk.qmd') == (tmp_path / 'talk.qmd').resolve()
