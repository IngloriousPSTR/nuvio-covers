#!/usr/bin/python3 -I
"""Render Nuvio folder covers (1280x720 JPG) from HTML templates with headless Chrome.

Usage: render.py [slug ...]   renders every cover in COVERS, or only the named slugs
Inputs: Tools/posters/<catalog>/pNN.jpg (TMDB/metahub posters from the M6 catalogs).
Output: Covers/<Collection>/<slug>.jpg; PNG masters in Tools/masters/.
Home: ~/Pictures/Nuvio Covers (see README.md).
Owner: Sir Bedivere. Design: two families (AI Picks, Film Canon), reviewed by Nimue 2026-12-06.
Color: each collection sweeps its accent hue across folders in collection order (ombre),
so a row reads as one band while every folder is distinguishable.
"""
import html
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, "posters")
MASTERS = os.path.join(ROOT, "masters")
COVERS_DIR = os.path.join(os.path.dirname(ROOT), "Covers")
FOLDER_FOR = {"ai": "AI Picks", "canon": "Film Canon", "lists": "My Lists", "signal": "Fresh & Cloud",
              "play": "Family Picks", "awards": "Oscars 2027"}
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
MAGICK = "/opt/homebrew/bin/magick"

# Folders in the same order as the Nuvio collection: (slug, catalog, title, subline)
AI_PICKS = [
    ("ai-family-night", "custom.ai.0", "Family Night", "Movies"),
    ("ai-prestige-tv", "custom.ai.1", "Prestige TV", "Series"),
    ("ai-feel-good-tv", "custom.ai.2", "Feel Good TV", "Series"),
    ("ai-cinema-classics", "custom.ai.3", "Cinema Classics", "Movies"),
    ("ai-cult-docs", "custom.ai.4", "Cult Docs", "Series"),
    ("ai-true-crime", "custom.ai.5", "True Crime", "Series"),
    ("ai-cult-classic-movies", "custom.ai.6", "Cult Classic Movies", "Movies"),
    ("ai-cult-classic-tv", "custom.ai.7", "Cult Classic TV", "Series"),
    ("ai-nostalgia-trip", "custom.ai.8", "Nostalgia Trip", "Movies"),
    ("ai-under-the-radar", "custom.ai.9", "Under the Radar", "Movies"),
    ("ai-high-brow-horror", "custom.ai.10", "High Brow Horror", "Movies"),
]
FILM_CANON = [
    ("canon-oscar-best-picture", "letterboxd.jzl8s", "Best Picture", "Academy Award Winners"),
    ("canon-imdb-top-250", "letterboxd.7jLA", "IMDb Top 250", "The Audience Favorites"),
    ("canon-letterboxd-top-250", "letterboxd.3KREI", "Letterboxd Top 250", "The Film Lovers' List"),
    ("canon-afi-top-100", "letterboxd.bui", "AFI Top 100", "America's Greatest Movies"),
    ("canon-sight-and-sound-100", "letterboxd.jmJdK", "Sight and Sound 100", "Directors' Greatest Films"),
    ("canon-1001-movies", "letterboxd.8nUN8", "1001 Movies", "You Must See Before You Die"),
    ("canon-women-directors", "letterboxd.3ZVxm", "Women Directors", "The Essential 250"),
    ("canon-mubi", "letterboxd.EIVQ", "MUBI", "Curated Cinema"),
    ("canon-a24", "letterboxd.L01gS", "A24", "The Studio Collection"),
    ("canon-neon", "letterboxd.4g5tw", "NEON", "The Studio Collection"),
]

