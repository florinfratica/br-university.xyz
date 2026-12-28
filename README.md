# Blackout Rugby University

Studies of how [Blackout Rugby Classic](https://www.blackoutrugby.com/) actually works, an online rugby
management game. Each study takes one question about the game's mechanics, answers it on real match data
pulled from the game's public API, and publishes the tables behind the answer.

**Read them: https://br-university.xyz**

## Studies

| | Question | Data |
|---|---|---|
| [Discipline](https://br-university.xyz/studies/discipline.html) | What does the discipline skill cost you in penalties, and what does it win you in turnovers? | 135,150 player performances across 5,697 season 61 league matches |
| [Experience](https://br-university.xyz/studies/experience.html) | How much experience does each kind of match give, how many matches does each level cost, and where does a player start? | 67,796 players at all 1,554 human-managed clubs, season 62 |

## Calculators

| | What it does |
|---|---|
| [Experience](https://br-university.xyz/calculators/experience.html) | A player's experience subskill, his next pop and where the coming seasons take him |

## How it works

There is no build step on GitHub. Every page is pre-rendered static HTML that links one shared stylesheet and one
shared script (`assets/`): the script draws the menu and runs the tooltips. The calculator styles are in the shared sheet too; each calculator page
carries only its own script.

Analysis happens offline in Python. API responses are fetched once with read-only requests, cached to disk,
and every table is regenerated from that cache by a script, so a result can be rebuilt from scratch rather
than taken on trust. Only the rendered page lands in this repo; the cache is hundreds of megabytes and stays
local.

## Layout

- `*.html` — the published studies. Generated, not hand-edited.
- `assets/` — `site.css`, the whole stylesheet, and `site.js`, the menu and the tooltips. Shared by every page, so
  editing them needs no rebuild.
- `theme/` — the page skeleton. `__init__.py` exposes the pieces every
  page is built from: `page`, `hero`, `card`, `tiles`, `table`, `note`, `bullets`, `tip`, and the
  number-cell helpers `num`, `bar`, `heat`. Excluded from the published site by `_config.yml`.

Editing `assets/site.css` restyles every study at once; the menu is the `MENU` list at the top of `assets/site.js`.

## A note on the game

Blackout Rugby Classic is a long-running browser rugby management game. Nothing here is affiliated with it.
All data comes from its documented public API, read-only, and no study writes anything back to the game.
