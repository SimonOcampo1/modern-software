"""python test_build.py: checks for the parts of build.py that can break silently."""
import tempfile
from pathlib import Path

import build


def write(root, rel, text):
    p = Path(root) / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


def tiny_site(root, extra_concept=""):
    write(root, "units/a.md", "---\ntitle: Unidad A\norder: 1\nsummary: s\ntools-as-of: enero\n---\n"
                              "## Núcleo\n\nTexto **fuerte** y `code`.\n\n### Sub\n\n- uno\n- dos\n\n## Herramientas\n\nHoy.\n\n## Proyecto\n\nHacé algo.\n")
    write(root, "units/b.md", "---\ntitle: Unidad B\norder: 2\nsummary: s\n---\n")
    write(root, "concepts/x.md", "---\ntitle: Equis\nunit: a\nsummary: sx\nrequires: []\ncontrasts: [y]\nsee-also: []\n---\n### Qué\n\nCuerpo.\n")
    write(root, "concepts/y.md", "---\ntitle: Ye\nunit: b\nsummary: sy\nrequires: [x]\ncontrasts: [x]\nsee-also: []\n---\n")
    if extra_concept:
        write(root, "concepts/z.md", extra_concept)
    write(root, "sources.json", '[{"title": "T", "author": "A", "kind": "Paper", "url": "https://e.x", "concepts": ["x"]}]')


def test_markdown():
    out = build.markdown("### Head\n\nUn `code` y [link](https://e.x) y **b**.\n\n1. a\n2. b")
    assert "<h3>Head</h3>" in out and "<code>code</code>" in out and "<strong>b</strong>" in out
    assert '<a href="https://e.x" rel="noopener">link</a>' in out and "<ol>" in out
    assert "<script>" not in build.markdown("<script>x</script>")


def test_sections():
    s = build.sections("## Núcleo\n\nuno\n\n### sub\n\ndos\n\n## Proyecto\n\ntres\n")
    assert list(s) == ["Núcleo", "Proyecto"] and "### sub" in s["Núcleo"] and s["Proyecto"] == "tres"
    assert build.sections("") == {}


def test_load_and_graph():
    with tempfile.TemporaryDirectory() as d:
        tiny_site(d)
        units, concepts, sources = build.load(Path(d))
        assert [u["slug"] for u in units] == ["a", "b"]
        g = build.graph(units, concepts)
        links = {(l["source"], l["target"], l["type"]) for l in g["links"]}
        # requires points prerequisite -> concept; contrasts is drawn once
        assert ("x", "y", "requires") in links
        assert sum(1 for l in g["links"] if l["type"] == "contrasts") == 1
        node = {n["id"]: n for n in g["nodes"]}
        assert node["x"]["written"] and not node["y"]["written"]
        assert node["y"]["requires"] == [["x", "Equis"]] and node["x"]["unlocks"] == [["y", "Ye"]]


def test_rejects_bad_refs():
    for bad in ("---\ntitle: Z\nunit: nope\nsummary: s\nrequires: []\n---\n",
                "---\ntitle: Z\nunit: a\nsummary: s\nrequires: [ghost]\n---\n",
                "---\ntitle: Z\nunit: a\nsummary: s\nrequires: [z]\n---\n"):
        with tempfile.TemporaryDirectory() as d:
            tiny_site(d, bad)
            try:
                build.load(Path(d))
                raise AssertionError(f"accepted: {bad!r}")
            except ValueError:
                pass


def test_study_export():
    with tempfile.TemporaryDirectory() as d:
        tiny_site(d)
        units, concepts, _ = build.load(Path(d))
        md = build.study_md(units[0], [c for c in concepts if c["unit"] == "a"])
        assert md.startswith("# Unidad A") and "## Equis" in md and "Cuerpo." in md and "## Proyecto" in md


def test_real_site_builds():
    """The real content loads: every reference resolves and the pilot unit has its three sections."""
    units, concepts, _ = build.load(build.ROOT)
    pilot = next(u for u in units if u["slug"] == "context-engineering")
    assert set(build.sections(pilot["body"])) == {"Núcleo", "Herramientas", "Proyecto"}
    assert all(c["body"] for c in concepts if c["unit"] == "context-engineering")



def test_force_graph_deps_pinned():
    """esm.sh resolves unpinned deps to their latest; three-forcegraph 1.44.6 broke the map (22 dic 2026)."""
    t = (build.ROOT / "web" / "template.html").read_text(encoding="utf-8")
    assert "deps=three-forcegraph@1.43.7" in t


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
