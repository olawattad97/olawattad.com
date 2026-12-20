#!/usr/bin/env python3
"""
Rebuilds the data-driven parts of index.html from data/site.json.

    python3 tools/build.py

What it does (standard library only, no installs):
  * rewrites every region of index.html between <!-- BUILD:name --> and <!-- /BUILD:name -->
    (publications, talks, awards, teaching, news, achievements, CV and profile links, JSON-LD)
  * writes sitemap.xml, robots.txt and assets/Wattad-publications.bib
  * prints warnings for anything that still needs confirming (flags in data/site.json)

Everything outside those marked regions (bio, research cards, education, styling) is
ordinary hand-written HTML and is never touched.
"""
import json, re, sys, html
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_events as EV

ROOT = Path(__file__).resolve().parent.parent
D = json.loads((ROOT / "data" / "site.json").read_text(encoding="utf8"))
INDEX = ROOT / "index.html"

ARROW = '<svg viewBox="0 0 14 14" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M2 12 12 2M5 2h7v7"/></svg>'
LINKEDIN = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M4.98 3.5A2.5 2.5 0 1 1 5 8.5a2.5 2.5 0 0 1-.02-5ZM3 9h4v12H3zM10 9h3.8v1.7h.05c.53-1 1.83-2 3.77-2 4 0 4.75 2.6 4.75 6V21h-4v-5.5c0-1.3 0-3-1.85-3s-2.1 1.4-2.1 2.9V21h-4z"/></svg>'
SCHOLAR = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M2 9.5 12 4l10 5.5-10 5.5z"/><path d="M6 12v4.5c0 1.5 2.7 3 6 3s6-1.5 6-3V12"/><path d="M22 9.5V15"/></svg>'
RGATE = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="2"/><path d="M8 17V8h3.5a2.5 2.5 0 0 1 0 5H8m3 0 3 4M15 7h2.5"/></svg>'
ORCID = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M9 8v8M12 8h1.5a2 2 0 0 1 0 8H12z"/></svg>'
DOC = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M6 3h8l4 4v14H6z"/><path d="M14 3v4h4M9 12h6M9 16h6"/></svg>'

LAUREL_REF = "#laurel"   # the shared laurel <symbol> already defined in index.html
warnings = []

e = html.escape


def initials(full):
    parts = full.split()
    fam = parts[-1]
    giv = " ".join(p[0] + "." for p in parts[:-1])
    return f"{giv} {fam}"


def authors_html(p):
    out = []
    for a in p["authors"]:
        t = e(initials(a))
        out.append(f'<b class="me">{t}</b>' if a == "Ola Wattad" else t)
    s = ", ".join(out)
    if p.get("et_al"):
        s += " et al."
    return s


def authors_plain(p):
    s = ", ".join(initials(a) for a in p["authors"])
    return s + (" et al." if p.get("et_al") else "")


def doi_url(p):
    return f"https://doi.org/{p['doi']}" if p.get("doi") else ""


def cite_text(p):
    a = authors_plain(p)
    t = p["title"].rstrip(".")
    y = p["year"]
    if p["type"] == "journal" and p.get("venue"):
        vol = p.get("volume", "")
        iss = f"({p['issue']})" if p.get("issue") else ""
        art = f" {p['article']}" if p.get("article") else ""
        s = f"{a}, {t}, {p['venue']} {vol}{iss} ({y}){art}."
    elif p["type"] == "chapter":
        s = f"{a}, {t}, in: {p['venue']}, {p['publisher']}, {y}, pp. {p['pages']}."
    elif p["type"] == "conference":
        pg = f", pp. {p['pages']}" if p.get("pages") else ""
        s = f"{a}, {t}, in: {p['venue']}, {y}{pg}."
    else:
        st = p["status"].capitalize()
        s = f"{a}, {t}. {st}."
    if p.get("doi"):
        s += f" {doi_url(p)}"
    return re.sub(r"\s+", " ", s)


def bib_key(p):
    first = p["authors"][0].split()[-1].lower()
    yr = re.sub(r"\D", "", str(p["year"])) or "nd"
    slug = re.sub(r"[^a-z0-9]", "", p["id"].split("-")[0])
    return f"{first}{yr}{slug}"


