#!/usr/bin/env python3
"""
Academic events: optimized photos + the HTML for the Academic Journey section, the homepage
highlights and the gallery buttons used in Conferences, Awards and Education.

    python3 tools/build_events.py      # (re)creates the web images from Pictures_Linkdin/  (needs Pillow)
    python3 tools/build.py             # writes the HTML regions into index.html

Single source of truth: data/events.json (one record per event).
 * photos[]       - published photos: src (path inside Pictures_Linkdin/), alt, caption, optional fit="contain"
 * hold_photos[]  - photos that exist but are NOT published (people/permission/privacy review)
 * hold: true     - the whole event is not published yet
 * verify: true   - date or detail still to be confirmed (listed by build.py)
Originals in Pictures_Linkdin/ are never modified; web copies go to assets/events/ with metadata stripped.
"""
import json, html, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EV_FILE = ROOT / "data" / "events.json"
SITE = ROOT / "data" / "site.json"
SRC = ROOT / "Pictures_Linkdin"
OUT = ROOT / "assets" / "events"
CATS = [("conferences", "Conferences"), ("research", "Research"), ("publications", "Publications"),
        ("awards", "Awards and scholarships"), ("milestones", "Academic milestones")]
CAT_LABEL = dict(CATS)
CAT_SINGLE = {"conferences": "Conference", "research": "Research", "publications": "Publication",
              "awards": "Award", "milestones": "Milestone"}
INITIAL = 6
e = lambda s: html.escape(str(s), quote=True)


def load():
    return json.loads(EV_FILE.read_text(encoding="utf8"))


def events():
    """published events, newest first"""
    ev = [x for x in load()["events"] if not x.get("hold")]
    return sorted(ev, key=lambda x: x["date"], reverse=True)


def process_images():
    from PIL import Image, ImageOps
    data = load()
    n = 0
    for ev in data["events"]:
        if ev.get("hold"):
            continue
        for i, p in enumerate(ev["photos"], 1):
            src = SRC / p["src"]
            im = ImageOps.exif_transpose(Image.open(src)).convert("RGB")      # bakes in rotation, drops all metadata
            w, h = im.size
            d = OUT / ev["id"]
            d.mkdir(parents=True, exist_ok=True)
            full = d / f"{ev['id']}-{i}.webp"
            thumb = d / f"{ev['id']}-{i}-thumb.webp"
            im.save(full, "WEBP", quality=84, method=6)
            t = im.copy()
            if w > 560:
                t = t.resize((560, round(h * 560 / w)), Image.LANCZOS)
            t.save(thumb, "WEBP", quality=80, method=6)
            p.update({"file": full.relative_to(ROOT).as_posix(), "thumb": thumb.relative_to(ROOT).as_posix(),
                      "w": w, "h": h, "tw": t.size[0], "th": t.size[1]})
            n += 1
    EV_FILE.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf8")
    print(f"{n} photos optimized into assets/events/")


# ------------------------------------------------------------------ helpers
def by_id(i):
    return next((x for x in events() if x["id"] == i), None)


def cover(ev):
    return ev["photos"][0] if ev.get("photos") else None


def img_tag(p, alt=None, sizes="(max-width: 700px) 92vw, 320px", eager=False):
    lazy = "" if eager else 'loading="lazy" '
    ratio_cls = " is-portrait" if p["h"] > p["w"] * 1.1 else ""
    return (f'<img src="{e(p["thumb"])}" srcset="{e(p["thumb"])} {p["tw"]}w, {e(p["file"])} {p["w"]}w" sizes="{sizes}" '
            f'width="{p["tw"]}" height="{p["th"]}" alt="{e(alt if alt is not None else p["alt"])}" '
            f'{lazy}decoding="async" class="jimg{ratio_cls}">')


def short(text):
    return re.split(r"(?<=[.!?])\s", text.strip())[0]


def pub_doi():
    d = json.loads(SITE.read_text(encoding="utf8"))
    return {p["id"]: p.get("doi") for p in d["publications"]}


def open_button(ev, label=None, cls="talk-link jopen"):
    """gallery trigger used inside existing sections (Conferences, Awards, Education)"""
    n = len(ev.get("photos", []))
    if not n:
        return ""
    txt = label or (f"Photo gallery ({n})" if n > 1 else "Photo")
    return (f'<button type="button" class="{cls}" data-gallery="{e(ev["id"])}" data-index="0" '
            f'aria-haspopup="dialog" aria-label="{e(txt)}: {e(ev["title"])}">{e(txt)}</button>')


def talk_button(pub):
    ev = next((x for x in events() if x.get("talk") == pub), None)
    return open_button(ev) if ev else ""


EDU_LABEL = {"msc": "Graduation photos", "phd": "First seminar photos"}


