"""Terminal interface: interactive menu, commands and argument parsing."""
from __future__ import annotations

import argparse
import os
import sys

from .bot import Bot
from .constants import APP, DEFAULT_OUT, FORMATS, MAX_BOT, MAX_CLI, VERSION
from .countries import COUNTRIES
from .exporters import build_meta, save_all
from .generator import generate_contacts
from .selftest import selftest
from .themes import THEMES, load_custom_themes
from .utils import ascii_digits, banner, install_signal_handlers, setup_logging
from .validators import build_request, validate_formats
from .web import run_web


def clear() -> None:
    if sys.stdout.isatty():
        sys.stdout.write("\033[2J\033[H")
        sys.stdout.flush()


def prompt(text: str, default=None, validate=None):
    while True:
        try:
            raw = input(text).strip()
        except (EOFError, KeyboardInterrupt):
            print("\nBye.")
            raise SystemExit(0)
        if raw.lower() in ("q", "quit", "exit"):
            print("Bye.")
            raise SystemExit(0)
        if not raw and default is not None:
            raw = str(default)
        raw = ascii_digits(raw)
        if validate:
            valid, result = validate(raw)
            if not valid:
                print(f"!  {result}")
                continue
            return result
        return raw


def choose(title: str, items: list[tuple[str, str]], default_idx: int = 0) -> str:
    print(f"\n{title}")
    for index, (_, label) in enumerate(items, 1):
        print(f"  {index:>2}. {label}")

    def validate(value: str):
        if value.isdigit() and 1 <= int(value) <= len(items):
            return True, items[int(value) - 1][0]
        for key, _ in items:
            if value == key:
                return True, key
        return False, f"Enter a number between 1 and {len(items)}."

    return prompt(f"Choice [{default_idx + 1}]: ",
                  default=items[default_idx][0], validate=validate)


def _ask_count() -> int:
    def validate(value: str):
        if value.isdigit() and 1 <= int(value) <= MAX_CLI:
            return True, int(value)
        return False, f"Enter 1..{MAX_CLI:,}"

    return prompt("How many contacts: ", default="50", validate=validate)


def _ask_range(country, operator: str) -> tuple[str, str]:
    prefix = country.prefix_for_operator(operator)
    tail = country.nsn_len - len(prefix)
    print(f"i  Prefix {prefix} - tail must be {tail} digits.")

    def validate(value: str):
        if value.isdigit() and len(value) == tail:
            return True, value
        return False, f"Must be {tail} digits."

    start = prompt(f"Start ({tail} digits): ", validate=validate)
    end = prompt(f"End   ({tail} digits): ", validate=validate)
    return start, end


def _ask_theme() -> tuple[str, str]:
    items = [("real", "Real names - 50 common names of the country")]
    items += [(key, f"{value['emoji']} {value['label']}")
              for key, value in THEMES.items()]
    items.append(("mixed", "Mixed - all themes"))
    theme = choose("NAME THEME:", items)
    gender = "any"
    if theme == "real":
        gender = choose("GENDER:",
                        [("any", "Random"), ("m", "Male"), ("f", "Female")])
    return theme, gender


def _ask_formats() -> list[str]:
    print("\nOUTPUT FORMAT (comma separated, e.g. 1,2):")
    for index, fmt in enumerate(FORMATS, 1):
        print(f"  {index}. {fmt.upper()}")
    print("  5. All")

    def validate(value: str):
        if value in ("5", "all"):
            return True, list(FORMATS)
        picked = []
        for part in value.replace(" ", "").split(","):
            if not part.isdigit() or not 1 <= int(part) <= len(FORMATS):
                return False, "Invalid option."
            picked.append(FORMATS[int(part) - 1])
        return True, sorted(set(picked))

    return prompt("Choice [1]: ", default="1", validate=validate)


def _print_saved(contacts, paths: list[tuple[str, int]]) -> None:
    for contact in contacts[:5]:
        print("   " + contact.line())
    print(f"\nDone: {len(contacts):,} contacts")
    for path, size in paths:
        print(f"   - {path}  ({size / 1024:.1f} KB)")


def cmd_interactive() -> None:
    clear()
    banner()
    country_code = choose(
        "COUNTRY:",
        [(key, f"{value.flag} {value.name} (+{value.cc})")
         for key, value in COUNTRIES.items()])
    country = COUNTRIES[country_code]
    operators = [("all", "All operators")] + [
        (key, f"{value[0]} - {', '.join(value[1][:5])}...")
        for key, value in country.groups.items()]
    mode = choose("NUMBER MODE:",
                  [("random", "Random"), ("range", "Range (sequential)")])

    start = end = None
    count = 0
    if mode == "random":
        operator = choose("OPERATOR / PREFIX:", operators)
        count = _ask_count()
    else:
        operator = choose("PREFIX (required):", operators[1:])
        start, end = _ask_range(country, operator)

    theme, gender = _ask_theme()
    formats = _ask_formats()
    outdir = prompt(f"Output folder [{DEFAULT_OUT}]: ", default=DEFAULT_OUT)

    print("\nWorking...")
    options = build_request(country_code, count, theme=theme, gender=gender,
                            operator=operator, mode=mode, start=start, end=end)
    contacts = generate_contacts(options, progress=True)
    meta = build_meta(contacts, {"theme": theme, "mode": mode})
    print("\nPreview:")
    paths = save_all(contacts, meta, formats, outdir)
    _print_saved(contacts, paths)
    print("\nNothing was added to your phone contacts - files only.")


