"""Telegram bot interface."""
from __future__ import annotations

import json
import threading
import time
import uuid
from dataclasses import dataclass, field
from urllib import error as urlerror, request as urlrequest

from .constants import (
    FORMATS, HTTP_TIMEOUT, MAX_BOT, TRANSIENT_HTTP, log,
)
from .countries import COUNTRIES
from .exporters import build_file, build_meta
from .generator import generate_contacts
from .themes import THEMES, all_themes
from .utils import ascii_digits, banner
from .validators import build_request, validate_country, validate_format


@dataclass
class TokenBucket:
    capacity: float
    rate: float
    tokens: float = field(init=False)
    last: float = field(default_factory=lambda: time.monotonic())

    def __post_init__(self) -> None:
        self.tokens = self.capacity

    def take(self, cost: float = 1.0) -> float:
        now = time.monotonic()
        self.tokens = min(self.capacity,
                          self.tokens + (now - self.last) * self.rate)
        self.last = now
        if self.tokens >= cost:
            self.tokens -= cost
            return 0.0
        return (cost - self.tokens) / self.rate


def _multipart(fields: dict[str, str],
               files: dict[str, tuple[str, bytes, str]]) -> tuple[bytes, str]:
    boundary = "----" + uuid.uuid4().hex
    body = bytearray()
    for key, value in fields.items():
        body += (f"--{boundary}\r\n"
                 f'Content-Disposition: form-data; name="{key}"\r\n\r\n'
                 f"{value}\r\n").encode()
    for key, (filename, data, ctype) in files.items():
        body += (f"--{boundary}\r\n"
                 f'Content-Disposition: form-data; name="{key}"; '
                 f'filename="{filename}"\r\nContent-Type: {ctype}\r\n\r\n').encode()
        body += data + b"\r\n"
    body += f"--{boundary}--\r\n".encode()
    return bytes(body), f"multipart/form-data; boundary={boundary}"


def keyboard(rows: list[list[tuple[str, str]]]) -> dict:
    return {"inline_keyboard": [
        [{"text": text, "callback_data": data} for text, data in row]
        for row in rows]}


def _pair_rows(items: list[tuple[str, str]]) -> list[list[tuple[str, str]]]:
    return [items[index:index + 2] for index in range(0, len(items), 2)]


