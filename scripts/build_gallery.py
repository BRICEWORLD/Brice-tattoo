
import os
import re
import json
import html
import hashlib
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent
IMAGE_DIR = ROOT / "image"
DESIGNS_DIR = ROOT / "designs"

BASE_URL = "https://briceworld.github.io/Brice-tattoo"

EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".gif"}

CATEGORY_NAMES = {
    "blackwork": "بلک‌ورک",
    "minimal": "مینیمال",
    "lettering": "نوشته تتو",
    "symbol": "نمادین",
}

def make_title(filename):
    name = Path(filename).stem
    name = re.sub(r"[-_]+", " ", name)
    name = re.sub(r"\s+", " ", name).strip()
    return name or "طرح تتو"

def make_slug(relative_path):
    clean = relative_path.as_posix().lower()
    clean = re.sub(r"[^a-z0-9/._-]+", "-", clean)
    clean = clean.replace("/", "-")
    clean = re.sub(r"-+", "-", clean).strip("-")
    short_hash = hashlib.sha1(relative_path.as_posix().encode()).hexdigest()[:8]
    return f"{clean[:70]}-{short_hash}"

def public_url(path):
    return BASE_URL + "/" + quote(path.as_posix(), safe="/")

def build():
    if not IMAGE_DIR.exists():
        print("Image folder not found:", IMAGE_DIR)
        return

    DESIGNS_DIR.mkdir(exist_ok=True)

    images = []

    for file in sorted(IMAGE_DIR.rglob("*")):
        if not file.is_file() or file.suffix.lower() not in EXTENSIONS:
            continue

        relative = file.relative_to(IMAGE_DIR)
        parts = relative.parts

        category_key = parts[0].lower() if len(parts) > 1 else "other"
        category_name = CATEGORY_NAMES.get(category_key, "طرح تتو")

        title = make_title(file.name)
        slug = make_slug(relative)

        image_path = Path("image") / relative
        image_url = public_url(image_path)
        page_url = f"{BASE_URL}/designs/{slug}/"

        description = (
            f"مشاهده طرح تتو {title} در دسته {category_name} "
            "در گالری BRICE TATTOO."
        )

        item = {
            "title": title,
            "category": category_key,
            "categoryName": category_name,
            "description": description,
            "image": image_url,
            "url": page_url,
            "alt": f"{title} - {category_name} | BRICE TATTOO"
        }

        images.append(item)

        page_dir = DESIGNS_DIR / slug
        page_dir.mkdir(parents=True, exist_ok=True)

        safe_title = html.escape(title)
        safe_description = html.escape(description)
        safe_alt = html.escape(item["alt"])
        safe_image = html.escape(image_url, quote=True)
        safe_page = html.escape(page_url, quote=True)

        page_html = f"""<!DOCTYPE html>
<html lang="fa" dir="rtl">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{safe_title} | BRICE TATTOO</title>
<meta name="description" content="{safe_description}">
<link rel="canonical" href="{safe_page}">
<meta property="og:type" content="article">
<meta property="og:title" content="{safe_title} | BRICE TATTOO">
<meta property="og:description" content="{safe_description}">
<meta property="og:image" content="{safe_image}">
<meta property="og:url" content="{safe_page}">
<meta name="robots" content="index,follow">
<script type="application/ld+json">
{json.dumps({
    "@context": "https://schema.org",
    "@type": "ImageObject",
    "name": title,
    "description": description,
    "contentUrl": image_url,
    "url": page_url,
    "inLanguage": "fa"
}, ensure_ascii=False, indent=2)}
</script>
<style>
body{{margin:0;background:#0b0b0b;color:#f1f0ed;font-family:Tahoma,sans-serif;text-align:center;padding:25px;line-height:2}}
main{{max-width:900px;margin:35px auto}}
img{{max-width:100%;height:auto;border-radius:12px}}
a{{color:#d5b77a}}
</style>
</head>
<body>
<main>
<a href="{BASE_URL}/">BRICE TATTOO</a>
<h1>{safe_title}</h1>
<p>{safe_description}</p>
<img src="{safe_image}" alt="{safe_alt}" loading="eager">
<p>دسته‌بندی: {html.escape(category_name)}</p>
<p><a href="{BASE_URL}/">بازگشت به گالری</a></p>
</main>
</body>
</html>
"""
        (page_dir / "index.html").write_text(page_html, encoding="utf-8")

    (ROOT / "gallery-data.json").write_text(
        json.dumps(images, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )

    urls = [
        f"""<url>
<loc>{BASE_URL}/</loc>
</url>"""
    ]

    for item in images:
        urls.append(f"""<url>
<loc>{html.escape(item['url'])}</loc>
<image:image>
<image:loc>{html.escape(item['image'])}</image:loc>
<image:title>{html.escape(item['title'])}</image:title>
<image:caption>{html.escape(item['description'])}</image:caption>
</image:image>
</url>""")

    sitemap = f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"
xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">
{''.join(urls)}
</urlset>
"""
    (ROOT / "sitemap.xml").write_text(sitemap, encoding="utf-8")

    print(f"Gallery built successfully: {len(images)} images")

if __name__ == "__main__":
    build()
