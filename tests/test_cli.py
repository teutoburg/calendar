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


@pytest.mark.parametrize(
    ("locale", "message"),
    [
        ("xx_XX", "Locale 'xx_XX' is not installed"),
        # Always installed, but has no country to look up holidays for
        ("C", "No public holidays available for locale 'C'"),
    ],
)
def test_unusable_locale_exits_with_error(locale, message, tmp_path, capsys):
    output = tmp_path / "out.html"

    with pytest.raises(SystemExit) as excinfo:
        main(["2026", "-l", locale, "-o", str(output)])

    assert excinfo.value.code == 2
    assert message in capsys.readouterr().err
    assert not output.exists()
