"""Reads Lucia's Substack feed and writes her essays into index.html. Runs daily on GitHub."""
import html, re, sys, urllib.request
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime

FEED = "https://luciajueguen.substack.com/feed"
# Descriptions written for the website. Essays not listed here use their Substack subtitle.
OWN = {"/p/life-after-100-hours-of-sales": "I'm an introvert who had never sold anything. Then I spent 100 hours selling. This is what business school left out."}

def load(src):
    if src.startswith("http"):
        req = urllib.request.Request(src, headers={"User-Agent": "Mozilla/5.0 (luciajueguen.com feed reader)"})
        return urllib.request.urlopen(req, timeout=30).read()
    return open(src, "rb").read()

def posts(xml):
    out = []
    for it in ET.fromstring(xml).iter("item"):
        g = lambda t: (it.findtext(t) or "").strip()
        if g("title") and g("link").startswith("https://"):
            about = next((v for k, v in OWN.items() if g("link").split("?")[0].endswith(k)), g("description"))
            out.append((parsedate_to_datetime(g("pubDate")), g("title"), about, g("link")))
    return sorted(out, key=lambda p: p[0], reverse=True)

def fill(page, name, new):
    page, n = re.subn(rf"(<!-- {name}: start -->).*?(<!-- {name}: end -->)", lambda m: f"{m[1]}\n{new}\n{m[2]}", page, flags=re.S)
    assert n == 1, name
    return page

def main(src):
    P = posts(load(src))
    if not P:
        sys.exit("No posts found in the feed")
    e = lambda t: html.escape(t, quote=True)
    page = open("index.html", encoding="utf-8").read()
    when, title, about, link = P[0]
    page = fill(page, "newest title", f'<a class="bk" href="#writing">{e(title)}</a>')
    page = fill(page, "newest essay", f'<h3>{e(title)}</h3><p>{e(about)}</p><p>{when:%B} {when.day}, {when.year}</p><a class="btn main" href="{e(link)}">Read the essay</a>')
    old = "".join(f'<a href="{e(u)}">{e(t)}</a>' for _, t, _, u in P[1:6])
    page = fill(page, "older essays", f'<div class="old"><h3>Earlier essays</h3>{old}</div>' if old else "")
    open("index.html", "w", encoding="utf-8").write(page)
    print(len(P), "posts")

main(sys.argv[1] if len(sys.argv) > 1 else FEED)
