#!/usr/bin/env python3
"""
Created by: Claude (for Syed Hadi)
Date: 2026-12-07
Purpose: Minimal /events layout. Replaces the big metric boxes and the tall alternating photo gallery
         with a slim stats strip, one compact featured card (newest event) and a 4-column grid of
         small-photo cards. Reads the existing .gallery cards so the content stays the single source.
Owner: Syed Hadi (syedcreates.com)
Usage: python3 build/events_revamp_2026_12_07.py   (idempotent: does nothing once .evx is present)
"""
import os
import re

ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "site")
PAGE = os.path.join(ROOT, "events.html")


def block_end(t, start, tag="div"):
    depth = 0
    for m in re.finditer(rf"<{tag}\b|</{tag}>", t[start:]):
        depth += 1 if not m.group().startswith("</") else -1
        if depth == 0:
            return start + m.end()
    raise ValueError("unbalanced")


def attr(s, name):
    m = re.search(rf'\b{name}="([^"]*)"', s)
    return m.group(1) if m else ""


def parse_cards(g):
    cards = []
    for m in re.finditer(r'<(a|div) class="(shot[^"]*)"(.*?)</\1>(?=<(?:a|div) class="shot|</div>$)', g, flags=re.S):
        tag, cls, rest = m.groups()
        img = re.search(r"<img\b[^>]*>", rest).group(0)
        cards.append({
            "href": attr(m.group(0)[:300], "href") if tag == "a" else "",
            "new": "ev-new" in cls,
            "src": attr(img, "src"), "srcset": attr(img, "srcset"), "alt": attr(img, "alt"),
            "w": attr(img, "width"), "h": attr(img, "height"),
            "pos": (re.search(r"object-position:([^;\"]+)", img) or [None, ""])[1].strip(),
            "date": re.search(r'<span class="date-tag">(.*?)</span>', rest).group(1),
            "title": re.search(r"<h3>(.*?)</h3>", rest).group(1),
            "body": re.search(r"<p>(.*?)</p>", rest, flags=re.S).group(1),
            "where": re.search(r'<span class="where">(.*?)</span>', rest).group(1),
        })
    return cards


def img_html(c, sizes, eager=False):
    ss = f' srcset="{c["srcset"]}" sizes="{sizes}"' if c["srcset"] else ""
    st = f' style="object-position:{c["pos"]}"' if c["pos"] else ""
    ld = 'fetchpriority="high"' if eager else 'loading="lazy"'
    return (f'<img src="{c["src"]}"{ss} alt="{c["alt"]}" width="{c["w"]}" height="{c["h"]}" {ld} decoding="async"{st}>')


def where_html(c):
    w = re.sub(r"\s*&middot;\s*Read the post\s*&rarr;", "", c["where"])
    if c["href"]:
        return (f'<span class="evx-where">{w}</span>'
                f'<a class="evx-read" href="{c["href"]}" target="_blank" rel="noopener">Read the post <span aria-hidden="true">&rarr;</span></a>')
    return f'<span class="evx-where">{w}</span>'


def title_html(c):
    if c["href"]:
        return f'<h3><a class="evx-link" href="{c["href"]}" target="_blank" rel="noopener">{c["title"]}</a></h3>'
    return f"<h3>{c['title']}</h3>"


def card(c, featured=False):
    new = '<span class="new-tag">NEW</span>' if c["new"] else ""
    cls = "evx-card evx-feat reveal" if featured else "evx-card reveal"
    sizes = "(max-width: 760px) 100vw, 460px" if featured else "(max-width: 760px) 100vw, 300px"
    return (f'<article class="{cls}"><div class="evx-ph">{img_html(c, sizes)}{new}</div>'
            f'<div class="evx-body"><time class="evx-date">{c["date"]}</time>{title_html(c)}'
            f'<p>{c["body"]}</p><div class="evx-meta">{where_html(c)}</div></div></article>')


def stats(t):
    m = re.search(r'<div class="metrics">(.*?)</div><div style="height:32px"></div>', t, flags=re.S)
    items = re.findall(r"<b>(.*?)</b><span>(.*?)</span>", m.group(1))
    lis = "".join(f'<li><b>{b}</b><span>{s}</span></li>' for b, s in items)
    return m, f'<ul class="evx-stats reveal">{lis}</ul>'


def main():
    t = open(PAGE, encoding="utf-8").read()
    if 'class="evx"' in t:
        print("already revamped")
        return
    m, strip = stats(t)
    g0 = t.find('<div class="gallery">')
    g1 = block_end(t, g0)
    cards = parse_cards(t[g0:g1])
    assert len(cards) >= 2, cards
    feat, rest = cards[0], cards[1:]
    grid = "".join(card(c) for c in rest)
    new = (f'{strip}<div class="evx"><p class="evx-label">Latest</p>{card(feat, featured=True)}'
           f'<p class="evx-label">Earlier in 2026</p><div class="evx-grid">{grid}</div></div>')
    t = t[:m.start()] + new + t[g1:]
    # slim "Next on the calendar" card
    t = t.replace('<div class="cards two"><div class="card reveal"><span class="n">01</span>',
                  '<div class="cards two evx-next"><div class="card reveal"><span class="n">01</span>', 1)
    open(PAGE, "w", encoding="utf-8").write(t)
    print(f"revamped: 1 featured + {len(rest)} cards")


if __name__ == "__main__":
    main()