MY_LISTS = [
    ("lists-watchlist", "watchlist", "My Watchlist", "Movies & Shows"),
    ("lists-personal-favorites", "mdblist.242301", "Personal Favorites", "Movies"),
    ("lists-favorite-sci-fi", "mdblist.242300", "Favorite Sci-Fi", "Movies"),
    ("lists-kids", "mdblist.242299", "Kids", "Family Movies"),
    ("lists-christmas-classics", "mdblist.242298", "Christmas Classics", "Holiday Movies"),
]
# Fresh & Cloud: explicit hues (warm ember for new rips, cool sky for debrid clouds).
FRESH_CLOUD = [
    ("fresh-trending-rips", "custom.debrid.trending", "Trending Rips", "New on Debrid", "Fresh", 14),
    ("fresh-popular-rips", "custom.debrid.popular", "Popular Rips", "Most Played", "Fresh", 32),
    ("cloud-torbox", "store.tb", "TorBox", "Your Library", "My Cloud", 196),
    ("cloud-real-debrid", "store.rd", "Real-Debrid", "Your Library", "My Cloud", 214),
]

# LeftCoastFam profile (PG-13 capped AIOMetadata "family" config).
FAMILY_PICKS = [
    ("family-animated", "family-animated", "Animated Movies", "Movies"),
    ("family-movies", "family-movies", "Family Movies", "Movies"),
    ("family-disney-pixar", "family-disney-pixar", "Disney & Pixar", "Movies"),
    ("family-dreamworks", "family-dreamworks", "DreamWorks & Illumination", "Movies"),
    ("family-kids-shows", "family-kids-shows", "Kids Shows", "Series"),
    ("family-family-shows", "family-family-shows", "Family Shows", "Series"),
    ("family-christmas", "family-christmas", "Christmas Movies", "Holiday"),
    ("family-adventure", "family-adventure", "Adventure Movies", "Movies"),
]

# The Two profile: Oscars 2027 predictions (static add-on in Addons/oscars-2027, one catalog per category).
OSCARS_2027 = [
    ("oscars-picture", "oscars2027.picture", "Best Picture", "Predicted Nominees"),
    ("oscars-director", "oscars2027.director", "Best Director", "Predicted Nominees"),
    ("oscars-actor", "oscars2027.actor", "Best Actor", "Predicted Nominees"),
    ("oscars-actress", "oscars2027.actress", "Best Actress", "Predicted Nominees"),
    ("oscars-supporting-actor", "oscars2027.supporting-actor", "Supporting Actor", "Predicted Nominees"),
    ("oscars-supporting-actress", "oscars2027.supporting-actress", "Supporting Actress", "Predicted Nominees"),
    ("oscars-original-screenplay", "oscars2027.original-screenplay", "Original Screenplay", "Predicted Nominees"),
    ("oscars-adapted-screenplay", "oscars2027.adapted-screenplay", "Adapted Screenplay", "Predicted Nominees"),
    ("oscars-cinematography", "oscars2027.cinematography", "Cinematography", "Predicted Nominees"),
    ("oscars-animated-feature", "oscars2027.animated-feature", "Animated Feature", "Predicted Nominees"),
    ("oscars-animated-short", "oscars2027.animated-short", "Animated Short", "Predicted Nominees"),
    ("oscars-international", "oscars2027.international", "International Feature", "Predicted Nominees"),
    ("oscars-documentary", "oscars2027.documentary", "Documentary Feature", "Predicted Nominees"),
]

# Hue sweep per collection: start hue, end hue (degrees). AI: magenta-violet to teal.
# Canon: gold, amber, copper, rose gold. Lists: jade to spring green.
# Awards: a narrow champagne-to-bronze sweep so every Oscars folder stays gold on black.
SWEEP = {"ai": (305, 165), "canon": (46, -26), "lists": (176, 112), "play": (0, 300),  # play: rainbow
         "awards": (52, 22)}


def hues(family, n):
    a, b = SWEEP[family]
    return [round((a + (b - a) * i / max(n - 1, 1)) % 360) for i in range(n)]


