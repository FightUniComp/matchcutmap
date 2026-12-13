"""Put the current template.html around the data already in docs/ and site/, without running build.py.

build.py needs data/tmdb.json and data/people.json, which are not committed. Without them it would
write a page with no films, ratings or filmographies. When only template.html has changed, this script
takes the data out of the built pages and wraps it in the new template, so the published data stays
as it is. Run build.py instead whenever anything in data/ changes.

    python scripts/repage.py
"""
import base64, os, re

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_RE = re.compile(r"^const DATA = (.*);$", re.M)
EMBED_RE = re.compile(r"^const EMBED = (.*?);   /\*", re.M)


def data_uri(path):
    return "data:image/png;base64," + base64.b64encode(open(os.path.join(HERE, path), "rb").read()).decode()


tpl = open(os.path.join(HERE, "template.html"), encoding="utf-8").read()
tpl = tpl.replace("__LOGO__", data_uri("assets/logo-light.png")).replace("__FAVICON__", data_uri("assets/favicon.png"))
for rel in ("docs/index.html", "site/index.html"):
    path = os.path.join(HERE, rel)
    old = open(path, encoding="utf-8").read()
    data, embed = DATA_RE.search(old), EMBED_RE.search(old)
    assert data and embed, "could not find the data in " + rel
    head, rest = tpl.split("__DATA__", 1)                     # plain splits, so nothing in the JSON is read as a pattern
    page = head + data.group(1) + rest.replace("__EMBED__", embed.group(1), 1)
    open(path, "w", encoding="utf-8").write(page)
    print("wrote", rel, os.path.getsize(path) // 1024, "KB")
