"""Render units/ and concepts/ into the static site under site/ (stdlib only).

    python build.py        # site/index.html, site/<concept>/, site/unidades/<unit>/ (+ estudiar.md)

The engine started as a copy of niche-mastery's build.py, minus the tutor's progress.
"""
import html
import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).parent
SITE = ROOT / "site"
EDGE_TYPES = ["requires", "contrasts", "see-also"]
SECTION_ORDER = ["Núcleo", "Herramientas", "Proyecto"]


def parse(path):
    """Frontmatter of flat `key: value` / `key: [a, b]` lines, then a Markdown body."""
    text = path.read_text(encoding="utf-8")
    m = re.match(r"---\n(.*?)\n---\n?(.*)", text, re.S)
    if not m:
        raise ValueError(f"{path}: missing frontmatter")
    meta = {"slug": path.stem}
    for line in m.group(1).splitlines():
        key, _, value = line.partition(":")
        value = value.strip()
        if value.startswith("["):
            meta[key.strip()] = [v.strip() for v in value.strip("[]").split(",") if v.strip()]
        else:
            meta[key.strip()] = value
    meta["body"] = m.group(2).strip()
    return meta


def inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", r'<a href="\2" rel="noopener">\1</a>', s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    return re.sub(r"\*(.+?)\*", r"<em>\1</em>", s)


def markdown(md):
    """Just what the entries use: ### heads, - and 1. lists, paragraphs, bold, italic, code, links."""
    out = []
    for block in re.split(r"\n\s*\n", md.strip()):
        lines = block.splitlines()
        if not lines:
            continue
        if block.startswith("### "):
            out.append(f"<h3>{inline(block[4:])}</h3>")
        elif all(re.match(r"(- |\d+\. )", l) for l in lines):
            tag = "ul" if lines[0].startswith("- ") else "ol"
            items = "".join(f"<li>{inline(re.sub(r'^(- |\d+\. )', '', l))}</li>" for l in lines)
            out.append(f"<{tag}>{items}</{tag}>")
        else:
            out.append(f"<p>{inline(' '.join(lines))}</p>")
    return "\n".join(out)


def sections(body):
    """`## Title` blocks of a unit body, in order: {title: markdown}."""
    out = {}
    for part in re.split(r"^## ", body, flags=re.M)[1:]:
        title, _, text = part.partition("\n")
        out[title.strip()] = text.strip()
    return out


def depth(slug, by_slug, seen=()):
    """Longest prerequisite chain under a concept."""
    if slug in seen:
        raise ValueError(f"requires cycle through {slug}")
    return max((1 + depth(r, by_slug, seen + (slug,)) for r in by_slug[slug].get("requires", [])), default=0)


def load(root):
    units = sorted((parse(p) for p in (root / "units").glob("*.md")), key=lambda u: int(u.get("order", 99)))
    concepts = [parse(p) for p in sorted((root / "concepts").glob("*.md"))]
    unit_slugs = {u["slug"] for u in units}
    by_slug = {c["slug"]: c for c in concepts}
    for c in concepts:
        if c.get("unit") not in unit_slugs:
            raise ValueError(f"{c['slug']}: unknown unit '{c.get('unit')}'")
        for t in EDGE_TYPES:
            for target in c.get(t, []):
                if target not in by_slug:
                    raise ValueError(f"{c['slug']}: {t} -> unknown concept '{target}'")
    for c in concepts:
        c["depth"] = depth(c["slug"], by_slug)
    sources_file = root / "sources.json"
    sources = json.loads(sources_file.read_text(encoding="utf-8")) if sources_file.exists() else []
    for s in sources:
        for t in s.get("concepts", []):
            if t not in by_slug:
                raise ValueError(f"source '{s['title']}': unknown concept '{t}'")
    return units, concepts, sources


def tier(c):
    return "básico" if c["depth"] <= 1 else "intermedio" if c["depth"] <= 3 else "avanzado"