# (family, slug, catalog folder, title, subline, kicker, hue)
COVERS = [("ai",) + c + ("", h) for c, h in zip(AI_PICKS, hues("ai", len(AI_PICKS)))] + \
         [("canon",) + c + ("", h) for c, h in zip(FILM_CANON, hues("canon", len(FILM_CANON)))] + \
         [("lists",) + c + ("", h) for c, h in zip(MY_LISTS, hues("lists", len(MY_LISTS)))] + \
         [("signal",) + c for c in FRESH_CLOUD] + \
         [("play",) + c + ("", h) for c, h in zip(FAMILY_PICKS, hues("play", len(FAMILY_PICKS)))] + \
         [("awards",) + c + ("", h) for c, h in zip(OSCARS_2027, hues("awards", len(OSCARS_2027)))]

# Title size by length (Nimue review 2026-12-06): (max chars, AI px, Canon px)
TIERS = [(11, 120, 124), (16, 104, 108), (999, 88, 92)]  # lists/signal use the AI sizes

BASE_CSS = """
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1280px;height:720px;overflow:hidden;background:#07070b}
.stage{position:relative;width:1280px;height:720px;overflow:hidden}
.wall{position:absolute;left:-180px;top:-150px;width:1640px;display:grid;
  grid-template-columns:repeat(8,190px);gap:16px;transform:rotate(-8deg)}
.wall img{width:190px;height:285px;object-fit:cover;border-radius:10px;display:block}
.text{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;
  justify-content:center;text-align:center;padding:0 84px}
.title{text-wrap:balance}
"""

AI_CSS = """
.wall img{filter:grayscale(1) contrast(1.08) brightness(.74) blur(2.5px)}
.tint{position:absolute;inset:0;mix-blend-mode:color;
  background:linear-gradient(120deg,hsl(var(--h) 85% 58%) 0%,hsl(calc(var(--h) - 30) 85% 56%) 100%)}
.shade{position:absolute;inset:0;
  background:radial-gradient(ellipse 78% 70% at 50% 50%,rgba(8,6,20,.90) 0%,rgba(8,6,20,.74) 52%,rgba(8,6,20,.50) 100%)}
.glow{position:absolute;left:50%;top:50%;width:900px;height:420px;transform:translate(-50%,-50%);
  background:radial-gradient(closest-side,hsl(var(--h) 90% 62% / .28),rgba(0,0,0,0));filter:blur(10px)}
.kicker{font:700 36px/1 -apple-system,"SF Pro Display","Helvetica Neue",sans-serif;
  letter-spacing:.30em;text-transform:uppercase;color:hsl(var(--h) 90% 87%);margin-bottom:22px;padding-left:.30em}
.kicker b{color:hsl(calc(var(--h) - 60) 85% 75%);font-weight:700}
.title{font-family:-apple-system,"SF Pro Display","Helvetica Neue",sans-serif;font-weight:800;line-height:1.04;
  letter-spacing:-.02em;color:#fff;text-shadow:0 4px 28px rgba(4,3,12,.85),0 0 40px hsl(var(--h) 75% 40% / .40)}
.sub{margin-top:26px;font:700 34px/1 -apple-system,"SF Pro Text",sans-serif;letter-spacing:.26em;
  text-transform:uppercase;color:rgba(255,255,255,.88);padding:10px 24px 10px calc(24px + .26em);
  border-radius:999px;background:hsl(var(--h) 80% 70% / .12);border:1px solid hsl(var(--h) 80% 80% / .25)}
"""

