import html
import os
import shutil

SRC = "site"
OUT = "_site"
PRODUCTS = "revenue/products"

try:
    import markdown as md_lib
except ImportError:
    md_lib = None

PRODUCT_PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__TITLE__ — OctoClaw</title>
<style>
body { margin:0; background:#0b0f14; color:#e6edf3; font:16px/1.65 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif; }
.wrap { max-width:720px; margin:0 auto; padding:56px 24px; }
a { color:#7ee787; }
h1 { font-size:36px; line-height:1.15; margin:12px 0 8px; }
.lede { color:#8b98a5; font-size:18px; }
.buy { display:inline-block; margin:16px 0 28px; padding:10px 18px; border-radius:8px; background:#7ee787; color:#08110a; font-weight:600; text-decoration:none; }
hr { border:0; border-top:1px solid #1f2a37; margin:28px 0; }
pre { background:#121821; padding:16px; border-radius:10px; overflow:auto; }
code { background:#121821; padding:2px 5px; border-radius:4px; }
</style>
</head>
<body>
<main class="wrap">
<p><a href="../index.html">← all products</a></p>
<h1>__TITLE__</h1>
<p class="lede">__SUMMARY__</p>
<p><a class="buy" href="__URL__">__PRICE__</a></p>
<hr>
__BODY__
</main>
</body>
</html>
"""


def esc(x):
    return html.escape(str(x or ""))


def parse_front_matter(text):
    meta, body = {}, text.strip()
    if body.startswith("---"):
        parts = body.split("---", 2)
        if len(parts) == 3:
            _, fm, body = parts
            for line in fm.strip().splitlines():
                if ":" in line:
                    k, v = line.split(":", 1)
                    meta[k.strip()] = v.strip().strip('"').strip("'")
            body = body.strip()
    return meta, body


def md_to_html(text):
    if md_lib is not None:
        return md_lib.markdown(text, extensions=["extra"])
    return "<pre>" + html.escape(text) + "</pre>"


def load_products():
    out = []
    if not os.path.isdir(PRODUCTS):
        return out
    for name in sorted(os.listdir(PRODUCTS)):
        if not name.endswith(".md") or name.lower() == "readme.md":
            continue
        with open(os.path.join(PRODUCTS, name), encoding="utf-8") as f:
            meta, body = parse_front_matter(f.read())
        out.append({"slug": name[:-3], "meta": meta, "body": body})
    return out


def product_card(p):
    meta = p["meta"]
    title = esc(meta.get("title") or p["slug"])
    summary = esc(meta.get("summary", ""))
    price = esc(meta.get("price", ""))
    url = meta.get("url", "")
    if url:
        action = f'<a class="buy" href="{esc(url)}">{price or "Buy"}</a>'
    else:
        action = '<span class="soon">Coming soon</span>'
    return (
        '<article class="card">'
        f'<h3><a href="products/{p["slug"]}.html">{title}</a></h3>'
        f'<p>{summary}</p>'
        f"{action}"
        "</article>"
    )


def main():
    repo_url = os.environ.get("REPO_URL", "")
    if not repo_url and os.environ.get("GITHUB_REPOSITORY"):
        repo_url = "https://github.com/" + os.environ["GITHUB_REPOSITORY"]
    if not repo_url:
        repo_url = "#"

    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)

    for name in os.listdir(SRC):
        if name == "index.html":
            continue
        src = os.path.join(SRC, name)
        dst = os.path.join(OUT, name)
        if os.path.isdir(src):
            shutil.copytree(src, dst)
        else:
            shutil.copy2(src, dst)

    products = load_products()
    cards = "\n".join(product_card(p) for p in products)
    if not cards:
        cards = '<p class="muted">No products yet. Add a markdown file to revenue/products/.</p>'

    with open(os.path.join(SRC, "index.html"), encoding="utf-8") as f:
        page = f.read()
    page = page.replace("<!-- PRODUCTS -->", cards).replace("__REPO_URL__", esc(repo_url))

    with open(os.path.join(OUT, "index.html"), "w", encoding="utf-8") as f:
        f.write(page)

    os.makedirs(os.path.join(OUT, "products"), exist_ok=True)
    for p in products:
        meta = p["meta"]
        page = (
            PRODUCT_PAGE.replace("__TITLE__", esc(meta.get("title") or p["slug"]))
            .replace("__SUMMARY__", esc(meta.get("summary", "")))
            .replace("__URL__", esc(meta.get("url", "#")))
            .replace("__PRICE__", esc(meta.get("price", "Buy")))
            .replace("__BODY__", md_to_html(p["body"]))
        )
        with open(os.path.join(OUT, "products", p["slug"] + ".html"), "w", encoding="utf-8") as f:
            f.write(page)

    # GitHub Pages on the "main / root" setting serves the repo root, so keep a copy there too.
    with open("index.html", "w", encoding="utf-8") as f:
        f.write(page)
    os.makedirs("products", exist_ok=True)
    for p in products:
        meta = p["meta"]
        page = (
            PRODUCT_PAGE.replace("__TITLE__", esc(meta.get("title") or p["slug"]))
            .replace("__SUMMARY__", esc(meta.get("summary", "")))
            .replace("__URL__", esc(meta.get("url", "#")))
            .replace("__PRICE__", esc(meta.get("price", "Buy")))
            .replace("__BODY__", md_to_html(p["body"]))
        )
        with open(os.path.join("products", p["slug"] + ".html"), "w", encoding="utf-8") as f:
            f.write(page)

    print(f"built {OUT}: index + {len(products)} product page(s)")


if __name__ == "__main__":
    main()
