"""Internal checks for data, generation, validation and exporters."""
from __future__ import annotations

import csv
import io
import json

from .constants import FORMATS
from .countries import COUNTRIES
from .exporters import build_file, build_meta
from .generator import generate_contacts
from .themes import all_themes
from .utils import banner
from .validators import E164_RE, build_request


def _check_country_data(country, check) -> None:
    print(f"{country.code:<8} {len(country.male)}/{len(country.female)}       "
          f"{len(country.surnames)}        {country.nsn_len}    "
          f"{country.capacity():,}")
    check(len(country.male) + len(country.female) == 50,
          f"{country.code}: first names != 50")
    check(len(country.surnames) == 30, f"{country.code}: surnames != 30")
    check(len(set(country.prefixes)) == len(country.prefixes),
          f"{country.code}: duplicate prefix")
    for theme in all_themes():
        for gender in ("any", "m", "f"):
            try:
                contacts = generate_contacts(
                    build_request(country.code, 10, theme=theme, gender=gender),
                    seed=7)
            except Exception as error:
                check(False, f"{country.code}/{theme}/{gender}: {error}")
                continue
            _check_contacts(country, theme, contacts, check)
    contacts = generate_contacts(
        build_request(country.code, min(400, country.capacity())), seed=1)
    check(len({contact.nsn for contact in contacts}) == len(contacts),
          f"{country.code}: duplicate numbers")


def _check_contacts(country, theme: str, contacts, check) -> None:
    for contact in contacts:
        check(len(contact.nsn) == country.nsn_len, f"{country.code}: nsn length")
        check(bool(E164_RE.fullmatch(contact.e164)), f"{country.code}: e164")
        check(country.is_valid_nsn(contact.nsn), f"{country.code}: prefix/range")
        check(bool(contact.first and contact.last),
              f"{country.code}/{theme}: empty name")
        check(contact.full.isascii(), f"{country.code}/{theme}: non-ascii name")


def _check_exporters(check) -> None:
    contacts = generate_contacts(build_request("ir", 30, theme="anime"), seed=5)
    meta = build_meta(contacts, {"theme": "anime"})
    for fmt in FORMATS:
        data, name, _ = build_file(contacts, meta, fmt)
        check(bool(data) and name.endswith("." + fmt), f"{fmt}: bad file")
        if fmt == "vcf":
            text = data.decode()
            check(text.count("BEGIN:VCARD") == text.count("END:VCARD") == 30,
                  "vcf: cards")
            check("\r\n" in text and "\n" not in text.replace("\r\n", ""),
                  "vcf: CRLF")
            check(text.count("UID:") == 30, "vcf: UID")
            check(all(len(line.encode()) <= 75 for line in text.split("\r\n")),
                  "vcf: folding")
        elif fmt == "json":
            check(len(json.loads(data)["contacts"]) == 30, "json: count")
        elif fmt == "csv":
            rows = list(csv.reader(io.StringIO(data.decode("utf-8-sig"))))
            check(len(rows) == 31, "csv: rows")
            check(b"\r\n" in data, "csv: CRLF")


def _check_ranges(check) -> None:
    bad_cases = [
        {"country": "us", "mode": "range", "operator": "east",
         "start": "1234567", "end": "1234570"},
        {"country": "ir", "mode": "range", "operator": "mci",
         "start": "123", "end": "125"},
        {"country": "ir", "mode": "range", "operator": "mci",
         "start": "1000", "end": "1000"},
    ]
    for case in bad_cases:
        try:
            generate_contacts(build_request(count=5, **case))
            check(False, f"range: invalid input accepted {case}")
        except ValueError:
            pass
    contacts = generate_contacts(
        build_request("ir", 3, mode="range", operator="mci",
                      start="0000000", end="0000002"))
    check([contact.nsn for contact in contacts] ==
          ["9100000000", "9100000001", "9100000002"],
          "range: valid span mismatch")


def selftest() -> int:
    banner()
    print("Running self test...\n")
    failures: list[str] = []

    def check(condition: bool, label: str) -> None:
        if not condition:
            failures.append(label)

    print("country  names(m/f)  surnames  nsn  capacity")
    for country in COUNTRIES.values():
        _check_country_data(country, check)

    female_contacts = generate_contacts(
        build_request("ru", 60, gender="f"), seed=3)
    for contact in female_contacts:
        check(contact.last.endswith(("a", "aya")),
              f"ru: female surname ({contact.last})")

    _check_exporters(check)
    _check_ranges(check)

    print()
    if failures:
        print(f"FAILED: {len(failures)} problem(s)")
        for failure in failures[:20]:
            print("  -", failure)
        return 1
    print("OK: all tests passed.")
    return 0
