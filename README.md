# Blackout Rugby University

Studies of how [Blackout Rugby Classic](https://www.blackoutrugby.com/) actually works, an online rugby
management game. Each study takes one question about the game's mechanics, answers it on real match data
pulled from the game's public API, and publishes the tables behind the answer.

**Read them: https://florinfratica.github.io/blackout-rugby-university/**

## Studies

| | Question | Data |
|---|---|---|
| [Discipline](https://florinfratica.github.io/blackout-rugby-university/) | What does the discipline skill cost you in penalties, and what does it win you in turnovers? | 135,150 player performances across 5,697 season 61 league matches |

## How it works

There is no build step on GitHub. Every page is pre-rendered static HTML with its CSS inlined, so a page is
one request and nothing runs in the browser except a small tooltip script.

Analysis happens offline in Python. API responses are fetched once with read-only requests, cached to disk,
and every table is regenerated from that cache by a script, so a result can be rebuilt from scratch rather
than taken on trust. Only the rendered page lands in this repo; the cache is hundreds of megabytes and stays
local.

## Layout

- `*.html` — the published studies. Generated, not hand-edited.
- `theme/` — the shared look. `style.css` is the whole stylesheet. `__init__.py` exposes the pieces every
  page is built from: `page`, `hero`, `card`, `tiles`, `table`, `note`, `bullets`, `tip`, and the
  number-cell helpers `num`, `bar`, `heat`. Excluded from the published site by `_config.yml`.

Editing `theme/style.css` restyles every study at once.

## A note on the game

Blackout Rugby Classic is a long-running browser rugby management game. Nothing here is affiliated with it.
All data comes from its documented public API, read-only, and no study writes anything back to the game.
