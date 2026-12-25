import calendar
import locale
from contextlib import nullcontext

import pytest

from calendar_app.calendar_gen import resolve_locale


@pytest.fixture
def installed(monkeypatch):
    """Set of locale names that this fake system has installed."""
    names = set()

    def different_locale(name):
        if name not in names:
            raise locale.Error("unsupported locale setting")
        return nullcontext()

    monkeypatch.setattr(calendar, "different_locale", different_locale)
    return names


def test_prefers_name_as_given(installed):
    installed.update({"de_AT", "de_AT.UTF-8"})
    assert resolve_locale("de_AT") == "de_AT"


def test_falls_back_to_utf8(installed):
    installed.add("de_AT.UTF-8")
    assert resolve_locale("de_AT") == "de_AT.UTF-8"


def test_explicit_encoding_has_no_fallback(installed):
    installed.add("de_AT.UTF-8")
    with pytest.raises(locale.Error):
        resolve_locale("de_AT.ISO8859-1")


def test_not_installed_raises(installed):
    with pytest.raises(locale.Error):
        resolve_locale("de_AT")
