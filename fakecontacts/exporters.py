"""Metadata, rendering and file output for supported formats."""
from __future__ import annotations

import csv
import io
import json
import uuid
from collections.abc import Callable, Iterable, Iterator
from datetime import datetime, timezone
from pathlib import Path

from .constants import APP, MIME_TYPES, VERSION
from .countries import COUNTRIES
from .models import Contact
from .validators import validate_format

CSV_COLUMNS = ("first_name", "last_name", "full_name", "e164", "formatted",
               "nsn", "country", "theme", "gender")


def build_meta(contacts: list[Contact] | None,
               extra: dict | None = None) -> dict:
    country = COUNTRIES[contacts[0].country] if contacts else None
    meta = {
        "generator": f"{APP} {VERSION}",
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "count": len(contacts) if contacts else 0,
        "country": country.code if country else None,
        "country_name": country.name if country else None,
        "calling_code": ("+" + country.cc) if country else None,
        "notice": "Synthetic test data. Numbers may coincide with real ones.",
    }
    meta.update(extra or {})
    return meta


def _vcard_escape(value: str) -> str:
    return (value.replace("\\", "\\\\").replace("\n", "\\n")
            .replace(",", "\\,").replace(";", "\\;"))


def _fold(line: str, limit: int = 75) -> str:
    parts: list[str] = []
    current = ""
    size = 0
    for char in line:
        width = len(char.encode("utf-8"))
        if size + width > limit:
            parts.append(current)
            current, size = " " + char, 1 + width
        else:
            current += char
            size += width
    parts.append(current)
    return "\r\n".join(parts)


def render_txt(contacts: Iterable[Contact], meta: dict) -> str:
    country = COUNTRIES[meta["country"]]
    header = [
        f"# {country.flag} {country.name} (+{country.cc}) - {meta['count']} fake contacts",
        f"# theme={meta.get('theme')} - {meta['generated_at']}",
        "# Synthetic test data. Not real people.",
        "",
    ]
    return "\n".join(header + [contact.line() for contact in contacts]) + "\n"


def iter_vcf(contacts: Iterable[Contact]) -> Iterator[str]:
    revision = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    for index, contact in enumerate(contacts):
        lines = [
            "BEGIN:VCARD",
            "VERSION:3.0",
            f"N:{_vcard_escape(contact.last)};{_vcard_escape(contact.first)};;;",
            f"FN:{_vcard_escape(contact.full)}",
            f"TEL;TYPE=CELL:{contact.e164}",
            f"UID:urn:uuid:{uuid.uuid4()}",
            f"REV:{revision}",
            f"CATEGORIES:{APP}",
            f"X-FAKE-COUNTRY:{contact.country}",
            f"X-FAKE-THEME:{contact.theme}",
            "NOTE:Synthetic test contact - not a real person.",
            "END:VCARD",
        ]
        prefix = "\r\n" if index else ""
        yield prefix + "\r\n".join(_fold(line) for line in lines)


def render_vcf(contacts: Iterable[Contact], meta: dict) -> str:
    return "".join(iter_vcf(contacts)) + "\r\n"


def render_csv(contacts: Iterable[Contact], meta: dict) -> str:
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\r\n")
    writer.writerow(CSV_COLUMNS)
    for contact in contacts:
        record = contact.as_dict()
        writer.writerow([record[column] for column in CSV_COLUMNS])
    return buffer.getvalue()


def render_json(contacts: Iterable[Contact], meta: dict) -> str:
    return json.dumps({"meta": meta, "contacts": [contact.as_dict() for contact in contacts]},
                      ensure_ascii=False, indent=2)


RENDERERS: dict[str, Callable[[Iterable[Contact], dict], str]] = {
    "txt": render_txt, "vcf": render_vcf, "csv": render_csv, "json": render_json,
}


def _default_basename(contacts: list[Contact], meta: dict) -> str:
    return (f"contacts_{meta['country']}_{meta.get('theme', 'real')}_"
            f"{len(contacts)}_{datetime.now():%Y%m%d_%H%M%S}")


def build_file(contacts: list[Contact], meta: dict, fmt: str,
               base: str | None = None) -> tuple[bytes, str, str]:
    fmt = validate_format(fmt)
    if not contacts:
        raise ValueError("No contacts generated.")
    text = RENDERERS[fmt](contacts, meta)
    data = text.encode("utf-8-sig" if fmt == "csv" else "utf-8")
    return data, f"{base or _default_basename(contacts, meta)}.{fmt}", MIME_TYPES[fmt]


def save_all(contacts: list[Contact], meta: dict, formats: list[str],
             outdir: str) -> list[tuple[str, int]]:
    output = Path(outdir)
    output.mkdir(parents=True, exist_ok=True)
    base = _default_basename(contacts, meta)
    saved: list[tuple[str, int]] = []
    for fmt in formats:
        data, name, _ = build_file(contacts, meta, fmt, base)
        path = output / name
        path.write_bytes(data)
        saved.append((str(path), len(data)))
    return saved
