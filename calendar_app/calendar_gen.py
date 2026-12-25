# -*- coding: utf-8 -*-

import calendar
import locale as locale_lib
from datetime import date, timedelta
from io import StringIO

from more_itertools import first_true

from calendar_app.holidays_loader import UniversityHoliday, expand_university_holidays


def resolve_locale(locale: str) -> str:
    """Return the name under which the locale is installed on this system.

    Python expands a name without encoding to a legacy one (de_AT becomes
    de_AT.ISO8859-1), but many systems only have the UTF-8 variant.
    Raises locale.Error if neither is installed.
    """
    candidates = [locale]
    if "." not in locale and "@" not in locale:
        candidates.append(f"{locale}.UTF-8")

    for candidate in candidates:
        try:
            with calendar.different_locale(candidate):
                return candidate
        except locale_lib.Error:
            continue
    raise locale_lib.Error(f"locale '{locale}' is not installed on this system")


class HTMLCalendarWithWeekNumbers(calendar.LocaleHTMLCalendar):
    cssclasses = [
        "mon", "tue", "wed", "thu", "fri",
        "sat weekend", "sun weekend",
    ]
    cssclass_noday = "noday"
    cssclass_month = "month"
    cssclass_year_head = "hidden"

    def __init__(
        self,
        locale: str = "de_AT",
        public_holidays: dict[date, str] | None = None,
        university_holidays: list[UniversityHoliday] | None = None,
    ):
        super().__init__(locale=resolve_locale(locale))
        self._public_holidays: dict[date, str] = public_holidays or {}
        self._university_holidays: list[UniversityHoliday] = university_holidays or []
        self._uni_lookup = expand_university_holidays(self._university_holidays)
        self._current_year = 0
        self._current_month = 0

    def formatweekheader(self) -> str:
        headers = "".join(self.formatweekday(wd) for wd in self.iterweekdays())
        return f"<tr><th class=\"weeknumber\">&nbsp;</th>{headers}</tr>\n"

    def formatday(self, day: int, weekday: int) -> str:
        if day == 0:
            return f'<td class="{self.cssclass_noday}">&nbsp;</td>'

        css_classes = [self.cssclasses[weekday]]
        label_html = ""
        marker_html = ""

        d = date(self._current_year, self._current_month, day)

        if d in self._uni_lookup:
            css_classes.append("holiday-uni")
            marker_html = self._format_range_marker(d)

        if d in self._public_holidays:
            css_classes.append("holiday-public")
            label_html = (
                f'<span class="holiday-label">{self._public_holidays[d]}</span>'
            )
        elif d in self._uni_lookup:
            uh = self._uni_lookup[d]
            if uh.start == uh.end:
                label_html = (
                    f'<span class="holiday-label">{uh.name}</span>'
                )

        cls = " ".join(css_classes)
        return f'<td class="{cls}">{label_html}{day}{marker_html}</td>'

    def formatweek(
        self,
        theweek: list[tuple[int, int]],
        theyear: int = 0,
        themonth: int = 0,
    ) -> str:
        with StringIO() as stream:
            for day, weekday in theweek:
                stream.write(self.formatday(day, weekday))
                stream.write("\n")
            week_html = stream.getvalue()

        week_number: int | str
        try:
            week_number = self._get_weeknumber(theweek, theyear, themonth)
        except ValueError:
            week_number = "&nbsp;"

        return (
            f"<tr>\n"
            f"<td class=\"weeknumber\">{week_number}</td>\n"
            f"{week_html}</tr>\n"
        )

    def _format_range_marker(self, d: date) -> str:
        """Marker for a multi-day university holiday, spanning its days this week.

        Only the first of those days carries the marker, other days return "".
        """
        uh = self._uni_lookup[d]
        if uh.start == uh.end:
            return ""

        # Consecutive days of this holiday within the same week and month
        def continues(day: date) -> bool:
            return (
                day.month == d.month
                and day.isocalendar().week == d.isocalendar().week
                and self._uni_lookup.get(day) is uh
            )

        one_day = timedelta(days=1)
        if continues(d - one_day):
            return ""
        n_days = 1
        while continues(d + n_days * one_day):
            n_days += 1

        return (
            f'<span class="holiday-range" style="--days: {n_days}">{uh.name}</span>'
        )

    def formatmonthname(
        self,
        theyear: int,
        themonth: int,
        withyear: bool = True,
    ) -> str:
        monthrow = super().formatmonthname(theyear, themonth, withyear=withyear)
        monthrow = monthrow.replace("colspan=\"7\"", "colspan=\"8\"")
        return monthrow

    def formatmonth(
        self,
        theyear: int,
        themonth: int,
        withyear: bool = True,
    ) -> str:
        self._current_year = theyear
        self._current_month = themonth
        with StringIO() as stream:
            stream.write(f"<table class=\"{self.cssclass_month}\">\n")
            stream.write(
                "<colgroup><col class=\"weeknumber-col\"><col span=\"7\"></colgroup>\n"
            )
            stream.write(
                self.formatmonthname(theyear, themonth, withyear=withyear)
            )
            stream.write("\n")
            stream.write(self.formatweekheader())
            stream.write("\n")
            for week in self.monthdays2calendar(theyear, themonth):
                stream.write(self.formatweek(week, theyear, themonth))
            stream.write("</table>\n")
            out = stream.getvalue()
        return out

    def generate_pages(
        self,
        year: int,
        start_month: int = 1,
        end_month: int = 12,
        css_path: str = "calendar.css",
    ) -> str:
        with StringIO() as stream:
            stream.write("<!DOCTYPE html>\n<html>\n<head>\n")
            stream.write("<meta charset=\"utf-8\">\n")
            stream.write(f"<title>Calendar {year}</title>\n")
            stream.write(f"<link rel=\"stylesheet\" href=\"{css_path}\">\n")
            stream.write("</head>\n<body>\n")
            for month in range(start_month, end_month + 1):
                stream.write(self.formatmonth(year, month))
                stream.write("\n")
            stream.write("</body>\n</html>\n")
            return stream.getvalue()

    @staticmethod
    def _get_weeknumber(
        theweek: list[tuple[int, int]],
        theyear: int,
        themonth: int,
    ) -> int:
        if theyear == 0 or themonth == 0:
            raise ValueError("need year and month for weeknumber")

        theday = first_true(day for day, _ in theweek)
        return date(theyear, themonth, theday).isocalendar().week