def ordered(units, concepts):
    """Concepts unit by unit, foundations first inside each unit."""
    return [c for u in units for c in sorted((c for c in concepts if c["unit"] == u["slug"]),
                                             key=lambda c: (c["depth"], c["title"]))]


def graph(units, concepts):
    unit_i = {u["slug"]: i for i, u in enumerate(units)}
    unit_title = {u["slug"]: u["title"] for u in units}
    order = ordered(units, concepts)
    title_of = {c["slug"]: c["title"] for c in concepts}
    dependents = {c["slug"]: 0 for c in concepts}
    for c in concepts:
        for r in c.get("requires", []):
            dependents[r] += 1
    g = {"nodes": [], "links": []}
    for i, c in enumerate(order):
        g["nodes"].append({
            "id": c["slug"], "label": c["title"], "unit": unit_title[c["unit"]], "u": unit_i[c["unit"]] % 6, "i": i,
            "summary": c["summary"], "tier": tier(c), "written": bool(c["body"]), "weight": dependents[c["slug"]],
            "requires": [[s, title_of[s]] for s in c.get("requires", [])],
            "unlocks": [[x["slug"], x["title"]] for x in order if c["slug"] in x.get("requires", [])]})
        for t in EDGE_TYPES:
            for target in c.get(t, []):
                src, dst = (target, c["slug"]) if t == "requires" else (c["slug"], target)
                if t == "contrasts" and src > dst:
                    continue  # symmetric: drawn once, from the side whose slug sorts first
                g["links"].append({"source": src, "target": dst, "type": t})
    return g


def study_md(unit, concepts):
    """One Markdown file per unit, to import into LearnHarness as notes and study it with the tutor."""
    parts = [f"# {unit['title']}", unit.get("summary", "")]
    secs = sections(unit["body"])
    if "Núcleo" in secs:
        parts.append("## Núcleo\n\n" + secs["Núcleo"])
    for c in sorted(concepts, key=lambda c: (c["depth"], c["title"])):
        parts.append(f"## {c['title']}\n\n{c['summary']}" + (f"\n\n{c['intro']}" if c.get("intro") else "")
                     + (f"\n\n{c['body']}" if c["body"] else ""))
    if "Proyecto" in secs:
        parts.append("## Proyecto\n\n" + secs["Proyecto"])
    return "\n\n".join(p for p in parts if p).replace("\n### ", "\n#### ") + "\n"


# ---------- rendering ----------

KIND_ORDER = ["Artículo", "Paper", "Libro", "Curso", "Blog", "Referencia", "Herramienta"]


def source_item(s):
    title = html.escape(s["title"])
    head = f'<a href="{html.escape(s["url"])}" rel="noopener">{title}</a>' if s.get("url") else f"<cite>{title}</cite>"
    note = f'<p>{html.escape(s["note"])}</p>' if s.get("note") else ""
    return (f'<li class="source"><span class="source-kind">{html.escape(s["kind"])}</span>{head}'
            f'<span class="source-by">{html.escape(s.get("author", ""))}</span>{note}</li>')


def sources_html(sources):
    kinds = sorted({s["kind"] for s in sources}, key=lambda k: KIND_ORDER.index(k) if k in KIND_ORDER else 99)
    groups = "".join(f'<div class="source-group"><h3>{html.escape(k)}</h3><ul class="sources">'
                     f'{"".join(source_item(s) for s in sources if s["kind"] == k)}</ul></div>' for k in kinds)
    return f'<div class="source-groups">{groups}</div>'


def render(template, values):
    """Fill {{KEY}} slots; CSS is inlined with the Hallmark stamp kept as its first line."""
    page_css = (ROOT / "web" / "page.css").read_text(encoding="utf-8")
    stamp = page_css[:page_css.index("@import")]
    css = stamp + "\n".join(
        line for f in ("tokens.css", "base.css", "page.css")
        for line in (ROOT / "web" / f).read_text(encoding="utf-8").splitlines()
        if not line.startswith("@import"))
    page = (ROOT / "web" / template).read_text(encoding="utf-8")
    shared = (ROOT / "web" / "shared.js").read_text(encoding="utf-8")
    for key, value in {"CSS": css, "SHARED_JS": shared, **values}.items():
        page = page.replace("{{" + key + "}}", value)
    return page