CANON_CSS = """
.wall img{filter:grayscale(1) contrast(1.05) brightness(.62) blur(2.5px)}
.tint{position:absolute;inset:0;mix-blend-mode:color;background:hsl(var(--h) 62% 48% / .85)}
.shade{position:absolute;inset:0;
  background:radial-gradient(ellipse 76% 68% at 50% 50%,rgba(10,8,5,.93) 0%,rgba(10,8,5,.78) 55%,rgba(10,8,5,.52) 100%)}
.frame{position:absolute;inset:40px;border:3px solid hsl(var(--h) 62% 63% / .70);border-radius:28px}
.text{padding:0 96px}
.kicker{font:700 34px/1 "Avenir Next",-apple-system,sans-serif;letter-spacing:.38em;
  text-transform:uppercase;color:hsl(var(--h) 72% 70%);padding-left:.38em}
.rule{display:flex;align-items:center;gap:18px;margin:24px 0 16px}
.rule i{display:block;width:130px;height:3px;background:linear-gradient(90deg,transparent,hsl(var(--h) 62% 63%))}
.rule i:last-child{background:linear-gradient(90deg,hsl(var(--h) 62% 63%),transparent)}
.rule s{display:block;width:12px;height:12px;transform:rotate(45deg);background:hsl(var(--h) 62% 63%);text-decoration:none}
.title{font-family:Baskerville,"Iowan Old Style",Georgia,serif;font-weight:600;line-height:1.04;
  color:hsl(var(--h) 55% 92%);letter-spacing:.01em;text-shadow:0 4px 30px rgba(0,0,0,.6)}
.sub{margin-top:24px;font:italic 500 42px/1.1 "Iowan Old Style",Baskerville,Georgia,serif;color:hsl(var(--h) 40% 90% / .88)}
"""


LISTS_CSS = """
.wall img{filter:grayscale(1) contrast(1.08) brightness(.76) blur(2.5px)}
.tint{position:absolute;inset:0;mix-blend-mode:color;
  background:linear-gradient(135deg,hsl(var(--h) 46% 50%) 0%,hsl(calc(var(--h) - 18) 50% 52%) 100%)}
.shade{position:absolute;inset:0;
  background:radial-gradient(ellipse 78% 70% at 50% 50%,rgba(5,12,10,.90) 0%,rgba(5,12,10,.74) 52%,rgba(5,12,10,.48) 100%)}
.kicker{display:flex;align-items:center;gap:14px;font:800 34px/1 ui-rounded,"SF Pro Rounded",-apple-system,sans-serif;
  letter-spacing:.24em;text-transform:uppercase;color:hsl(var(--h) 55% 82%);margin-bottom:24px;padding-left:.24em}
.kicker svg{width:30px;height:38px;fill:hsl(var(--h) 60% 66%)}
.title{font-family:ui-rounded,"SF Pro Rounded",-apple-system,sans-serif;font-weight:800;line-height:1.04;
  letter-spacing:-.01em;color:#fff;text-shadow:0 4px 28px rgba(2,8,6,.85),0 0 40px hsl(var(--h) 70% 35% / .45)}
.sub{margin-top:26px;font:700 32px/1 ui-rounded,"SF Pro Rounded",-apple-system,sans-serif;letter-spacing:.14em;
  text-transform:uppercase;color:hsl(var(--h) 60% 90% / .9)}
"""

SIGNAL_CSS = """
.wall img{filter:grayscale(1) contrast(1.1) brightness(.68) blur(2.5px)}
.tint{position:absolute;inset:0;mix-blend-mode:color;
  background:linear-gradient(110deg,hsl(var(--h) 90% 52%) 0%,hsl(calc(var(--h) + 18) 90% 55%) 100%)}
.shade{position:absolute;inset:0;
  background:radial-gradient(ellipse 78% 70% at 50% 50%,rgba(6,7,10,.91) 0%,rgba(6,7,10,.76) 52%,rgba(6,7,10,.52) 100%)}
.scan{position:absolute;inset:0;background:repeating-linear-gradient(0deg,rgba(255,255,255,.03) 0 4px,transparent 4px 12px)}
.kicker{display:flex;align-items:center;gap:16px;font:700 32px/1 "SF Mono",Menlo,monospace;letter-spacing:.22em;
  text-transform:uppercase;color:hsl(var(--h) 95% 78%);margin-bottom:24px;padding-left:.22em}
.kicker i{display:block;width:18px;height:18px;border-radius:50%;background:hsl(var(--h) 100% 60%);
  box-shadow:0 0 18px hsl(var(--h) 100% 60%)}
.title{font-family:-apple-system,"SF Pro Display","Helvetica Neue",sans-serif;font-weight:900;line-height:1.04;
  letter-spacing:-.01em;text-transform:uppercase;color:#fff;
  text-shadow:0 4px 28px rgba(3,3,6,.85),0 0 44px hsl(var(--h) 90% 45% / .45)}
.sub{margin-top:26px;font:700 32px/1 "SF Mono",Menlo,monospace;letter-spacing:.14em;text-transform:uppercase;
  color:rgba(255,255,255,.92);padding:10px 22px 10px calc(22px + .14em);border-radius:12px;
  background:hsl(var(--h) 90% 60% / .14);border:2px solid hsl(var(--h) 90% 70% / .35)}
"""

