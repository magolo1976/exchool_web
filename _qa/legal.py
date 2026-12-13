"""Verify the public information pages without testing the separate application."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

root = Path(__file__).resolve().parents[1]
CANONICAL = "https://www.exchool.com/"


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.tags = []
        self.text = []
        self.feed(path.read_text(encoding="utf-8"))

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))

    def handle_data(self, data):
        self.text.append(data)

    def body(self):
        return " ".join(" ".join(self.text).split())


pages = {route: Page(root / route / "index.html") for route in ("", "privacidad", "terminos")}

for route, page in pages.items():
    ids = {a["id"] for _, a in page.tags if "id" in a}
    assert sum(t == "h1" for t, _ in page.tags) == 1
    assert len(ids) == sum("id" in a for _, a in page.tags)
    assert ("html", {"lang": "es"}) in page.tags
    assert not any(t in {"form", "input", "textarea", "iframe"} for t, _ in page.tags)
    assert not any(a.get("href", "").startswith("/contacto/") for _, a in page.tags)
    assert not any(
        t == "a" and a.get("href", "").startswith("mailto:") and a.get("href") != "mailto:soporte@exchool.com"
        for t, a in page.tags
    )
    assert any(t == "a" and a.get("href") == "/privacidad/" for t, a in page.tags), f"Falta Privacidad en {route or 'inicio'}"
    assert any(t == "a" and a.get("href") == "/terminos/" for t, a in page.tags), f"Falta Términos en {route or 'inicio'}"
    assert any(t == "meta" and a.get("name") == "description" and a.get("content") for t, a in page.tags)
    assert any(
        t == "meta" and a.get("http-equiv") == "Content-Security-Policy"
        and "connect-src 'none'" in a.get("content", "")
        for t, a in page.tags
    )
    for t, a in page.tags:
        for key in ("href", "src"):
            v = a.get(key, "")
            if v.startswith("#"):
                assert v[1:] in ids
            elif v.startswith("/"):
                assert not urlsplit(v).netloc
                vpath = root / v.strip("/")
                assert (vpath / "index.html").is_file() if v.endswith("/") else vpath.is_file()
    if route:
        assert any(
            t == "link" and a.get("rel") == "canonical" and a.get("href") == f"{CANONICAL}{route}/"
            for t, a in page.tags
        )
        assert any(t == "meta" and a.get("name") == "robots" and a.get("content") == "noindex" for t, a in page.tags)
        assert not any(t == "script" for t, _ in page.tags)

home = pages[""].body()
assert "solo verás la ropa de tu colegio" in home.lower(), "Mensaje de confianza"
assert "pago en mano" in home.lower() and "bizum" in home.lower(), "Pago en landing"
assert "72" in home and "doble ok" in home.lower(), "Doble confirmación en landing"
assert "sin comisiones" in home.lower(), "Sin comisiones en landing"
assert "crear cuenta" in home.lower() and "ya tengo cuenta" in home.lower(), "CTAs de cuenta"
assert "probar la demo" in home.lower(), "CTA de demo"

privacidad = pages["privacidad"].body().lower()
assert "app.exchool.com" in privacidad and "portada" in privacidad, "Privacidad cubre web y app"
for termino in ("cuenta", "chat", "fotos", "menores"):
    assert termino in privacidad, f"Privacidad sin {termino}"
assert "titular de exchool" not in privacidad and "nif a petición" not in privacidad
assert "solicítalo" not in privacidad, "No se deben pedir los datos del responsable"
assert "plazo máximo de 30 días" in privacidad, "Plazo de respuesta a derechos"
assert "www.aepd.es" in privacidad, "Enlace a la AEPD"

terminos = pages["terminos"].body().lower()
for termino in ("72", "bizum", "comisiones", "cancelar", "colegio"):
    assert termino in terminos, f"Términos sin {termino}"

assert not (root / "contacto").exists()
print("Privacidad y Términos públicos, enlazados y con el contenido exigido.")
