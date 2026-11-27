#!/usr/bin/env python3
"""Tiny static-site generator for kamarianakis.eu. Python 3 standard library only.

    python3 build.py

Regenerates the HTML files from _src/ (see CLAUDE.md). Everything it writes sits
next to the hand-maintained assets (css/, js/, img/, files/, publication/*/*.pdf),
so the repository root *is* the deployed site: commit and push, nothing else.

  _src/template.html      shared page layout (head, nav bar, footer)
  _src/pages/*.html       one file per page (home, teaching, students)
  _src/publications.json  all publications -> list page, one page each, home highlights
"""
import datetime
import html
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "_src"
SITE_URL = "https://www.kamarianakis.eu"      # canonical domain (see CNAME)
FEATURED_ON_HOME = 5

NAV = [  # (label, link, key used to highlight the current page)
    ("Home", "/#about", ""),
    ("CV", "/#CV", ""),
    ("Publications", "/#publications", ""),
    ("Teaching", "/teaching/", "teaching"),
    ("Students", "/students/", "students"),
    ("Contact", "/#contact", ""),
]

TYPES = {  # key used in publications.json -> label shown on the site
    "conference": "Conference paper",
    "journal": "Journal article",
    "preprint": "Preprint",
    "book-section": "Book section",
    "thesis": "Thesis",
}

e = html.escape


# ----------------------------------------------------------------- helpers
def strip_tags(s):
    return html.unescape(re.sub(r"<[^>]+>", "", s))


def truncate(text, limit=135):
    """Cut at a word boundary and add an ellipsis (the old list-page summary)."""
    text = " ".join(text.split())
    if len(text) <= limit:
        return text
    return text[:limit].rsplit(" ", 1)[0].rstrip(",;:") + " …"


def authors_html(pub):
    return ", ".join(e(a) for a in pub["authors"])


def venue_html(pub):
    v = pub.get("venue", "").strip()
    if not v:
        return ""
    return v if strip_tags(v).rstrip().endswith(".") else v + "."


def pub_year(pub):
    return pub["date"][:4]


def pub_month_year(pub):
    d = datetime.date.fromisoformat(pub["date"])
    return d.strftime("%B, %Y")


def pub_url(pub):
    return f"/publication/{pub['slug']}/"


def buttons(pub, cls="btn btn-sm"):
    out = []
    folder = ROOT / "publication" / pub["slug"]
    if pub.get("preprint"):
        out.append(f'<a class="{cls}" href="{pub_url(pub)}{e(pub["preprint"])}" target="_blank" rel="noopener">Preprint</a>')
    if (folder / "cite.bib").exists():
        out.append(f'<a class="{cls} js-cite" href="#" data-bib="{pub_url(pub)}cite.bib">Cite</a>')
    if pub.get("doi"):
        out.append(f'<a class="{cls}" href="https://doi.org/{e(pub["doi"])}" target="_blank" rel="noopener">DOI</a>')
    if pub.get("url"):
        out.append(f'<a class="{cls}" href="{e(pub["url"])}" target="_blank" rel="noopener">URL</a>')
    return "\n        ".join(out)


# ----------------------------------------------------------------- publications
def load_publications():
    pubs = json.loads((SRC / "publications.json").read_text(encoding="utf-8"))
    pubs = [p for p in pubs if not p.get("draft")]
    for p in pubs:
        if p["type"] not in TYPES:
            sys.exit(f"{p['slug']}: unknown type {p['type']!r}; use one of {', '.join(TYPES)}")
        if not (ROOT / "publication" / p["slug"]).is_dir():
            print(f"note: creating folder publication/{p['slug']}/")
            (ROOT / "publication" / p["slug"]).mkdir(parents=True)
        # exact-case match: macOS ignores case, GitHub Pages (Linux) does not
        if p.get("preprint") and p["preprint"] not in os.listdir(ROOT / "publication" / p["slug"]):
            print(f"warning: {p['slug']}: preprint file {p['preprint']} not found (check upper/lower case)", file=sys.stderr)
    pubs.sort(key=lambda p: p["date"], reverse=True)
    return pubs


def pub_list_item(pub):
    summary = truncate(pub["abstract"]) if pub.get("abstract") else ""
    haystack = " ".join([pub["title"], *pub["authors"], pub.get("abstract", ""), strip_tags(pub.get("venue", ""))]).lower()
    summary_html = f'\n      <a href="{pub_url(pub)}" class="summary"><span>{e(summary)}</span></a>' if summary else ""
    return f"""    <article class="pub-item" data-type="{pub['type']}" data-year="{pub_year(pub)}" data-text="{e(haystack)}">
      <h3 class="pub-title"><a href="{pub_url(pub)}">{e(pub['title'])}</a></h3>{summary_html}
      <div class="pub-authors">{authors_html(pub)}</div>
      <div class="btn-row">
        {buttons(pub)}
      </div>
    </article>"""


def publications_page(pubs):
    years = sorted({pub_year(p) for p in pubs}, reverse=True)
    types = [t for t in TYPES if any(p["type"] == t for p in pubs)]
    type_opts = "\n".join(f'      <option value="{t}">{TYPES[t]}</option>' for t in types)
    year_opts = "\n".join(f'      <option value="{y}">{y}</option>' for y in years)
    items = "\n".join(pub_list_item(p) for p in pubs)
    return f"""<section class="container page">
  <h1>Publications</h1>
  <div class="filters" id="pub-filters">
    <input type="search" id="pub-search" placeholder="Search..." autocomplete="off" spellcheck="false">
    <select id="pub-type">
      <option value="">Type</option>
{type_opts}
    </select>
    <select id="pub-year">
      <option value="">Date</option>
{year_opts}
    </select>
  </div>
  <div id="pub-list">
{items}
  </div>
  <p id="pub-empty" class="muted" hidden>No publications match the filters.</p>
</section>
"""


