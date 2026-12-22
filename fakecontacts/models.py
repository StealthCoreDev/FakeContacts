"""Core data models shared by every interface."""
from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from functools import cached_property
from random import Random


@dataclass(frozen=True)
class Country:
    code: str
    name: str
    flag: str
    cc: str
    nsn_len: int
    mask: str
    groups: dict[str, tuple[str, list[str]]]
    male: list[str]
    female: list[str]
    surnames: list[str]

    @cached_property
    def prefixes(self) -> tuple[str, ...]:
        return tuple(p for _, prefixes in self.groups.values() for p in prefixes)

    def prefixes_for(self, operator: str) -> Sequence[str]:
        if operator == "all":
            return self.prefixes
        return self.groups[operator][1]

    def prefix_for_operator(self, operator: str) -> str:
        return self.prefixes_for(operator)[0]

    def capacity(self, operator: str = "all") -> int:
        prefixes = self.prefixes_for(operator)
        if self.code == "us":
            return 100 * len(prefixes)
        return 10 ** (self.nsn_len - len(prefixes[0])) * len(prefixes)

    def is_valid_nsn(self, nsn: str) -> bool:
        if len(nsn) != self.nsn_len or not nsn.isdigit():
            return False
        if not any(nsn.startswith(p) for p in self.prefixes):
            return False
        if self.code == "us":
            return nsn[3:6] == "555" and 100 <= int(nsn[6:]) <= 199
        return True

    def random_nsn(self, prefix: str, rng: Random) -> str:
        if self.code == "us":
            return prefix + "555" + f"{rng.randint(100, 199):04d}"
        tail = self.nsn_len - len(prefix)
        return prefix + "".join(rng.choice("0123456789") for _ in range(tail))

    def format_e164(self, nsn: str) -> str:
        return f"+{self.cc}{nsn}"

    def format_pretty(self, nsn: str) -> str:
        digits = iter(nsn)
        body = "".join(next(digits) if ch == "#" else ch for ch in self.mask)
        return f"+{self.cc} {body}"

    def range_error(self, nsn: str) -> str:
        if self.code == "us":
            return (f"{nsn} is outside the allowed fictional range. "
                    "US numbers must be 555-0100..555-0199.")
        return f"{nsn} is outside the allowed range for {self.name}."


@dataclass(slots=True)
class Contact:
    first: str
    last: str
    nsn: str
    e164: str
    pretty: str
    country: str
    theme: str
    gender: str

    @property
    def full(self) -> str:
        return f"{self.first} {self.last}".strip()

    def line(self) -> str:
        return f"{self.pretty}  |  {self.full}"

    def as_dict(self) -> dict[str, str]:
        return {"first_name": self.first, "last_name": self.last,
                "full_name": self.full, "e164": self.e164,
                "formatted": self.pretty, "nsn": self.nsn,
                "country": self.country, "theme": self.theme,
                "gender": self.gender}


@dataclass(frozen=True, slots=True)
class RequestOptions:
    """Validated generation request shared by CLI, web and bot."""
    country: str
    count: int = 50
    theme: str = "real"
    gender: str = "any"
    operator: str = "all"
    mode: str = "random"
    start: str | None = None
    end: str | None = None
