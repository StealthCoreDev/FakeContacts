"""Built-in name themes and custom theme loading."""
from __future__ import annotations

import json
from pathlib import Path

from .constants import log

THEMES: dict[str, dict] = {
    "political": {"label": "Political figures", "emoji": "🏛", "pool": [
        "Nelson Mandela", "Mahatma Gandhi", "Winston Churchill", "John Kennedy",
        "Abraham Lincoln", "Charles de Gaulle", "Angela Merkel",
        "Margaret Thatcher", "Franklin Roosevelt", "Jawaharlal Nehru",
        "Mustafa Kemal", "Gamal Nasser", "Golda Meir", "Vladimir Lenin"]},
    "historical": {"label": "Historical figures", "emoji": "🏺", "pool": [
        "Cyrus Persian", "Darius Persian", "Alexander Macedon", "Julius Caesar",
        "Cleopatra Egypt", "Napoleon Bonaparte", "Genghis Khan",
        "Saladin Ayyubi", "Hammurabi Babylon", "Ashoka Maurya",
        "Suleiman Ottoman", "Charlemagne Frank", "Marco Polo", "Ibn Battuta"]},
    "anime": {"label": "Anime characters", "emoji": "🎌", "pool": [
        "Naruto Uzumaki", "Sasuke Uchiha", "Sakura Haruno", "Kakashi Hatake",
        "Monkey Luffy", "Roronoa Zoro", "Son Goku", "Vegeta Brief",
        "Light Yagami", "L Lawliet", "Eren Yeager", "Mikasa Ackerman",
        "Levi Ackerman", "Tanjiro Kamado", "Nezuko Kamado", "Edward Elric"]},
    "sports": {"label": "Sports stars", "emoji": "⚽", "pool": [
        "Lionel Messi", "Cristiano Ronaldo", "Diego Maradona", "Pele Santos",
        "Zinedine Zidane", "Ali Daei", "Mehdi Mahdavikia", "Mohamed Salah",
        "Michael Jordan", "Kobe Bryant", "Usain Bolt", "Muhammad Ali",
        "Mike Tyson", "Novak Djokovic", "Roger Federer", "Serena Williams"]},
    "cinema": {"label": "Cinema and TV", "emoji": "🎬", "pool": [
        "Marlon Brando", "Al Pacino", "Robert Deniro", "Meryl Streep",
        "Leonardo Dicaprio", "Tom Hanks", "Morgan Freeman", "Anthony Hopkins",
        "Cate Blanchett", "Keanu Reeves", "Christian Bale", "Heath Ledger",
        "Omar Sharif", "Golshifteh Farahani"]},
    "music": {"label": "Music", "emoji": "🎵", "pool": [
        "Ludwig Beethoven", "Wolfgang Mozart", "Freddie Mercury",
        "Michael Jackson", "Elvis Presley", "Bob Marley", "Kurt Cobain",
        "David Bowie", "Adele Adkins", "Taylor Swift", "Marshall Mathers",
        "Mohammad Shajarian", "Umm Kulthum", "Fairuz Rahbani"]},
    "science": {"label": "Science and tech", "emoji": "🔬", "pool": [
        "Albert Einstein", "Isaac Newton", "Nikola Tesla", "Marie Curie",
        "Galileo Galilei", "Charles Darwin", "Stephen Hawking", "Alan Turing",
        "Ada Lovelace", "Richard Feynman", "Ibn Sina", "Al Khwarizmi",
        "Omar Khayyam", "Elon Musk"]},
    "literature": {"label": "Literature", "emoji": "📚", "pool": [
        "Ferdowsi Tusi", "Hafez Shirazi", "Saadi Shirazi", "Rumi Balkhi",
        "Nizami Ganjavi", "William Shakespeare", "Leo Tolstoy",
        "Fyodor Dostoevsky", "Victor Hugo", "Gabriel Marquez",
        "Naguib Mahfouz", "Franz Kafka", "George Orwell", "Agatha Christie"]},
    "mythology": {"label": "Mythology", "emoji": "🐉", "pool": [
        "Rostam Dastan", "Sohrab Dastan", "Esfandiar Royintan",
        "Arash Kamangir", "Kaveh Ahangar", "Zeus Olympios", "Athena Parthenos",
        "Odin Allfather", "Thor Odinson", "Anubis Ra", "Isis Osiris",
        "Gilgamesh Uruk", "Hercules Zeus", "Anahita Ardvi"]},
    "games": {"label": "Video games", "emoji": "🎮", "pool": [
        "Mario Mario", "Luigi Mario", "Link Hyrule", "Zelda Hyrule",
        "Kratos Sparta", "Geralt Rivia", "Arthur Morgan", "John Marston",
        "Ezio Auditore", "Master Chief", "Lara Croft", "Ellie Williams",
        "Joel Miller", "Solid Snake"]},
}
_RESERVED_THEMES = {"real", "mixed"}


def all_themes() -> list[str]:
    return ["real", *THEMES, "mixed"]


def concrete_themes() -> list[str]:
    """Theme keys that can be selected for a single themed run."""
    return ["real", *THEMES]


def load_custom_themes(path: str | None) -> None:
    if not path:
        return
    source = Path(path)
    if not source.exists():
        raise ValueError(f"themes file not found: {source}")
    try:
        data = json.loads(source.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        raise ValueError(f"themes file is not valid JSON: {error}") from error
    if not isinstance(data, dict):
        raise ValueError("themes file must be a JSON object")
    for key, value in data.items():
        _add_custom_theme(key, value)
    log.info("Loaded %d custom theme(s) from %s", len(data), source)


def _add_custom_theme(key: str, value: object) -> None:
    if not isinstance(key, str) or not key:
        raise ValueError("theme keys must be non-empty strings")
    if key in _RESERVED_THEMES:
        raise ValueError(f"theme key {key!r} is reserved")
    if not isinstance(value, dict):
        raise ValueError(f"theme {key!r}: value must be an object")
    pool = value.get("pool")
    if not isinstance(pool, list) or not pool:
        raise ValueError(f"theme {key!r}: 'pool' must be a non-empty list")
    if not all(isinstance(item, str) and item.strip() for item in pool):
        raise ValueError(f"theme {key!r}: every pool entry must be a non-empty string")
    THEMES[key] = {
        "label": str(value.get("label", key)),
        "emoji": str(value.get("emoji", "✨")),
        "pool": list(pool),
    }