PLAY_CSS = """
.wall img{filter:saturate(.55) contrast(1.05) brightness(.80) blur(2px)}
.tint{position:absolute;inset:0;mix-blend-mode:color;opacity:.78;
  background:linear-gradient(130deg,hsl(var(--h) 88% 60%) 0%,hsl(calc(var(--h) + 28) 88% 60%) 100%)}
.shade{position:absolute;inset:0;
  background:radial-gradient(ellipse 76% 68% at 50% 50%,rgba(14,8,26,.86) 0%,rgba(14,8,26,.68) 55%,rgba(14,8,26,.40) 100%)}
.dots{position:absolute;inset:0;background:
  radial-gradient(circle at 9% 18%,hsl(calc(var(--h) + 60) 95% 66%) 0 14px,transparent 15px),
  radial-gradient(circle at 92% 22%,hsl(calc(var(--h) + 150) 95% 66%) 0 18px,transparent 19px),
  radial-gradient(circle at 87% 84%,hsl(calc(var(--h) + 230) 95% 68%) 0 13px,transparent 14px),
  radial-gradient(circle at 12% 80%,hsl(var(--h) 95% 66%) 0 20px,transparent 21px)}
.kicker{display:flex;align-items:center;gap:12px;font:800 32px/1 ui-rounded,"SF Pro Rounded",-apple-system,sans-serif;
  letter-spacing:.16em;text-transform:uppercase;color:#1a1026;background:hsl(var(--h) 95% 72%);
  padding:12px 28px 12px calc(28px + .16em);border-radius:999px;margin-bottom:28px;
  box-shadow:0 6px 24px hsl(var(--h) 90% 40% / .55)}
.title{font-family:ui-rounded,"SF Pro Rounded",-apple-system,sans-serif;font-weight:900;line-height:1.02;
  letter-spacing:-.01em;color:#fff;
  text-shadow:0 5px 0 hsl(var(--h) 85% 45%),0 10px 30px rgba(10,4,20,.85)}
.sub{margin-top:30px;font:800 32px/1 ui-rounded,"SF Pro Rounded",-apple-system,sans-serif;letter-spacing:.16em;
  text-transform:uppercase;color:hsl(var(--h) 90% 88%)}
"""

