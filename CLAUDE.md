# Calendar Project — Developer Notes

## Project Overview
Printable HTML calendar generator with week numbers, public/university holiday support, and CLI interface. Outputs A4-landscape-optimized HTML that can be printed to PDF.

## Project Structure
```
calendar_app/
    __init__.py           # Re-exports HTMLCalendarWithWeekNumbers
    calendar_gen.py       # Core calendar class (extends LocaleHTMLCalendar)
    holidays_loader.py    # Public holidays (via `holidays` pkg) + university holidays (YAML)
    cli.py                # argparse CLI, exposed as the `calendar-app` command
    __main__.py           # Enables `python -m calendar_app`
calendar.css              # Stylesheet (linked by generated HTML, not embedded)
tests/
    test_weeknumber.py    # Week number calculation + formatmonthname bug fix test
    test_holiday_range.py # Markers for multi-day university holidays
    test_holidays.py      # Holiday loading, expansion, public holiday lookup
    test_locale.py        # Locale lookup with UTF-8 fallback
    test_cli.py           # CLI error handling
test_holidays.yaml        # Example university holidays file
pyproject.toml            # Poetry project config, incl. `calendar-app` entry point
poetry.lock               # Locked dependency versions
```

## Usage
```bash
poetry install                                        # First-time setup
poetry run calendar-app 2026                          # Full year, default locale de_AT
poetry run calendar-app 2026 -m 3 6                   # March through June
poetry run calendar-app 2026 --holidays holidays.yaml # With university holidays
poetry run calendar-app 2026 -o output.html -l de_DE  # Custom output + locale
```

## Key Design Decisions

### Holiday System
- **Public holidays**: Derived automatically from locale using the `holidays` package. Country code is extracted from the locale string (e.g. `de_AT` → `AT`).
- **University holidays**: Loaded from an optional YAML file. Two formats: single `date:` or `start:`/`end:` range.
- **Range display**: Multi-day university holidays get one `<span class="holiday-range">` per week, placed in the first affected day's cell. It is absolutely positioned and stretched over the affected days via the `--days` CSS variable (line = border, so it prints even without background graphics). Single-day university holidays get an inline label like public holidays.

### Locale Lookup
- Python expands `de_AT` to `de_AT.ISO8859-1`, which many systems don't have. `resolve_locale()` in `calendar_gen.py` therefore falls back to `de_AT.UTF-8`.

### CSS Shading Hierarchy (cascade order, lightest → strongest)
1. `.holiday-uni` — `#f0f0f0` (lightest)
2. `.weekend` — `#e0e0e0`
3. `.holiday-public` — `#c0c0c0` (strongest)

A public holiday on a weekend correctly gets the darkest shade because `.holiday-public` is declared last in CSS.

### Calendar Table Layout
- 8 columns: 1 week-number column (2em, set via `<col>` because `table-layout: fixed` only looks at `<col>`/first row) + 7 day columns
- `table-layout: fixed` for consistent column sizing
- In print, `table.month` has a fixed height (A4 landscape minus `@page` margins); week rows share the leftover space equally. If you change the `@page` size or margin, update that height too.
- `colspan="8"` on month name header (was a bug — originally said 8 but the `.replace()` result wasn't assigned)

## Dependencies
- `more-itertools` — `first_true` for finding the first real day in a week
- `holidays` — public holiday data by country
- `pyyaml` — parsing university holiday YAML files
- `pytest` (dev) — unit tests

## Running Tests
```bash
poetry run pytest -v
```

## Previous State
The project was originally a single `print_calendar.py` script with hardcoded year (2026), locale (`de_AT`), and output filename (`caltest.html`). It was restructured into the `calendar_app` package and `print_calendar.py` was deleted. The original feature wishlist (margins, holidays, shading, CLI, CSS cleanup, unit tests) has been fully implemented; its `TODO.md` was removed. Track new work as GitHub issues.

## Notes
- Requires Python 3.13+ (see `pyproject.toml`).
- Use Poetry for everything: `poetry add` for dependencies, `poetry run` for commands. Don't `pip install` directly.