def cmd_list() -> None:
    banner()
    print("\nCOUNTRIES:")
    for country in COUNTRIES.values():
        print(f"  {country.code}  {country.flag} {country.name:<8} "
              f"+{country.cc:<4} {country.nsn_len} digits"
              f"   operators: {', '.join(country.groups)}")
    print("\nTHEMES:")
    print("  real        Real names (50 common names per country)")
    for key, value in THEMES.items():
        print(f"  {key:<11} {value['emoji']} {value['label']}"
              f"  ({len(value['pool'])} names)")
    print("  mixed       All themes")
    print("\nFORMATS:", ", ".join(FORMATS))


def cmd_gen(args: argparse.Namespace) -> int:
    try:
        formats = validate_formats(args.format)
        options = build_request(
            args.country, args.count, theme=args.theme, gender=args.gender,
            operator=args.operator, mode=args.mode, start=args.start,
            end=args.end)
        contacts = generate_contacts(
            options, seed=args.seed, unique=not args.allow_duplicates,
            progress=not args.quiet)
        meta = build_meta(contacts, {"theme": args.theme, "mode": args.mode})
        paths = save_all(contacts, meta, formats, args.out)
    except ValueError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    if not args.quiet:
        _print_saved(contacts, paths)
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="fakecontacts",
        description=f"{APP} v{VERSION} - fake contact generator")
    parser.add_argument("--version", action="version", version=f"{APP} {VERSION}")
    parser.add_argument("--quiet", action="store_true", help="suppress INFO logs")
    commands = parser.add_subparsers(dest="cmd")

    gen = commands.add_parser("gen", help="non-interactive generation")
    gen.add_argument("-c", "--country", default="ir", choices=list(COUNTRIES))
    gen.add_argument("-n", "--count", type=int, default=50)
    gen.add_argument("-t", "--theme", default="real")
    gen.add_argument("-g", "--gender", default="any", choices=["any", "m", "f"])
    gen.add_argument("-o", "--operator", default="all")
    gen.add_argument("-f", "--format", default="vcf",
                     help="vcf,txt,csv,json or all")
    gen.add_argument("-d", "--out", default=DEFAULT_OUT)
    gen.add_argument("--mode", default="random", choices=["random", "range"])
    gen.add_argument("--start")
    gen.add_argument("--end")
    gen.add_argument("--seed", type=int)
    gen.add_argument("--allow-duplicates", action="store_true")
    gen.add_argument("--themes-file")
    gen.add_argument("--quiet", action="store_true", default=argparse.SUPPRESS,
                     help="suppress progress output")

    web = commands.add_parser("web", help="local web app")
    web.add_argument("--host", default="127.0.0.1")
    web.add_argument("--port", type=int, default=8080)
    web.add_argument("--open", action="store_true")
    web.add_argument("--themes-file")

    bot = commands.add_parser("bot", help="Telegram bot")
    bot.add_argument("--token", default=os.environ.get("TELEGRAM_BOT_TOKEN"))
    bot.add_argument("--max", type=int, default=MAX_BOT)
    bot.add_argument("--allow", help="allowed user ids, comma separated")
    bot.add_argument("--cooldown", type=int, default=8)
    bot.add_argument("--themes-file")

    commands.add_parser("list", help="list countries and themes")
    commands.add_parser("selftest", help="run internal checks")
    return parser


def _run_bot(args: argparse.Namespace, stop) -> int:
    if not args.token:
        print("Provide --token or set TELEGRAM_BOT_TOKEN", file=sys.stderr)
        return 1
    allowed = [int(value) for value in args.allow.split(",")] if args.allow else None
    Bot(args.token, args.max, allowed, args.cooldown).run(stop)
    return 0


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    setup_logging(quiet=args.quiet)
    try:
        load_custom_themes(getattr(args, "themes_file", None))
    except ValueError as error:
        print(f"Error loading themes file: {error}", file=sys.stderr)
        return 1

    stop = install_signal_handlers(
        lambda name: print(f"\nReceived {name}, shutting down...", file=sys.stderr))

    if args.cmd is None:
        cmd_interactive()
    elif args.cmd == "list":
        cmd_list()
    elif args.cmd == "gen":
        return cmd_gen(args)
    elif args.cmd == "selftest":
        return selftest()
    elif args.cmd == "web":
        run_web(args.host, args.port, args.open, stop)
    elif args.cmd == "bot":
        return _run_bot(args, stop)
    return 0