AWARDS_CSS = """
.wall img{filter:grayscale(1) contrast(1.12) brightness(.55) blur(2.5px)}
.tint{position:absolute;inset:0;mix-blend-mode:color;background:hsl(var(--h) 70% 45% / .80)}
.shade{position:absolute;inset:0;
  background:radial-gradient(ellipse 74% 66% at 50% 50%,rgba(6,5,3,.95) 0%,rgba(6,5,3,.82) 55%,rgba(6,5,3,.58) 100%)}
.rays{position:absolute;left:50%;top:50%;width:1500px;height:1500px;transform:translate(-50%,-50%);opacity:.16;
  background:repeating-conic-gradient(from 0deg,hsl(var(--h) 80% 62%) 0deg 1.2deg,transparent 1.2deg 10deg);
  -webkit-mask:radial-gradient(closest-side,transparent 30%,#000 60%,transparent 100%)}
.deco{position:absolute;inset:34px;border:2px solid hsl(var(--h) 70% 60% / .75)}
.deco:after{content:"";position:absolute;inset:10px;border:1px solid hsl(var(--h) 70% 60% / .40)}
.corner{position:absolute;width:46px;height:46px;border:4px solid hsl(var(--h) 80% 64%)}
.c1{left:24px;top:24px;border-right:0;border-bottom:0}.c2{right:24px;top:24px;border-left:0;border-bottom:0}
.c3{left:24px;bottom:24px;border-right:0;border-top:0}.c4{right:24px;bottom:24px;border-left:0;border-top:0}
.text{padding:0 110px}
.kicker{display:flex;align-items:center;gap:18px;font:600 32px/1 "Avenir Next",-apple-system,sans-serif;
  letter-spacing:.42em;text-transform:uppercase;color:hsl(var(--h) 80% 72%);padding-left:.42em}
.kicker i{display:block;width:90px;height:2px;background:linear-gradient(90deg,transparent,hsl(var(--h) 80% 64%))}
.kicker i:last-child{background:linear-gradient(90deg,hsl(var(--h) 80% 64%),transparent)}
.star{margin:20px 0 14px;font:32px/1 serif;color:hsl(var(--h) 85% 66%);letter-spacing:.5em;padding-left:.5em}
.title{font-family:Didot,"Bodoni 72",Baskerville,Georgia,serif;font-weight:700;line-height:1.02;letter-spacing:.01em;
  background:linear-gradient(180deg,hsl(calc(var(--h) + 6) 95% 88%) 0%,hsl(var(--h) 80% 62%) 55%,hsl(calc(var(--h) - 8) 75% 42%) 100%);
  -webkit-background-clip:text;background-clip:text;color:transparent;
  filter:drop-shadow(0 4px 18px rgba(0,0,0,.75))}
.sub{margin-top:26px;font:600 30px/1 "Avenir Next",-apple-system,sans-serif;letter-spacing:.30em;text-transform:uppercase;
  color:hsl(var(--h) 40% 88% / .90);padding:12px 26px 12px calc(26px + .30em);
  border-top:1px solid hsl(var(--h) 70% 60% / .55);border-bottom:1px solid hsl(var(--h) 70% 60% / .55)}
"""

BOOKMARK = '<svg viewBox="0 0 30 38"><path d="M4 0h22a4 4 0 0 1 4 4v34L15 29 0 38V4a4 4 0 0 1 4-4z"/></svg>'


def title_px(family, title):
    for limit, ai, canon in TIERS:
        if len(title) <= limit:
            return canon if family == "canon" else ai


def posters(folder, n=24):
    d = os.path.join(SRC, folder)
    files = sorted(f for f in os.listdir(d) if f.startswith("p"))
    if not files:
        sys.exit("no posters in " + d)
    out = []
    while len(out) < n:
        out.extend(files)
    return ["file://" + os.path.join(d, f) for f in out[:n]]