def publication_page(pub):
    abstract = ""
    if pub.get("abstract"):
        abstract = f'    <h3>Abstract</h3>\n    <p class="pub-abstract">{e(pub["abstract"])}</p>\n'
    venue = ""
    if pub.get("venue"):
        venue = f'      <div class="meta-row"><div class="meta-name">Publication</div><div>{pub["venue"]}</div></div>\n'
    return f"""<article class="container narrow page">
  <h1>{e(pub['title'])}</h1>
  <div class="pub-meta">
    <div>{authors_html(pub)}</div>
    <div class="pub-date">{pub_month_year(pub)}</div>
  </div>
  <div class="btn-row">
    {buttons(pub, "btn")}
  </div>
{abstract}  <div class="meta-table">
      <div class="meta-row"><div class="meta-name">Type</div><div><a href="/publication/?type={pub['type']}">{TYPES[pub['type']]}</a></div></div>
{venue}  </div>
</article>
"""


def featured_html(pubs):
    items = []
    for p in [p for p in pubs if p.get("featured")][:FEATURED_ON_HOME]:
        venue = venue_html(p)
        items.append(f"""        <div class="pub-cite">
          <i class="ico regular pub-icon">&#xf15c;</i>
          <span class="pub-authors">{authors_html(p)}</span> ({pub_year(p)}).
          <a href="{pub_url(p)}">{e(p['title'])}</a>{'.' if not p['title'].rstrip().endswith(('?', '!', '.')) else ''}
          {venue}
          <div class="btn-row">
            {buttons(p)}
          </div>
        </div>""")
    return "\n".join(items)


# ----------------------------------------------------------------- pages
def read_page(path):
    """A page file starts with <!-- key: value --> lines, then the HTML body."""
    text = path.read_text(encoding="utf-8")
    meta = {}
    while True:
        m = re.match(r"\s*<!--\s*(title|path|nav|scripts|description):\s*(.*?)\s*-->[ \t]*\n", text)
        if not m:
            break
        meta[m.group(1)] = m.group(2)
        text = text[m.end():]
    return meta, text.strip("\n") + "\n"


def nav_html(active):
    lines = []
    for label, link, key in NAV:
        cls = "nav-link active" if key and key == active else "nav-link"
        lines.append(f'        <a class="{cls}" href="{link}">{label}</a>')
    return "\n".join(lines)


def render(template, *, title, description, path, content, nav="", scripts=(), body_class=""):
    canonical = f"{SITE_URL}/{path[:-10] if path.endswith('index.html') else path}"
    script_tags = "\n".join(f'  <script src="/js/{s}"></script>' for s in scripts)
    values = {
        "title": e(title),
        "description": e(description),
        "canonical": canonical,
        "site_url": SITE_URL,
        "nav": nav_html(nav),
        "content": content.rstrip("\n"),
        "scripts": script_tags,
        "body_class": body_class,
        "year": str(datetime.date.today().year),
    }
    out = template
    for k, v in values.items():
        out = out.replace("{{" + k + "}}", v)
    return out


def write(path, text):
    target = ROOT / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding="utf-8")
    written.append(path)


written = []


def main():
    template = (SRC / "template.html").read_text(encoding="utf-8")
    pubs = load_publications()
    site_title = "Manos Kamarianakis"

    for page in sorted((SRC / "pages").glob("*.html")):
        meta, body = read_page(page)
        body = body.replace("{{featured}}", featured_html(pubs))
        title = meta["title"] if meta["title"] == site_title else f"{meta['title']} | {site_title}"
        scripts = [s.strip() for s in meta.get("scripts", "").split(",") if s.strip()]
        write(meta["path"], render(template, title=title, description=meta.get("description", ""),
                                   path=meta["path"], content=body, nav=meta.get("nav", ""),
                                   scripts=scripts, body_class="home" if meta["path"] == "index.html" else ""))

    write("publication/index.html", render(
        template, title=f"Publications | {site_title}", description="Publications of Manos Kamarianakis.",
        path="publication/index.html", content=publications_page(pubs), scripts=["publications.js"]))

    for p in pubs:
        desc = truncate(p["abstract"], 160) if p.get("abstract") else p["title"]
        write(f"publication/{p['slug']}/index.html", render(
            template, title=f"{p['title']} | {site_title}", description=desc,
            path=f"publication/{p['slug']}/index.html", content=publication_page(p)))

    write("404.html", render(
        template, title=f"Page not found | {site_title}", description="Page not found.", path="404.html",
        content='<section class="container narrow page"><h1>Page not found</h1>'
                '<p>Perhaps you were looking for one of these?</p><ul>'
                '<li><a href="/">Home</a></li><li><a href="/publication/">Publications</a></li>'
                '<li><a href="/teaching/">Teaching</a></li><li><a href="/students/">Students</a></li></ul></section>'))

    urls = ["", "publication/", "teaching/", "students/"] + [f"publication/{p['slug']}/" for p in pubs]
    entries = "\n".join(f"  <url><loc>{SITE_URL}/{u}</loc></url>" for u in urls)
    write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n'
                         '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + entries + "\n</urlset>\n")
    write("robots.txt", f"User-agent: *\n\nSitemap: {SITE_URL}/sitemap.xml\n")

    print(f"Wrote {len(written)} files ({len(pubs)} publications).")


if __name__ == "__main__":
    main()