def bibtex(p):
    if p["status"] == "under revision":
        return ""
    names = " and ".join(f"{a.split()[-1]}, {' '.join(a.split()[:-1])}" for a in p["authors"])
    f = {"author": names + (" and others" if p.get("et_al") else ""), "title": "{" + p["title"] + "}"}
    if p["type"] == "journal" and p["status"] == "published":
        kind = "article"
        f.update(journal=p["venue"], year=str(p["year"]), volume=p.get("volume"), number=p.get("issue"), pages=p.get("article"))
    elif p["type"] == "journal":
        kind = "unpublished"
        f.update(note="In press")
    elif p["type"] == "chapter":
        kind = "incollection"
        f.update(booktitle=p["venue"], publisher=p["publisher"], year=str(p["year"]), pages=p["pages"].replace("–", "--"))
    else:
        kind = "inproceedings"
        f.update(booktitle=p["venue"], year=str(p["year"]), pages=(p.get("pages") or "").replace("–", "--") or None)
    if p.get("doi"):
        f["doi"] = p["doi"]
    f = {k: (v.replace("—", "---").replace("–", "--") if isinstance(v, str) and k != "pages" else v) for k, v in f.items()}
    body = ",\n".join(f"  {k} = {{{v}}}" if k != "title" else f"  title = {v}" for k, v in f.items() if v)
    return f"@{kind}{{{bib_key(p)},\n{body}\n}}"


def attr(s):
    return e(s, quote=True).replace("\n", "&#10;")


# ---------------------------------------------------------------- publications
def pub_article(p):
    cites = cite_text(p)
    bib = bibtex(p)
    yr = p["year"]
    dy = str(yr) if str(yr).isdigit() else "—"
    ptype = p["type"] if p["status"] == "published" else "forthcoming"
    chips = ""
    if p["status"] == "in press":
        chips += '<span class="chip">In press</span>'
    if p["status"] == "under revision":
        chips += '<span class="chip">Under revision</span>'
    if p.get("q1"):
        chips += '<span class="chip">Q1</span>'
    if p.get("open_access"):
        chips += '<span class="chip">Open access</span>'

    if p["type"] == "journal" and p.get("venue"):
        vol = p.get("volume", "")
        iss = f"({p['issue']})" if p.get("issue") else ""
        art = f", {p['article']}" if p.get("article") else ""
        note = f" ({p['publisher_note']})" if p.get("publisher_note") else ""
        tailv = f", {e(vol)}{e(iss)}{e(art)}" if vol else (f"{e(art)}" if art else "")
        venue = f"<em>{e(p['venue'])}</em>{note}{tailv}"
    elif p["type"] == "journal":
        venue = ""   # status chip says it all until the journal name is added to data/site.json
        if p["status"] == "in press":
            warnings.append(f"{p['id']}: journal name missing (not in CV)")
    elif p["type"] == "chapter":
        venue = f"In <em>{e(p['venue'])}</em>, {e(p['publisher'])}, pp. {e(p['pages'])}"
    else:
        pg = f", pp. {e(p['pages'])}" if p.get("pages") else ""
        venue = e(p["venue"]) + pg

    rel = ""
    if p.get("related"):
        links = ", ".join(f'<a href="#research-{r}">{e(D["research"][r])}</a>' for r in p["related"])
        rel = f'<span class="pub-related">Related research: {links}</span>'
    btns = '<button type="button" class="pub-btn" data-copy="cite" hidden>Copy citation</button>'
    if bib:
        btns += '<button type="button" class="pub-btn" data-copy="bibtex" hidden>Copy BibTeX</button>'
    actions = f'<p class="pub-actions">{btns}{rel}</p>'

    if p.get("doi"):
        tail = f'<a class="link-arrow doi" href="{doi_url(p)}" target="_blank" rel="noopener">DOI {ARROW}</a>'
    else:
        label = {"in press": "In press", "under revision": "Under revision"}.get(p["status"], "Proceedings")
        tail = f'<span class="doi pending">{label}</span>'

    if p.get("authors_unconfirmed"):
        warnings.append(f"{p['id']}: author list not in CV, shown as first author only; confirm co-authors")
    if p.get("_flag"):
        warnings.append(f"{p['id']}: {p['_flag']}")

    return f'''      <article class="pub" id="pub-{p['id']}" data-type="{ptype}" data-year="{e(str(yr))}" data-cite="{attr(cites)}"{f' data-bibtex="{attr(bib)}"' if bib else ''}>
        <p class="year">{e(dy) if dy != "—" else e(str(yr))}</p>
        <div>
          <h3>{e(p['title'])}</h3>
          <p class="authors">{authors_html(p)}</p>
          <p class="venue">{venue}{chips}</p>
          {actions}
        </div>
        {tail}
      </article>'''


