"""Static checks for the Exchool landing page. No network or third-party deps."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
CANONICAL = "https://www.exchool.com/"
APP = "https://app.exchool.com/"
DEMO = f"{APP}#btn-landing-demo"


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags = []

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))


page = Page()
page.feed((ROOT / "index.html").read_text(encoding="utf-8"))
ids = [a["id"] for _, a in page.tags if a.get("id")]
assert len(ids) == len(set(ids)), "Duplicate ID"
assert sum(t == "h1" for t, _ in page.tags) == 1, "Expected one H1"
assert any(t == "html" and a.get("lang") == "es" for t, a in page.tags), "Page language"
assert [a.get("href") for t, a in page.tags if t == "link" and a.get("rel") == "canonical"] == [CANONICAL], "Canonical"
assert any(t == "meta" and a.get("name") == "description" and a.get("content") for t, a in page.tags), "Meta description"
assert any(t == "meta" and a.get("property") == "og:url" and a.get("content") == CANONICAL for t, a in page.tags), "Social URL"
assert any(t == "meta" and a.get("http-equiv") == "Content-Security-Policy" and "'unsafe-inline'" not in a["content"] for t, a in page.tags), "CSP"
assert [
    a["href"] for t, a in page.tags if t == "a" and urlsplit(a.get("href", "")).netloc == urlsplit(APP).netloc
] == [DEMO, DEMO, APP], "PWA and demo destinations"
assert not any("data-pending" in a for _, a in page.tags), "Placeholder links"
assert not any(t == "style" or (t == "script" and not a.get("src")) or any(k.lower().startswith("on") for k in a) for t, a in page.tags), "Unexpected inline code"

for tag, attrs in page.tags:
    if tag == "a" and attrs.get("href", "").startswith("#"):
        assert attrs["href"][1:] in ids, f"Broken anchor: {attrs['href']}"
    candidates = []
    if tag == "img":
        assert "alt" in attrs and attrs.get("width") and attrs.get("height"), f"Image markup: {attrs}"
    if tag in {"img", "script"} and "src" in attrs:
        candidates.append(attrs["src"])
    if tag == "link" and attrs.get("rel") in {"stylesheet", "icon"}:
        candidates.append(attrs["href"])
    if tag in {"img", "source"} and "srcset" in attrs:
        candidates += [candidate.strip().split()[0] for candidate in attrs["srcset"].split(",")]
    for uri in candidates:
        parsed = urlsplit(uri)
        assert not parsed.netloc and not parsed.scheme and (ROOT / parsed.path).is_file(), uri
        if tag == "img" and Path(parsed.path).name.startswith("logo-"):
            assert (ROOT / parsed.path).stat().st_size < 8000, f"Logo too large: {uri}"

sitemap = ElementTree.parse(ROOT / "sitemap.xml")
assert [n.text for n in sitemap.findall(".//{http://www.sitemaps.org/schemas/sitemap/0.9}loc")] == [CANONICAL]
assert f"Sitemap: {CANONICAL}sitemap.xml" in (ROOT / "robots.txt").read_text(encoding="utf-8")
assert (ROOT / "CNAME").read_text(encoding="utf-8").strip() == urlsplit(CANONICAL).hostname
print("QA estático: HTML, rutas, recursos, presupuesto del logo y SEO correctos.")