def edu_button(key):
    ev = next((x for x in events() if x.get("edu") == key), None)
    return open_button(ev, EDU_LABEL[key], "edu-gallery jopen") if ev else ""


# ------------------------------------------------------------------ regions
def build_journey():
    ev = events()
    out, year = [], None
    for idx, x in enumerate(ev):
        y = x["date"][:4]
        if y != year:
            if year is not None:
                out.append("      </div>")
            out.append(f'      <div class="jyear" data-year="{y}">\n        <h3 class="jyear-label">{y}</h3>')
            year = y
        ph = x.get("photos", [])
        cats = " ".join(x["cats"])
        eyebrow = " · ".join(CAT_SINGLE[c] for c in x["cats"])
        media = ""
        if ph:
            c = cover(x)
            more = f'<span class="jcount" aria-hidden="true">+{len(ph) - 1} photo{"s" if len(ph) > 2 else ""}</span>' if len(ph) > 1 else ""
            label = f'View {len(ph)} photo{"s" if len(ph) > 1 else ""}: {x["title"]}'
            media = (f'<div class="jmedia"><button type="button" class="jphoto{" is-contain" if c["h"] > c["w"] * 1.1 else ""}" data-gallery="{e(x["id"])}" data-index="0" '
                     f'aria-haspopup="dialog" aria-label="{e(label)}">{img_tag(c)}{more}</button></div>')
        links = []
        if x.get("pub"):
            links.append(f'<a class="talk-link" href="#pub-{e(x["pub"])}">{"Proceedings paper" if x.get("talk") else "View in Publications"}</a>')
            doi = pub_doi().get(x["pub"])
            if doi:
                links.append(f'<a class="talk-link" href="https://doi.org/{e(doi)}" target="_blank" rel="noopener">DOI</a>')
        if x.get("talk"):
            links.append('<a class="talk-link" href="#talks">Conference entry</a>')
        if x.get("award"):
            links.append('<a class="talk-link" href="#awards">Awards</a>')
        loc = f'<p class="jmeta">{e(x["location"])}</p>' if x.get("location") else ""
        out.append(f'''        <article class="jevent{"" if ph else " jevent--text"}" id="journey-{e(x["id"])}" data-cats="{cats}" data-i="{idx}">
          <p class="when">{e(x["date_label"])}</p>
          {media}
          <div class="jbody">
            <p class="eyebrow">{e(eyebrow)}</p>
            <h4>{e(x["title"])}</h4>
            {loc}
            <p>{e(x["description"])}</p>
            <p class="jlinks">{"".join(links)}</p>
          </div>
        </article>''')
    out.append("      </div>")
    return "\n".join(out)


def build_highlights():
    hl = [x for x in events() if x.get("highlight") and x.get("photos")][:3]
    items = []
    for x in hl:
        c = cover(x)
        items.append(f'''        <a class="hl" href="#journey-{e(x["id"])}">
          <span class="hl-img">{img_tag(c, alt="", sizes="(max-width: 700px) 92vw, 280px")}</span>
          <span class="hl-date">{e(x["date_label"])}</span>
          <span class="hl-title">{e(x["title"])}</span>
          <span class="hl-text">{e(short(x["description"]))}</span>
        </a>''')
    return f'''    <div class="highlights" aria-labelledby="hl-h">
      <p class="eyebrow" id="hl-h">Recent highlights</p>
      <div class="hl-grid">
{chr(10).join(items)}
      </div>
      <a class="link-arrow hl-all" href="#journey">Explore the Academic Journey <svg viewBox="0 0 14 14" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M2 12 12 2M5 2h7v7"/></svg></a>
    </div>'''


def build_gallery_data():
    g = {x["id"]: {"title": x["title"], "date": x["date_label"],
                   "photos": [{"src": p["file"], "w": p["w"], "h": p["h"], "alt": p["alt"], "caption": p["caption"]} for p in x["photos"]]}
         for x in events() if x.get("photos")}
    return '<script type="application/json" id="gallery-data">' + json.dumps(g, ensure_ascii=False).replace("</", "<\\/") + "</script>"


def build_journey_meta():
    return json.dumps({"initial": INITIAL, "total": len(events()),
                       "cats": [[k, v] for k, v in CATS]}, ensure_ascii=False)


def report():
    """for build.py: what still needs the owner's review"""
    out = []
    for x in load()["events"]:
        if x.get("hold"):
            out.append(f"event on hold (not published): {x['id']}")
        if x.get("verify"):
            out.append(f"event details to verify: {x['id']}")
        for h in x.get("hold_photos", []):
            out.append(f"photo held for review: {h}")
    return out


if __name__ == "__main__":
    if "--report" in sys.argv:
        print("\n".join(report()))
    else:
        process_images()
