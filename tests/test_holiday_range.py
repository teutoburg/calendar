import re
from datetime import date

from calendar_app.calendar_gen import HTMLCalendarWithWeekNumbers
from calendar_app.holidays_loader import UniversityHoliday


def markers(month, *holidays, public_holidays=None):
    """Return (first day, number of days, name) of each marker in a 2026 month."""
    cal = HTMLCalendarWithWeekNumbers(
        public_holidays=public_holidays,
        university_holidays=list(holidays),
    )
    found = re.findall(
        r'(\d+)<span class="holiday-range" style="--days: (\d+)">(.*?)</span></td>',
        cal.formatmonth(2026, month),
    )
    return [(int(day), int(n_days), name) for day, n_days, name in found]


def test_range_within_week():
    uh = UniversityHoliday("Break", date(2026, 4, 22), date(2026, 4, 24))
    assert markers(4, uh) == [(22, 3, "Break")]


def test_range_across_months_is_split_by_week_and_month():
    uh = UniversityHoliday("Break", date(2026, 3, 28), date(2026, 4, 8))
    assert markers(3, uh) == [(28, 2, "Break"), (30, 2, "Break")]
    assert markers(4, uh) == [(1, 5, "Break"), (6, 3, "Break")]


def test_single_day_has_no_marker():
    uh = UniversityHoliday("Day off", date(2026, 4, 15), date(2026, 4, 15))
    assert markers(4, uh) == []


def test_adjacent_ranges_get_separate_markers():
    first = UniversityHoliday("One", date(2026, 4, 20), date(2026, 4, 21))
    second = UniversityHoliday("Two", date(2026, 4, 22), date(2026, 4, 24))
    assert markers(4, first, second) == [(20, 2, "One"), (22, 3, "Two")]


def test_public_holiday_does_not_interrupt_marker():
    uh = UniversityHoliday("Break", date(2026, 4, 6), date(2026, 4, 8))
    public = {date(2026, 4, 6): "Ostermontag"}
    assert markers(4, uh, public_holidays=public) == [(6, 3, "Break")]