def pager(prev, nxt):
    cell = lambda item, rel, label: (f'<a class="pager-link pager-{rel}" href="{item[0]}"><span class="pager-label">{label}</span>'
                                     f'<span class="pager-title">{html.escape(item[1])}</span></a>' if item else "<span></span>")
    return f'<nav class="pager-links" aria-label="Anterior y siguiente">{cell(prev, "prev", "Anterior")}{cell(nxt, "next", "Siguiente")}</nav>'


def write_page(rel, base, title, description, body):
    out = SITE / rel / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(render("sub.html", {"BASE": base, "PAGE_TITLE": html.escape(title),
                                       "DESCRIPTION": html.escape(description), "BODY": body}), encoding="utf-8")


def build_site(root=ROOT):
    units, concepts, sources = load(root)
    order = ordered(units, concepts)
    by_slug = {c["slug"]: c for c in concepts}
    unit_n = {u["slug"]: n for n, u in enumerate(units, 1)}
    unit_of = {u["slug"]: u for u in units}
    color = lambda slug: f"var(--unit-{(unit_n[slug] - 1) % 6})"
    if SITE.exists():
        shutil.rmtree(SITE)

    # ---- concept pages: site/<concept>/ ----
    link = lambda s: f'<a href="../{s}/">{html.escape(by_slug[s]["title"])}</a>'
    for i, c in enumerate(order):
        s, u = c["slug"], unit_of[c["unit"]]
        unlocks = [x["slug"] for x in order if s in x.get("requires", [])]
        facts = [f'<dt>Unidad</dt><dd><a href="../unidades/{u["slug"]}/">{unit_n[u["slug"]]}. {html.escape(u["title"])}</a></dd>',
                 f"<dt>Dificultad</dt><dd>{tier(c)}</dd>"]
        for label, items in (("Necesita", c.get("requires", [])), ("Destraba", unlocks),
                             ("Contrasta con", c.get("contrasts", [])), ("Ver también", c.get("see-also", []))):
            if items:
                facts.append(f"<dt>{label}</dt><dd>{', '.join(link(x) for x in items)}</dd>")
        mine = [x for x in sources if s in x.get("concepts", [])]
        refs = (f'<section class="sub-sources"><h2 class="sub-h2">Para profundizar</h2><ul class="sources">'
                f'{"".join(source_item(x) for x in mine)}</ul></section>' if mine else "")
        text = (f'<p class="intro">{html.escape(c["intro"])}</p>' if c.get("intro") else "") + markdown(c["body"]) if c["body"] else (
            '<p class="sub-note">Esta entrada todavía no está escrita. El resumen de arriba y la ficha ya dicen dónde encaja.</p>')
        prev = (f'../{order[i - 1]["slug"]}/', order[i - 1]["title"]) if i else None
        nxt = (f'../{order[i + 1]["slug"]}/', order[i + 1]["title"]) if i + 1 < len(order) else None
        body = (f'<article class="sub-entry" style="--u: {color(u["slug"])}"><div class="sub-main">'
                f'<header><p class="sub-kicker"><a href="../unidades/{u["slug"]}/">Unidad {unit_n[u["slug"]]}, {html.escape(u["title"])}</a></p>'
                f'<h1>{html.escape(c["title"])}</h1><p class="lede">{html.escape(c["summary"])}</p></header>'
                f'<div class="entry-body">{text}</div>{refs}</div>'
                f'<aside class="infobox" aria-label="Ficha"><p class="infobox-title">Ficha</p><dl class="relations">{"".join(facts)}</dl></aside>'
                f'</article>{pager(prev, nxt)}')
        write_page(s, "../", c["title"], c["summary"], body)

    # ---- unit pages: site/unidades/<unit>/ ----
    rows_of = {}
    for n, u in enumerate(units, 1):
        cs = [c for c in order if c["unit"] == u["slug"]]
        secs = sections(u["body"])
        written = sum(1 for c in cs if c["body"])
        rows = "".join(
            f'<li class="concept-row"><span class="concept-n">{k}</span><div><a href="../../{c["slug"]}/">{html.escape(c["title"])}</a>'
            f'<p>{html.escape(c["summary"])}</p></div><span class="concept-state">{tier(c)}</span></li>'
            for k, c in enumerate(cs, 1))
        rows_of[u["slug"]] = cs
        mine = [x for x in sources if any(c["slug"] in x.get("concepts", []) for c in cs)]
        refs = (f'<section class="sub-sources" id="fuentes"><h2 class="sub-h2">Fuentes de la unidad</h2><ul class="sources">'
                f'{"".join(source_item(x) for x in mine)}</ul></section>' if mine else "")
        ids = {"Núcleo": "nucleo", "Proyecto": "proyecto"}
        block = lambda key, cls="": (f'<section class="unit-section {cls}" id="{ids[key]}"><h2 class="sub-h2">{key}</h2>'
                                     f'<div class="entry-body">{markdown(secs[key])}</div></section>' if key in secs else "")
        if secs:
            tools = ""
            if "Herramientas" in secs:
                tools = (f'<section class="unit-section unit-tools" id="herramientas"><h2 class="sub-h2">Herramientas '
                         f'<span class="dated">a {html.escape(u.get("tools-as-of", "fecha sin indicar"))}</span></h2>'
                         f'<div class="entry-body">{markdown(secs["Herramientas"])}</div></section>')
            study = (f'<aside class="study" id="estudiar"><div><p class="study-title">Estudiala con un tutor</p>'
                     f'<p>Toda la unidad en un Markdown para importar en LearnHarness, que te mide, arma el plan y te la enseña paso a paso.</p></div>'
                     f'<a class="btn" href="./estudiar.md" download="{u["slug"]}.md">Bajar la unidad</a></aside>')
            content = (block("Núcleo") + f'<section id="conceptos"><h2 class="sub-h2">Conceptos</h2><ol class="concept-list">{rows}</ol></section>'
                       + tools + block("Proyecto", "unit-project") + study)
            (SITE / "unidades" / u["slug"]).mkdir(parents=True, exist_ok=True)
            (SITE / "unidades" / u["slug"] / "estudiar.md").write_text(study_md(u, cs), encoding="utf-8")
        else:
            content = (f'<p class="sub-note">Esta unidad todavía no está escrita. Ya tiene su mapa: estos son sus conceptos.</p>'
                       f'<section id="conceptos"><h2 class="sub-h2">Conceptos</h2><ol class="concept-list">{rows}</ol></section>')
        prev = (f'../{units[n - 2]["slug"]}/', f"{n - 1}. {units[n - 2]['title']}") if n > 1 else None
        nxt = (f'../{units[n]["slug"]}/', f"{n + 1}. {units[n]['title']}") if n < len(units) else None
        state = "escrita" if secs else "en preparación"
        nav = [(k, label) for k, label in (("nucleo", "Núcleo"), ("conceptos", "Conceptos"), ("herramientas", "Herramientas"),
                                            ("proyecto", "Proyecto"), ("estudiar", "Estudiar con un tutor"), ("fuentes", "Fuentes"))
               if (k in ("conceptos",)) or (k == "fuentes" and mine) or (secs and k in ("nucleo", "herramientas", "proyecto", "estudiar"))]
        facts = (f"<dt>Unidad</dt><dd>{n} de {len(units)}</dd><dt>Estado</dt><dd>{state}</dd>"
                 f"<dt>Conceptos</dt><dd>{len(cs)}, {written} con entrada completa</dd>"
                 + (f'<dt>Herramientas</dt><dd>al {html.escape(u.get("tools-as-of", ""))}</dd>' if "Herramientas" in secs else "")
                 + f'<dt>En esta página</dt><dd><ul class="unit-nav">{"".join(f"<li><a href=#{k}>{label}</a></li>" for k, label in nav)}</ul></dd>')
        dl = f'<a class="btn" href="./estudiar.md" download="{u["slug"]}.md">Bajar para LearnHarness</a>' if secs else ""
        body = (f'<article class="sub-entry" style="--u: {color(u["slug"])}"><div class="sub-main">'
                f'<header><p class="sub-kicker">Unidad {n} de {len(units)}, {state}</p><h1>{html.escape(u["title"])}</h1>'
                f'<p class="lede">{html.escape(u["summary"])}</p></header>'
                f'{content}{refs}</div>'
                f'<aside class="infobox" aria-label="Ficha"><p class="infobox-title">Ficha</p><dl class="relations">{facts}</dl>{dl}</aside>'
                f'</article>{pager(prev, nxt)}')
        write_page(f"unidades/{u['slug']}", "../../", u["title"], u["summary"], body)

    # ---- home: site/index.html ----
    phases = []
    for n, u in enumerate(units, 1):
        cs = rows_of[u["slug"]]
        steps = "".join(f'<li class="step step-{"done" if c["body"] else "locked"}"><a href="./{c["slug"]}/">{html.escape(c["title"])}</a>'
                        f'<span class="step-meta">{tier(c)}</span></li>' for c in cs)
        when = "Escrita" if u["body"] else "En preparación"
        phases.append(
            f'<li class="phase" id="unidad-{n}" style="--u: {color(u["slug"])}"><details open>'
            f'<summary><span class="phase-n">Unidad {n}</span><h3>{html.escape(u["title"])}</h3>'
            f'<span class="phase-when">{when}</span><span class="phase-count">{len(cs)}</span></summary>'
            f'<div class="phase-body"><div class="phase-inner"><a class="phase-more" href="./unidades/{u["slug"]}/">Abrir<span class="phase-more-long">&nbsp;la unidad</span></a>'
            f'<ol class="steps">{steps}</ol></div></div></details></li>')
    unit_chips = "".join(f'<button type="button" class="chip" aria-pressed="false" data-unit="{html.escape(u["title"])}" '
                         f'style="--u: {color(u["slug"])}"><span class="swatch" aria-hidden="true"></span>{html.escape(u["title"])}</button>'
                         for u in units)
    written_units = [u for u in units if u["body"]]
    featured = "".join(
        f'<li class="frontier-item" style="--u: {color(u["slug"])}"><span class="frontier-unit">Unidad {unit_n[u["slug"]]}</span>'
        f'<a href="./unidades/{u["slug"]}/">{html.escape(u["title"])}</a><p>{html.escape(u["summary"])}</p></li>' for u in written_units)
    words = "".join(f'<span class="word" aria-hidden="true"><span class="word-in" style="--i:{i}">{w}</span></span> '
                    for i, w in enumerate(["Software", "moderno"]))
    SITE.mkdir(exist_ok=True)
    (SITE / "index.html").write_text(render("template.html", {
        "TITLE_WORDS": words.strip(), "GRAPH": json.dumps(graph(units, concepts), ensure_ascii=False).replace("</", "<\\/"),
        "UNIT_CHIPS": unit_chips, "PHASES": "\n".join(phases), "SOURCES": sources_html(sources),
        "FEATURED": featured, "FEATURED_COLS": str(max(1, min(3, len(written_units)))),
        "N_UNITS": str(len(units)), "N_CONCEPTS": str(len(concepts)),
        "N_WRITTEN": str(sum(1 for c in concepts if c["body"])), "N_SOURCES": str(len(sources)),
    }), encoding="utf-8")
    return SITE / "index.html"


if __name__ == "__main__":
    print(build_site())