def page(family, folder, title, sub, hue, kicker=""):
    imgs = "".join('<img src="%s">' % html.escape(u) for u in posters(folder))
    t = html.escape(title)
    size = title_px(family, title)
    if family == "ai":
        # Drop the Movies/Series pill when the title already says it.
        redundant = any(w in title.split() for w in ("Movies", "TV", "Series"))
        pill = "" if redundant else '<div class="sub">%s</div>' % html.escape(sub)
        body = (
            '<div class="stage"><div class="wall">%s</div><div class="tint"></div>'
            '<div class="shade"></div><div class="glow"></div>'
            '<div class="text"><div class="kicker"><b>&#10022;</b> AI Picks</div>'
            '<div class="title" style="font-size:%dpx">%s</div>%s</div></div>' % (imgs, size, t, pill)
        )
        css = BASE_CSS + AI_CSS
    elif family == "lists":
        body = (
            '<div class="stage"><div class="wall">%s</div><div class="tint"></div><div class="shade"></div>'
            '<div class="text"><div class="kicker">%s My Lists</div>'
            '<div class="title" style="font-size:%dpx">%s</div><div class="sub">%s</div></div></div>'
            % (imgs, BOOKMARK, size, t, html.escape(sub))
        )
        css = BASE_CSS + LISTS_CSS
    elif family == "play":
        body = (
            '<div class="stage"><div class="wall">%s</div><div class="tint"></div><div class="shade"></div>'
            '<div class="dots"></div><div class="text"><div class="kicker">&#9733; Family Picks</div>'
            '<div class="title" style="font-size:%dpx">%s</div>%s</div></div>'
            % (imgs, size, t, "" if any(w in title.split() for w in ("Movies", "Shows")) else
               '<div class="sub">%s</div>' % html.escape(sub))
        )
        css = BASE_CSS + PLAY_CSS
    elif family == "awards":
        body = (
            '<div class="stage"><div class="wall">%s</div><div class="tint"></div><div class="shade"></div>'
            '<div class="rays"></div><div class="deco"></div>'
            '<div class="corner c1"></div><div class="corner c2"></div><div class="corner c3"></div><div class="corner c4"></div>'
            '<div class="text"><div class="kicker"><i></i>Oscars 2027<i></i></div><div class="star">&#9733;&#9733;&#9733;</div>'
            '<div class="title" style="font-size:%dpx">%s</div><div class="sub">%s</div></div></div>'
            % (imgs, size, t, html.escape(sub))
        )
        css = BASE_CSS + AWARDS_CSS
    elif family == "signal":
        body = (
            '<div class="stage"><div class="wall">%s</div><div class="tint"></div><div class="shade"></div>'
            '<div class="scan"></div><div class="text"><div class="kicker"><i></i>%s</div>'
            '<div class="title" style="font-size:%dpx">%s</div><div class="sub">%s</div></div></div>'
            % (imgs, html.escape(kicker), size, t, html.escape(sub))
        )
        css = BASE_CSS + SIGNAL_CSS
    else:
        body = (
            '<div class="stage"><div class="wall">%s</div><div class="tint"></div><div class="shade"></div>'
            '<div class="frame"></div><div class="text"><div class="kicker">The Film Canon</div>'
            '<div class="rule"><i></i><s></s><i></i></div><div class="title" style="font-size:%dpx">%s</div>'
            '<div class="sub">%s</div></div></div>' % (imgs, size, t, html.escape(sub))
        )
        css = BASE_CSS + CANON_CSS
    return "<!doctype html><meta charset=utf-8><style>:root{--h:%d}%s</style>%s" % (hue, css, body)


def render(slug, doc, family):
    out = os.path.join(COVERS_DIR, FOLDER_FOR[family])
    os.makedirs(out, exist_ok=True)
    os.makedirs(MASTERS, exist_ok=True)
    h = os.path.join(MASTERS, slug + ".html")
    png = os.path.join(MASTERS, slug + ".png")
    jpg = os.path.join(out, slug + ".jpg")
    with open(h, "w") as f:
        f.write(doc)
    subprocess.run(
        [CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--allow-file-access-from-files",
         "--force-device-scale-factor=1", "--window-size=1280,720", "--virtual-time-budget=4000",
         "--screenshot=" + png, "file://" + h],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    subprocess.run([MAGICK, png, "-strip", "-quality", "86", "-sampling-factor", "4:2:0", jpg], check=True)
    os.remove(h)
    return jpg


if __name__ == "__main__":
    only = set(sys.argv[1:])
    for family, slug, folder, title, sub, kicker, hue in COVERS:
        if only and slug not in only:
            continue
        p = render(slug, page(family, folder, title, sub, hue, kicker), family)
        print("%-32s hue %3d  %d KB" % (slug, hue, os.path.getsize(p) // 1024))
