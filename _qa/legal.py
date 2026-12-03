"""Verify the public information page without testing the separate application."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
root = Path(__file__).resolve().parents[1]
class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.tags = []
        self.feed(path.read_text(encoding="utf-8"))
    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))
for route in ("", "privacidad"):
    p = Page(root / route / "index.html")
    ids = {a["id"] for _, a in p.tags if "id" in a}
    assert sum(t == "h1" for t,a in p.tags) == 1
    assert len(ids) == sum("id" in a for t,a in p.tags)
    assert ("html", {"lang":"es"}) in p.tags
    assert not any(t in {"form", "input", "textarea", "iframe"} for t,a in p.tags)
    assert not any(a.get("href","").startswith(("mailto:", "/contacto/", "/terminos/")) for t,a in p.tags)
    assert any(t == "a" and a.get("href") == "/privacidad/" for t,a in p.tags)
    assert any(t == "meta" and a.get("name") == "description" and a.get("content") for t,a in p.tags)
    assert any(t == "meta" and a.get("http-equiv") == "Content-Security-Policy" and "connect-src 'none'" in a.get("content","") for t,a in p.tags)
    for t,a in p.tags:
        for key in ("href","src"):
            v = a.get(key,"")
            if v.startswith("#"):
                assert v[1:] in ids
            elif v.startswith("/"):
                assert not urlsplit(v).netloc
                vpath = root / v.strip("/")
                assert (vpath/"index.html").is_file() if v.endswith("/") else vpath.is_file()
    if route:
        assert any(t == "link" and a.get("rel") == "canonical" and a.get("href") == "https://www.exchool.com/privacidad/" for t,a in p.tags)
        assert any(t == "meta" and a.get("name") == "robots" and a.get("content") == "noindex" for t,a in p.tags)
        assert not any(t == "script" for t,a in p.tags)
assert not (root/"contacto").exists() and not (root/"terminos").exists()
print("Privacidad informativa sin captación, enlaces y metadatos comprobados.")