def build_publications():
    P = D["publications"]
    groups = [
        ("Journal articles", [p for p in P if p["type"] == "journal" and p["status"] == "published"]),
        ("Under revision", [p for p in P if p["type"] == "journal" and p["status"] != "published"]),
        ("Book chapter", [p for p in P if p["type"] == "chapter"]),
        ("Conference papers", [p for p in P if p["type"] == "conference"]),
    ]
    out = []
    for name, items in groups:
        if not items:
            continue
        # published items: newest first; forthcoming keep file order
        if name != "Under revision":
            items = sorted(items, key=lambda p: -int(re.sub(r"\D", "", str(p["year"])) or 0))
        out.append(f'    <div class="pub-group">\n      <span class="eyebrow">{name}</span>\n' + "\n".join(pub_article(p) for p in items) + "\n    </div>")
    out.append(
        '    <p class="muted pub-foot">Full list on <a class="link-arrow" href="%s" target="_blank" rel="noopener">Google Scholar %s</a>'
        ' · <a class="link-arrow" href="assets/Wattad-publications.bib" download>Download BibTeX (.bib) %s</a></p>'
        % (e(D["profile"]["scholar"]), ARROW, ARROW)
    )
    return "\n".join(out)


# ---------------------------------------------------------------- talks
def build_talks():
    out = []
    for t in sorted(D["talks"], key=lambda t: t["sort"], reverse=True):
        links = f'<a class="talk-link" href="#pub-{t["pub"]}">Proceedings paper</a>' if t.get("pub") else ""
        links += " " + EV.talk_button(t.get("pub"))
        out.append(f'''      <article class="talk">
        <p class="when">{e(t['when'])}</p>
        <div>
          <p class="event">{e(t['event'])}</p>
          <p class="title">{e(t['title'])}</p>
          {links}
        </div>
        <p class="where">{e(t['where'])}<small>{e(t['role'])}</small></p>
      </article>''')
    return "\n".join(out)


# ---------------------------------------------------------------- awards
def build_awards():
    out = []
    ICONS = ["#award-doctoral", "#award-research", "#award-publication"]
    for i, a in enumerate(D["awards"]):
        ref = ICONS[i] if i < len(ICONS) else LAUREL_REF
        out.append(f'''      <article class="award">
        <svg class="laurel" viewBox="0 0 72 72" aria-hidden="true"><use href="{ref}"/></svg>
        <div>
          <h3>{e(a['title'])}</h3>
          <p class="by"><span class="year">{e(a['year'])}</span> · {e(a['by'])}</p>
        </div>
        <p>{e(a['text'])}</p>
      </article>''')
    return "\n".join(out)


# ---------------------------------------------------------------- teaching
def build_teaching():
    T = D["teaching"]
    courses = "\n".join(f"            <li>{e(c)}</li>" for c in T["courses"])
    return f'''        <div class="row">
          <p class="eyebrow">Role</p>
          <div>
            <p><strong>{e(T['role'])}</strong>, {e(T['institution'])} · {e(T['period'])}</p>
            <p>{e(T['responsibilities'])}</p>
          </div>
        </div>
        <div class="row">
          <p class="eyebrow">Courses</p>
          <div>
            <ul class="course-list">
{courses}
            </ul>
          </div>
        </div>
        <div class="row">
          <p class="eyebrow">Approach</p>
          <div>
            <p>{e(T['philosophy'])}</p>
          </div>
        </div>'''


# ---------------------------------------------------------------- news
def build_news():
    items = sorted(D["news"], key=lambda n: n["date"], reverse=True)[: D.get("news_limit", 5)]
    lis = []
    for n in items:
        link = f' <a class="news-link" href="{e(n["link"])}">Details</a>' if n.get("link") else ""
        lis.append(f'        <li><time datetime="{e(n["date"])}">{e(n["label"])}</time><p>{e(n["text"])}{link}</p></li>')
    return "\n".join(lis)


# ---------------------------------------------------------------- achievements
def build_achievements():
    P = D["publications"]
    nj = sum(1 for p in P if p["type"] == "journal" and p["status"] == "published")
    nch = sum(1 for p in P if p["type"] == "chapter")
    nt = len(D["talks"])
    na = len(D["awards"])
    yrs = sorted(int(t["sort"][:4]) for t in D["talks"])
    return f'''      <li><span class="eyebrow">Publications</span><strong>{nj} first-author journal articles and {nch} book chapter</strong></li>
      <li><span class="eyebrow">Conferences</span><strong>{nt} oral presentations, {yrs[0]}–{yrs[-1]}</strong></li>
      <li><span class="eyebrow">Awards</span><strong>{na} awards, grants and scholarships</strong></li>
      <li><span class="eyebrow">Teaching</span><strong>University teaching assistant since {D['teaching']['since']}</strong></li>'''


# ---------------------------------------------------------------- CV + profile links
def build_hero_cta():
    c = D["cv"]
    return f'''        <div class="hero-cta">
          <a class="link-arrow" href="#publications">Publications {ARROW}</a>
          <a class="link-arrow" href="{e(c['file'])}" target="_blank" rel="noopener" type="application/pdf">{e(c['label'])} {ARROW}</a>
          <span class="cv-meta">Updated {e(c['updated'])}</span>
        </div>'''


