# Nuvio Covers

Folder cover art for my Nuvio collections (Apple TV, iPhone, iPad, Mac). Made 2026-12-06.

## Where things are

| Folder | What's in it |
|---|---|
| `Covers/` | The finished covers, one folder per collection. These are what Nuvio shows. |
| `Covers/Top on Streaming/` | Service logo tiles (from a postimg gallery), plus unused extras (BBC, MUBI, etc.). |
| `Tools/render.py` | Makes the covers: poster wall + color tint + title, rendered with Chrome. |
| `Tools/fetch_posters.py` | Downloads posters for a catalog into `Tools/posters/`. |
| `Tools/sources.local.json` | Private add-on links (not published). |
| `Tools/backups/` | Exported Nuvio collections JSON (not published). |

Published copy (public, permanent links): https://github.com/IngloriousPSTR/nuvio-covers
Image link pattern: `https://raw.githubusercontent.com/IngloriousPSTR/nuvio-covers/main/Covers/<Collection>/<file>.jpg`
(spaces become `%20`, `&` becomes `%26`).

## The five looks

| Family | Collection | Style | Color sweep (ombre, in folder order) |
|---|---|---|---|
| `ai` | AI Picks | Bold sans title, "AI PICKS" kicker, Movies/Series pill | magenta, violet, blue, teal |
| `canon` | Film Canon | Serif title, gold rounded frame, italic subline | gold, amber, copper, rose |
| `lists` | My Lists | Rounded title, bookmark kicker | jade to green |
| `signal` | Fresh & Cloud | Uppercase title, mono kicker with dot, scanlines | ember/amber (Fresh), sky/azure (Cloud) |
| `play` | Family Picks (LeftCoastFam profile) | Rounded title with color drop, star pill kicker, color dots | full rainbow, red to magenta |

All covers: 1280x720 JPG, about 60-120 KB, title hidden in Nuvio ("Hide folder title" on).

## Add a cover later (about 10 minutes)

1. Get posters: `Tools/fetch_posters.py <name> meta:movie:<catalogId>` (sources: `meta`, `aiotv`, `streaming`, `family`).
2. Add a line to the right list in `Tools/render.py` (`AI_PICKS`, `FILM_CANON`, `MY_LISTS`, `FRESH_CLOUD`, or `FAMILY_PICKS`), in the same order as the folder in Nuvio. The sweep recolors the whole collection evenly.
3. Render: `Tools/render.py` (all) or `Tools/render.py <slug>` (one).
4. Publish: `git add Covers Tools/render.py && git commit -m "..." && git push`.
5. In nuvio.tv > Collections > Edit > folder > Artwork: paste the image link into Cover Image URL and tick "Hide folder title". Continue through Review to save.

Or ask Sir Bedivere: "add a Nuvio cover for <folder>" (skill: nuvio-collection-covers).
