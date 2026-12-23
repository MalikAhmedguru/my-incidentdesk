import pytest

from incidentdesk import __version__
from incidentdesk.cli import main


def test_version_prints_package_version_and_exits(capsys):
    with pytest.raises(SystemExit) as exc:
        main(["--version"])

    assert exc.value.code == 0
    captured = capsys.readouterr()
    assert captured.out == f"incidentdesk {__version__}\n"
    assert captured.err == ""


def test_command_is_still_required(capsys):
    with pytest.raises(SystemExit) as exc:
        main([])

    assert exc.value.code == 2
    assert "required" in capsys.readouterr().err
