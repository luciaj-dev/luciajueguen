"""Reads Lucia's Substack feed and writes her posts into index.html. Runs daily on GitHub."""
import html, re, sys, urllib.request
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime

FEED = "https://luciajueguen.substack.com/feed"
COLORS = ["copper", "sage", "cream", "burg", "copper"]
HEIGHTS = [100, 94, 78, 90, 86]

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
            out.append((parsedate_to_datetime(g("pubDate")), g("title"), g("description"), g("link")))
    return sorted(out, reverse=True)

def fill(page, name, new):
    page, n = re.subn(rf"(<!-- {name}: start -->).*?(<!-- {name}: end -->)", lambda m: f"{m[1]}\n{new}\n{m[2]}", page, flags=re.S)
    assert n == 1, name
    return page

def main(src):
    P = posts(load(src))
    if not P:
        sys.exit("No posts found in the feed")
    e = html.escape
    page = open("index.html", encoding="utf-8").read()
    page = fill(page, "newest Substack post", f'<button class="essay" data-o="writing"><span class="t">{e(P[0][1])}</span><span class="more">Read my Substack</span></button>')
    spines = [f'<button data-o="writing" style="--h:{HEIGHTS[i]}%;--c:var(--{COLORS[i]})"><span>{e(p[1])}</span></button>' for i, p in enumerate(P[:5])]
    spines += [f'<i style="--h:{HEIGHTS[i]}%;--c:var(--{COLORS[i]})"></i>' for i in range(len(spines), 5)]
    page = fill(page, "books", "".join(spines))
    page = fill(page, "all Substack posts", "\n".join(
        f'<h3>{e(t)}</h3><p>{e(d)} {when:%B} {when.day}, {when.year}.</p><p><a class="b" href="{e(u)}">Read it</a></p>' for when, t, d, u in P))
    open("index.html", "w", encoding="utf-8").write(page)
    print(len(P), "posts")

main(sys.argv[1] if len(sys.argv) > 1 else FEED)
