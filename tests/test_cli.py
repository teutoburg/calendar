import pytest

from calendar_app.cli import main


def test_missing_holidays_file_exits_with_error(tmp_path, capsys):
    missing = tmp_path / "nope.yaml"
    output = tmp_path / "out.html"

    with pytest.raises(SystemExit) as excinfo:
        main(["2026", "--holidays", str(missing), "-o", str(output)])

    assert excinfo.value.code == 2
    assert str(missing) in capsys.readouterr().err
    assert not output.exists()