class Bot:
    API = "https://api.telegram.org"
    WELCOME = ("<b>FakeContacts - fake contact generator</b>\n"
               "Creates files only. Nothing is added to your phone.\n"
               "Test data - do not call or message these numbers.\n\n"
               "Pick a country:")

    def __init__(self, token: str, max_count: int = MAX_BOT,
                 allowed: list[int] | None = None, cooldown: int = 8):
        self.token = token
        self.max_count = max_count
        self.allowed = set(allowed or [])
        self.cooldown = cooldown
        self.state: dict[int, dict] = {}
        self._buckets: dict[int, TokenBucket] = {}

    def _api_once(self, method: str, payload=None, files=None) -> dict:
        url = f"{self.API}/bot{self.token}/{method}"
        if files:
            body, ctype = _multipart(payload or {}, files)
        else:
            body, ctype = json.dumps(payload or {}).encode(), "application/json"
        request = urlrequest.Request(url, data=body,
                                     headers={"Content-Type": ctype})
        with urlrequest.urlopen(request, timeout=HTTP_TIMEOUT) as response:
            return json.loads(response.read().decode())

    def api(self, method: str, payload=None, files=None, retries: int = 3) -> dict:
        attempt = 0
        delay = 1.0
        while True:
            try:
                return self._api_once(method, payload, files)
            except urlerror.HTTPError as error:
                if error.code not in TRANSIENT_HTTP or attempt >= retries:
                    raise
                failure = f"HTTP {error.code}"
            except (urlerror.URLError, TimeoutError, OSError) as error:
                if attempt >= retries:
                    raise
                failure = f"network error ({type(error).__name__})"
            log.warning("telegram %s %s, retry %d/%d",
                        method, failure, attempt + 1, retries)
            time.sleep(delay)
            delay = min(delay * 2, 15.0)
            attempt += 1

    def send(self, chat: int, text: str, markup=None) -> dict:
        payload = {"chat_id": chat, "text": text, "parse_mode": "HTML",
                   "disable_web_page_preview": True}
        if markup:
            payload["reply_markup"] = json.dumps(markup)
        return self.api("sendMessage", payload)

    def edit(self, chat: int, message_id: int, text: str, markup=None) -> dict:
        payload = {"chat_id": chat, "message_id": message_id,
                   "text": text, "parse_mode": "HTML"}
        if markup:
            payload["reply_markup"] = json.dumps(markup)
        try:
            return self.api("editMessageText", payload)
        except urlerror.HTTPError:
            return self.send(chat, text, markup)

    def _denied(self, from_id: int | None) -> bool:
        return bool(self.allowed) and from_id not in self.allowed

    def _bucket_for(self, chat: int) -> TokenBucket:
        bucket = self._buckets.get(chat)
        if bucket is None:
            bucket = TokenBucket(capacity=3, rate=1.0 / max(self.cooldown, 1))
            self._buckets[chat] = bucket
        return bucket

    def countries_kb(self) -> dict:
        items = [(f"{country.flag} {country.name}", f"c:{country.code}")
                 for country in COUNTRIES.values()]
        return keyboard(_pair_rows(items))

    def themes_kb(self) -> dict:
        items = [("Real names", "t:real")] + [
            (f"{value['emoji']} {value['label']}", f"t:{key}")
            for key, value in THEMES.items()]
        items.append(("Mixed", "t:mixed"))
        return keyboard(_pair_rows(items))

    def counts_kb(self) -> dict:
        return keyboard([[("10", "n:10"), ("50", "n:50"), ("100", "n:100")],
                         [("250", "n:250"), ("500", "n:500"), ("1000", "n:1000")],
                         [("Custom number", "n:custom")]])

    def formats_kb(self) -> dict:
        return keyboard([[("VCF", "f:vcf"), ("TXT", "f:txt")],
                         [("CSV", "f:csv"), ("JSON", "f:json")]])

    def handle(self, update: dict) -> None:
        if "callback_query" in update:
            self._handle_callback(update["callback_query"])
        else:
            self._handle_message(update.get("message") or {})

    def _handle_callback(self, query: dict) -> None:
        chat = query["message"]["chat"]["id"]
        message_id = query["message"]["message_id"]
        try:
            self.api("answerCallbackQuery", {"callback_query_id": query["id"]})
        except Exception:
            pass
        if self._denied(query.get("from", {}).get("id")):
            try:
                self.send(chat, "Access denied.")
            except Exception:
                pass
            return

        key, _, value = query.get("data", "").partition(":")
        state = self.state.setdefault(chat, {})
        if key == "c" and value in COUNTRIES:
            state["country"] = value
            country = COUNTRIES[value]
            self.edit(chat, message_id,
                      f"{country.flag} <b>{country.name}</b>\n"
                      "Pick a name theme:", self.themes_kb())
        elif key == "t" and value in all_themes():
            state["theme"] = value
            self.edit(chat, message_id, "How many contacts?", self.counts_kb())
        elif key == "n":
            if value == "custom":
                state["await"] = "count"
                self.edit(chat, message_id,
                          f"Send a number (1..{self.max_count:,}).")
            elif value.isdigit():
                state["count"] = int(value)
                self.edit(chat, message_id, "Pick a file format:", self.formats_kb())
        elif key == "f" and value in FORMATS:
            state["format"] = value
            self.edit(chat, message_id, "Working...")
            self.deliver(chat, state)
        elif key == "again":
            self.state[chat] = {}
            self.edit(chat, message_id, self.WELCOME, self.countries_kb())

    def _handle_message(self, message: dict) -> None:
        chat = message.get("chat", {}).get("id")
        text = (message.get("text") or "").strip()
        if chat is None:
            return
        if self._denied(message.get("from", {}).get("id")):
            return self.send(chat, "Access denied.")
        state = self.state.setdefault(chat, {})
        if text.startswith("/start"):
            self.state[chat] = {}
            return self.send(chat, self.WELCOME, self.countries_kb())
        if text.startswith("/help"):
            return self.send(chat, "/start - menu\n"
                                   "/gen ir 100 anime vcf - quick generate\n"
                                   "format: country count [theme] [format]\n"
                                   f"themes: {', '.join(all_themes())}")
        if text.startswith("/gen"):
            return self._handle_gen(chat, text)
        if state.get("await") == "count":
            digits = ascii_digits(text)
            if not digits.isdigit() or not 1 <= int(digits) <= self.max_count:
                return self.send(chat, f"Send a number 1..{self.max_count:,}.")
            state["count"] = int(digits)
            state.pop("await")
            return self.send(chat, "Pick a file format:", self.formats_kb())
        self.send(chat, self.WELCOME, self.countries_kb())

    def _handle_gen(self, chat: int, text: str) -> None:
        args = text.split()[1:]
        if len(args) < 2:
            return self.send(chat, "Example: <code>/gen ir 100 anime vcf</code>")
        country = args[0]
        theme = args[2] if len(args) > 2 else "real"
        fmt = args[3] if len(args) > 3 else "vcf"
        # Order matters for compatibility with v5.2:
        # country, then count, then theme, then format.
        try:
            validate_country(country)
        except ValueError as error:
            return self.send(chat, str(error))
        try:
            count = int(ascii_digits(args[1]))
        except ValueError:
            return self.send(chat, "Count must be a number.")
        try:
            build_request(country, count, theme=theme)
            validate_format(fmt)
        except ValueError as error:
            return self.send(chat, str(error))
        self.deliver(chat, {"country": country, "count": count,
                            "theme": theme, "format": fmt})

    def deliver(self, chat: int, state: dict) -> None:
        wait = self._bucket_for(chat).take()
        if wait > 0:
            return self.send(
                chat,
                f"Rate limit: please wait about {wait:.1f}s before another request.")
        country = state.get("country", "ir")
        try:
            count = int(state.get("count", 50))
        except (TypeError, ValueError):
            count = 50
        count = max(1, min(count, self.max_count))
        theme = state.get("theme", "real")
        fmt = state.get("format", "vcf")
        try:
            options = build_request(country, count, theme=theme)
            validate_format(fmt)
        except ValueError as error:
            return self.send(chat, str(error))
        try:
            contacts = generate_contacts(options)
            meta = build_meta(contacts, {"theme": options.theme})
            data, name, mime = build_file(contacts, meta, fmt)
        except (ValueError, KeyError) as error:
            return self.send(chat, f"! {error}")
        country_data = COUNTRIES[options.country]
        caption = (f"{country_data.flag} {country_data.name} | "
                   f"{len(contacts):,} contacts\n"
                   f"theme: {options.theme} | {fmt.upper()}\n"
                   f"sample: {contacts[0].full} - {contacts[0].pretty}\n"
                   "Synthetic test data")
        try:
            self.api("sendDocument", {"chat_id": chat, "caption": caption},
                     {"document": (name, data, mime)})
            self.send(chat, "File sent. Again?",
                      keyboard([[("Start over", "again")]]))
        except urlerror.HTTPError as error:
            log.error("sendDocument failed: %s", error)
            self.send(chat, f"Upload failed: {error}")

    def run(self, stop: threading.Event | None = None) -> None:
        banner()
        try:
            me = self.api("getMe")["result"]
        except Exception as error:
            print(f"Bad token or no network: {error}")
            raise SystemExit(1)
        print(f"Bot @{me.get('username')} running. Ctrl+C to stop.")
        offset = None
        stop = stop or threading.Event()
        while not stop.is_set():
            try:
                result = self.api(
                    "getUpdates",
                    {"timeout": 30, "offset": offset,
                     "allowed_updates": ["message", "callback_query"]},
                    retries=0)
            except KeyboardInterrupt:
                print("\nBot stopped.")
                return
            except Exception as error:
                if stop.is_set():
                    break
                log.warning("getUpdates retry: %s", type(error).__name__)
                time.sleep(2)
                continue
            for update in result.get("result", []):
                offset = update["update_id"] + 1
                try:
                    self.handle(update)
                except KeyboardInterrupt:
                    raise
                except Exception as error:
                    log.error("handler error: %s: %s",
                              type(error).__name__, error)
        print("\nBot stopped.")
