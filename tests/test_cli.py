
from typer.testing import CliRunner

from sapri.cli import app

runner = CliRunner()


def test_start():
    result = runner.invoke(app, ["start"])

    assert result.exit_code == 0
    assert "SAPRI" in result.output


def test_status():
    result = runner.invoke(app, ["status"])

    assert result.exit_code == 0
    assert "Python" in result.output


def test_doctor():
    result = runner.invoke(app, ["doctor"])

    assert result.exit_code == 0
    assert "Python" in result.output
