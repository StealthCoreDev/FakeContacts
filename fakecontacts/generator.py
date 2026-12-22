"""Contact generation for random and sequential number modes."""
from __future__ import annotations

from collections.abc import Iterator
from random import Random

from .constants import log
from .countries import COUNTRIES
from .models import Contact, Country, RequestOptions
from .themes import THEMES, concrete_themes
from .utils import make_rng
from .validators import validate_range


def _feminize_russian(surname: str) -> str:
    if surname.endswith("sky"):
        return surname[:-3] + "skaya"
    if surname.endswith(("ov", "ev", "in", "yn")):
        return surname + "a"
    return surname


def _make_name(country: Country, theme: str, gender: str,
               rng: Random) -> tuple[str, str, str]:
    if theme == "real":
        chosen_gender = gender if gender in ("m", "f") else rng.choice(("m", "f"))
        first = rng.choice(country.male if chosen_gender == "m" else country.female)
        last = rng.choice(country.surnames)
        if country.code == "ru" and chosen_gender == "f":
            last = _feminize_russian(last)
        return first, last, chosen_gender
    full_name = rng.choice(THEMES[theme]["pool"])
    parts = full_name.rsplit(" ", 1)
    first, last = (parts[0], parts[1]) if len(parts) == 2 else (full_name, "")
    return first, last, "x"


def _range_numbers(country: Country, operator: str,
                   start: str | None, end: str | None) -> Iterator[str]:
    start_text, end_text = validate_range(country.code, operator,
                                          start or "", end or "")
    prefix = country.prefix_for_operator(operator)
    tail_len = country.nsn_len - len(prefix)
    for value in range(int(start_text), int(end_text) + 1):
        yield prefix + str(value).zfill(tail_len)


def _random_numbers(country: Country, count: int, operator: str,
                    unique: bool, rng: Random, progress: bool) -> Iterator[str]:
    prefixes = country.prefixes_for(operator)
    if not unique:
        for _ in range(count):
            yield country.random_nsn(rng.choice(prefixes), rng)
        return

    capacity = country.capacity(operator)
    if count > capacity:
        log.warning("Only %d unique numbers available; count reduced.", capacity)
        count = capacity
    seen: set[str] = set()
    step = max(count // 10, 1)
    while len(seen) < count:
        nsn = country.random_nsn(rng.choice(prefixes), rng)
        if nsn in seen:
            continue
        seen.add(nsn)
        if progress and count >= 5000 and len(seen) % step == 0:
            log.info("  ... %d/%d", len(seen), count)
        yield nsn


def iter_contacts(
    options: RequestOptions, *,
    unique: bool = True, seed: int | None = None, progress: bool = False,
) -> Iterator[Contact]:
    country = COUNTRIES[options.country]
    rng = make_rng(seed)
    if options.mode == "range":
        numbers = _range_numbers(country, options.operator,
                                 options.start, options.end)
    else:
        numbers = _random_numbers(country, options.count, options.operator,
                                  unique, rng, progress)

    theme_choices = concrete_themes()
    for nsn in numbers:
        theme = options.theme
        if theme == "mixed":
            theme = rng.choice(theme_choices)
        first, last, gender = _make_name(country, theme, options.gender, rng)
        yield Contact(first, last, nsn, country.format_e164(nsn),
                      country.format_pretty(nsn), country.code, theme, gender)


def generate_contacts(
    options: RequestOptions, *,
    unique: bool = True, seed: int | None = None, progress: bool = False,
) -> list[Contact]:
    return list(iter_contacts(options, unique=unique, seed=seed,
                              progress=progress))
