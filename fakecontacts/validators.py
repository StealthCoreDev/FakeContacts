"""Single validation layer for CLI, web and bot requests."""
from __future__ import annotations

import re

from .constants import FORMATS, MAX_CLI
from .countries import COUNTRIES
from .models import RequestOptions
from .themes import all_themes
from .utils import ascii_digits

E164_RE = re.compile(r"^\+\d{8,15}$")


def validate_country(code: str) -> str:
    if code not in COUNTRIES:
        raise ValueError(f"Unknown country: {code!r}")
    return code


def validate_theme(theme: str) -> str:
    if theme not in all_themes():
        raise ValueError(f"Unknown theme: {theme!r}")
    return theme


def validate_gender(gender: str) -> str:
    if gender not in ("m", "f", "any"):
        raise ValueError("gender must be m / f / any")
    return gender


def validate_operator(country: str, operator: str) -> str:
    country_data = COUNTRIES[country]
    if operator != "all" and operator not in country_data.groups:
        raise ValueError(f"Unknown operator for {country_data.name}: {operator!r}")
    return operator


def validate_mode(mode: str) -> str:
    if mode not in ("random", "range"):
        raise ValueError("mode must be random or range")
    return mode


def validate_format(fmt: str) -> str:
    if fmt not in FORMATS:
        raise ValueError(f"Unknown format: {fmt}")
    return fmt


def validate_formats(expression: str) -> list[str]:
    formats = list(FORMATS) if expression == "all" else [
        part.strip() for part in expression.split(",")]
    for fmt in formats:
        validate_format(fmt)
    return formats


def parse_count(raw: object, maximum: int) -> int:
    try:
        count = int(ascii_digits(str(raw)))
    except (TypeError, ValueError):
        raise ValueError("count must be a number.") from None
    if not 1 <= count <= maximum:
        raise ValueError(f"count must be 1..{maximum:,}")
    return count


def validate_range(country: str, operator: str,
                   start: str, end: str) -> tuple[str, str]:
    country_data = COUNTRIES[country]
    prefix = country_data.prefix_for_operator(operator)
    tail_len = country_data.nsn_len - len(prefix)
    start_text = ascii_digits(str(start or ""))
    end_text = ascii_digits(str(end or ""))
    if not (start_text.isdigit() and end_text.isdigit()):
        raise ValueError("start/end must be digits.")
    if len(start_text) != tail_len or len(end_text) != tail_len:
        raise ValueError(
            f"start/end must be exactly {tail_len} digits "
            f"(without prefix {prefix}).")
    if int(start_text) > int(end_text):
        raise ValueError("start must be <= end.")
    if int(end_text) - int(start_text) + 1 > MAX_CLI:
        raise ValueError(f"Range too large (max {MAX_CLI:,}).")
    for nsn in (prefix + start_text, prefix + end_text):
        if not country_data.is_valid_nsn(nsn):
            raise ValueError(country_data.range_error(nsn))
    return start_text, end_text


def build_request(country: str, count: int, *,
                  theme: str = "real", gender: str = "any",
                  operator: str = "all", mode: str = "random",
                  start: str | None = None,
                  end: str | None = None) -> RequestOptions:
    country = validate_country(str(country))
    theme = validate_theme(str(theme))
    gender = validate_gender(str(gender))
    operator = validate_operator(country, str(operator))
    mode = validate_mode(str(mode))
    if mode == "random" and count <= 0:
        raise ValueError("count must be greater than zero.")
    return RequestOptions(country, count, theme, gender, operator, mode,
                          start, end)