def build_socials():
    pr, c = D["profile"], D["cv"]
    s = [f'          <a href="{e(c["file"])}" target="_blank" rel="noopener" type="application/pdf">\n            {DOC}\n            {e(c["label"])} · updated {e(c["updated"])}\n          </a>']
    for name, key, svg in [("LinkedIn", "linkedin", LINKEDIN), ("Google Scholar", "scholar", SCHOLAR), ("ResearchGate", "researchgate", RGATE)]:
        s.append(f'          <a href="{e(pr[key])}" target="_blank" rel="noopener">\n            {svg}\n            {name}\n          </a>')
    if pr.get("orcid"):
        s.append(f'          <a href="https://orcid.org/{e(pr["orcid"])}" target="_blank" rel="noopener">\n            {ORCID}\n            ORCID\n          </a>')
    return "\n".join(s)


# ---------------------------------------------------------------- JSON-LD
def build_jsonld():
    pr, site = D["profile"], D["site"]
    same = [pr["scholar"], pr["linkedin"], pr["researchgate"]]
    if pr.get("orcid"):
        same.append(f"https://orcid.org/{pr['orcid']}")
    person = {
        "@type": "Person", "@id": site["url"] + "#person", "name": site["name"], "url": site["url"],
        "jobTitle": pr["job_title"], "email": "mailto:" + pr["email"],
        "image": site["url"] + site["og_image"],
        "affiliation": {"@type": "CollegeOrUniversity", "name": pr["affiliation"], "url": pr["affiliation_url"]},
        "alumniOf": {"@type": "CollegeOrUniversity", "name": pr["affiliation"]},
        "knowsAbout": pr["knows_about"], "sameAs": same,
    }
    graph = [person]
    for p in D["publications"]:
        if p["status"] != "published" or not p.get("doi"):
            continue
        a = {
            "@type": "ScholarlyArticle", "headline": p["title"], "name": p["title"],
            "datePublished": str(p["year"]), "url": doi_url(p), "sameAs": doi_url(p),
            "identifier": {"@type": "PropertyValue", "propertyID": "DOI", "value": p["doi"]},
            "author": [({"@id": site["url"] + "#person"} if n == "Ola Wattad" else {"@type": "Person", "name": n}) for n in p["authors"]],
        }
        if p["type"] == "journal":
            a["isPartOf"] = {"@type": "Periodical", "name": p["venue"]}
            if p.get("volume"):
                a["volumeNumber"] = p["volume"]
            if p.get("issue"):
                a["issueNumber"] = p["issue"]
        else:
            a["isPartOf"] = {"@type": "Book", "name": p["venue"].split(" — ")[0].split(",")[0]}
        graph.append(a)
    return '<script type="application/ld+json">\n' + json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, indent=1) + "\n</script>"


def build_edu(key):
    return lambda: ('<p class="edu-gal">' + EV.edu_button(key) + '</p>') if EV.edu_button(key) else ""


REGIONS = {
    "journey": EV.build_journey,
    "highlights": EV.build_highlights,
    "gallery-data": EV.build_gallery_data,
    "edu-msc": build_edu("msc"),
    "edu-phd": build_edu("phd"),
    "publications": build_publications,
    "talks": build_talks,
    "awards": build_awards,
    "teaching": build_teaching,
    "news": build_news,
    "hero-cta": build_hero_cta,
    "socials": build_socials,
    "jsonld": build_jsonld,
}


def main():
    src = INDEX.read_text(encoding="utf8")
    for name, fn in REGIONS.items():
        pat = re.compile(rf"(<!-- BUILD:{name} -->)(.*?)(<!-- /BUILD:{name} -->)", re.S)
        if not pat.search(src):
            sys.exit(f"marker BUILD:{name} not found in index.html")
        body = fn()
        src = pat.sub(lambda m: f"{m.group(1)}\n{body}\n{m.group(3)}", src, count=1)
    INDEX.write_text(src, encoding="utf8")

    site = D["site"]
    (ROOT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f'  <url><loc>{site["url"]}</loc><lastmod>{site["lastmod"]}</lastmod><changefreq>monthly</changefreq><priority>1.0</priority></url>\n'
        f'  <url><loc>{site["url"]}{D["cv"]["file"]}</loc><lastmod>{site["lastmod"]}</lastmod></url>\n</urlset>\n', encoding="utf8")
    (ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {site['url']}sitemap.xml\n", encoding="utf8")
    bibs = [b for b in (bibtex(p) for p in D["publications"]) if b]
    (ROOT / "assets" / "Wattad-publications.bib").write_text("\n\n".join(bibs) + "\n", encoding="utf8")

    if not D["profile"].get("orcid"):
        warnings.append("profile.orcid is empty: ORCID is not shown")
    print("Built index.html, sitemap.xml, robots.txt, assets/Wattad-publications.bib")
    for w in warnings + EV.report():
        print("  needs attention:", w)


if __name__ == "__main__":
    main()
