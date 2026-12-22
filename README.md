# FakeContacts

FakeContacts is a fake contact generator. It uses only the Python standard
library and needs Python 3.10 or newer.

Supported countries: `ir`, `eg`, `il`, `us`, `ru`.
Output formats: `vcf`, `txt`, `csv`, `json` or `all`.

## Run

Run commands from the repository root:

```
python3 fakecontacts.py gen -c ir -n 20 -t real -f vcf
python3 fakecontacts.py gen -c us -n 10 -f all -d output
python3 fakecontacts.py gen -c ir --mode range --start 10 --end 20
python3 fakecontacts.py web --port 8080
python3 fakecontacts.py list
python3 fakecontacts.py selftest
```

`python3 fakecontacts.py` with no command starts an interactive menu.
`--help` shows all flags. `gen` saves files to the `output/` folder by default.
Use `--seed` to get the same contacts again.

`gen` accepts `--country`, `--count`, `--theme`, `--gender`, `--operator`,
`--format`, `--out`, `--mode`, `--start`, `--end`, `--seed`,
`--allow-duplicates` and `--themes-file`. Run `list` to see the themes and
operators.

## Web app

```
python3 fakecontacts.py web --host 127.0.0.1 --port 8080
```

Then open `http://127.0.0.1:8080/`. The page can preview and download
contacts. Use `--open` to start the browser at once.

## Telegram bot

```
TELEGRAM_BOT_TOKEN=your-token python3 fakecontacts.py bot
```

You can also pass the token with `--token`. Use `--allow` to limit access to
some user ids (comma separated), `--cooldown` to set the wait time in seconds
between requests, and `--max` to set the largest count.

## Layout

- `fakecontacts.py` is the compatibility launcher. It needs the `fakecontacts/`
  package next to it. From the repository root, run
  `python3 fakecontacts.py --help`.
- `fakecontacts/__main__.py` lets you run `python3 -m fakecontacts`.
- `fakecontacts/static/index.html` is the web page. It must stay inside the
  `fakecontacts/` package, because `fakecontacts/web.py` reads it from there.

## Tests

Run the test suite from the repository root:

```
python3 -m unittest discover -s fakecontacts/tests -v
```

On systems where the command is named `python`, use that name instead.

## License

MIT. See `LICENSE`.
