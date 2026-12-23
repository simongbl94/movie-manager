"""Render localized, standalone HTML using Python 3 and the standard library."""
import argparse
import json
from datetime import date
from html import escape
from pathlib import Path
from string import Template

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "src"
PUBLIC = ROOT / "public"

def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))

def write_redirect(filename, label):
    home = filename == "index.html"
    target = "de/" + filename
    if home:
        redirect = '''const language = navigator.languages?.[0] || navigator.language || "";
    const folder = /^de(?:-|$)/i.test(language) ? "de/" : "en/";
    const path = location.protocol === "file:" ? folder + "index.html" : folder;'''
    else:
        redirect = f'const path = "{target}";'
    html = f'''<!doctype html>
<html lang="de">
<head>
  <meta charset="utf-8">
  <title>{label} · Movie Manager</title>
  <script>
    {redirect}
    location.replace(path + location.search + location.hash);
  </script>
  <noscript><meta http-equiv="refresh" content="0;url={target}"></noscript>
</head>
<body><a href="{target}">{label}</a></body>
</html>
'''
    (PUBLIC / filename).write_text(html, encoding="utf-8")

def render(locale):
    english = locale == "en-GB"
    root = "../"
    language_dir = "en" if english else "de"
    output = PUBLIC / language_dir
    content = read_json(SOURCE / "locales" / f"{locale}.json")
    links = read_json(SOURCE / "links.json")
    icons = read_json(SOURCE / "icons.json")
    screens = read_json(SOURCE / "screen-sizes.json")

    def icon(name):
        return f'<svg class="ico" aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">{icons[name]}</svg>'

    def head(section):
        return f'<p class="eyebrow">{escape(section["label"])}</p><h2>{escape(section["title"])}</h2>'

    def copy(section):
        return head(section) + f'<p>{escape(section["body"])}</p>'

    def device_data(name):
        screen = screens[name]
        phone = screen["shape"] == "phone"
        widths = (360, 660) if phone else (640, 1200)
        folder = Path("assets/screens")
        if english and all((PUBLIC / folder / "en" / f"{name}-{w}.webp").is_file() for w in widths):
            folder /= "en"
        else:
            folder /= "de"
        src = f"{root}{folder.as_posix()}/{name}-"
        return {
            "src": f"{src}{widths[1]}.webp",
            "srcset": ", ".join(f"{src}{w}.webp {w}w" for w in widths),
            "alt": content["alt"][name],
            "sizes": "(max-width: 700px) 55vw, 310px" if phone else "(max-width: 700px) 90vw, 860px",
            "shape": screen["shape"],
            "width": screen["width"], "height": screen["height"]
        }

    def device(name, style="", eager=False):
        data = device_data(name)
        attrs = " ".join(f'{key}="{escape(str(data[key]))}"' for key in ("src","srcset","sizes","alt","width","height"))
        loading = 'fetchpriority="high"' if eager else 'loading="lazy"'
        return f'<div class="device {style}" data-shape="{data["shape"]}"><img {attrs} {loading} decoding="async"></div>'

    def controls(section, target):
        buttons = []
        for index, (name, label) in enumerate(section["choices"]):
            view = device_data(name)
            value = escape(json.dumps(view, ensure_ascii=False))
            pressed = str(index == 0).lower()
            buttons.append(f'<button type="button" data-view="{value}" aria-pressed="{pressed}" aria-controls="{target}">{escape(label)}</button>')
        return f'<div class="switches" role="group" aria-label="{escape(section["title"])}">{"".join(buttons)}</div>'

    def link(href, label):
        return f'<a href="{escape(href)}">{escape(label)}</a>'

    def carousel(name, anchor, cards, summary=""):
        if not cards:
            return ""
        labels = content[name]
        return (
            f'<section class="carousel {name} wrap" id="{anchor}" aria-labelledby="{name}-title">'
            f'<div><h2 id="{name}-title">{escape(labels["title"])}</h2>{summary}</div>'
            f'<div class="carousel-track" id="{name}-track" role="group" aria-labelledby="{name}-title" tabindex="0">'
            f'{"".join(cards)}</div>'
            '<div class="carousel-controls" hidden>'
            f'<button type="button" aria-controls="{name}-track" aria-label="{escape(labels["previous"])}">{icon("chevron-left")}</button>'
            f'<button type="button" aria-controls="{name}-track" aria-label="{escape(labels["next"])}">{icon("chevron-right")}</button>'
            '</div></section>'
        )

    def reviews():
        data = read_json(SOURCE / "reviews.json")
        labels = content["reviews"]

        def display_date(value):
            day = date.fromisoformat(value)
            label = day.strftime("%d/%m/%Y" if english else "%d.%m.%Y")
            return f'<time datetime="{day.isoformat()}">{label}</time>'

        average = f'{data["average"]:.1f}'
        if not english:
            average = average.replace(".", ",")
        out_of = escape(labels["outOf"])
        summary = (
            f'<a class="review-summary" href="{escape(data["url"])}" hreflang="de" target="_blank" rel="noopener noreferrer">'
            f'<strong>{average} {out_of}</strong>'
            f'<span>{data["count"]} {escape(labels["ratings"])} {icon("arrow-up-right")}</span></a>'
            f'<p class="review-date">{escape(labels["asOf"])} {display_date(data["asOf"])}</p>'
        )
        cards = []
        for review in data["reviews"]:
            stars = review["stars"]
            if not isinstance(stars, int) or not 1 <= stars <= 5:
                raise ValueError("Invalid App Store rating")
            text = review[locale]
            cards.append(
                '<article class="review-card">'
                f'<div class="review-meta"><span class="stars" role="img" aria-label="{stars} {out_of}">'
                f'{"★" * stars}<span>{"★" * (5 - stars)}</span></span>{display_date(review["date"])}</div>'
                f'<h3>{escape(text["title"])}</h3><p>{escape(text["text"])}</p>'
                f'<span class="review-author">{escape(review["author"])}</span></article>'
            )
        return carousel("reviews", "bewertungen", cards, summary)

    def press():
        labels = content["press"]
        cards = []
        for entry in read_json(SOURCE / "press.json"):
            image = Path("assets/press") / entry["image"]
            if not (PUBLIC / image).is_file():
                raise FileNotFoundError(image)
            art_class = "press-art press-icon" if entry.get("icon") else "press-art"
            cards.append(
                f'<a class="press-card" href="{escape(entry["url"])}" hreflang="de" target="_blank" rel="noopener noreferrer">'
                f'<div class="{art_class}"><img src="{root}{escape(image.as_posix())}" alt="" loading="lazy" decoding="async"></div>'
                f'<span class="press-source">{escape(entry["publication"])}</span>'
                f'<h3>{escape(entry[locale])}</h3>'
                f'<span class="press-read">{escape(labels["read"])}{icon("arrow-up-right")}</span></a>'
            )
        return carousel("press", "presse", cards)

    f = content["footer"]
    hero = content["hero"]
    store = links["storeUK"] if english else links["store"]
    badge_lang = "en" if english else "de"
    brand = f'<img width="38" height="38" src="{root}assets/brand/icon-64.png" alt="">'
    urls = [
        ("imprint", "legal-notice.html" if english else "impressum.html"),
        ("privacy", "privacy.html" if english else links["privacy"]),
        ("support", links["support"]),
        ("contact", links["contact"]),
        ("store", store),
    ]
    press_kit = link("press-kit.html" if english else "pressekit.html", f["pressKit"])
    features = []
    for symbol, title, body in content["features"]["items"]:
        features.append(f'<article>{icon(symbol)}<h3>{escape(title)}</h3><p>{escape(body)}</p></article>')
    def store_badge(variant=""):
        src = f"{root}assets/brand/appstore-{badge_lang}{variant}.svg"
        return (f'<a class="store-badge" href="{escape(store)}">'
                f'<img src="{src}" width="120" height="40" alt="{escape(content["storeLabel"])}"></a>')

    site_base = links["websiteUrl"].rstrip("/") + "/" if links["websiteUrl"] else ""
    page_url = site_base + language_dir + "/"
    language_links = []
    for code, label, flag, href in [
        ("de", "Deutsch", "de", root + "de/index.html"),
        ("en-GB", "English (UK)", "gb", root + "en/index.html"),
    ]:
        current = ' aria-current="page"' if code == locale else ""
        language_links.append(
            f'<a href="{href}" lang="{code}" hreflang="{code}" title="{label}"{current}>'
            f'<img src="{root}assets/flags/{flag}.svg" alt="{label}" width="30" height="18"></a>'
        )
    switch_label = "Choose language" if english else "Sprache wählen"
    language_switch = f'<span class="language-switch" role="group" aria-label="{switch_label}">{"".join(language_links)}</span>'
    values = dict(
        lang=locale, locale=locale.replace("-","_") if "-" in locale else {"de":"de_DE"}.get(locale,locale),
        title=escape(content["title"]), description=escape(content["description"]),root=root, socialImage=escape(site_base + ("assets/pressekit/app-logo.png" if english else "assets/art/social.jpg")),
        languageSwitch=language_switch, pressKitLink=press_kit,
        canonical=f'<link rel="canonical" href="{escape(page_url)}"><meta property="og:url" content="{escape(page_url)}"><link rel="alternate" hreflang="de" href="{escape(site_base)}de/"><link rel="alternate" hreflang="en-GB" href="{escape(site_base)}en/">' if site_base else "",
        headerBadge=store_badge("-white"), brandIcon=brand, nav="".join(link("#"+a,b) for a,b in content["navigation"]),
        menuIcon=icon("menu"),phoneIcon=icon("smartphone"),playIcon=icon("play"),
        heroLabel=escape(hero["label"]),headline=" ".join(f'<span>{escape(line)}</span>' for line in hero["lines"]),
        heroDevices="".join([
            device("ipad-discover", "hero-ipad", True),
            device("iphone-library", "hero-iphone", True),
            device("iphone-duo-movie-detail", "hero-duo", True),
        ]),
        storeBadge=store_badge(),libraryCopy=copy(content["library"]),
        libraryImage=device(content["library"]["ipad"], "library-tablet"),
        libraryPhone=device(content["library"]["iphone"],"library-phone"),listCopy=copy(content["lists"]),
        listImages=device("iphone-list-details","list-rear")+device("iphone-lists","list-front"),
        channelCopy=copy(content["channels"]),channelImage=device(content["channels"]["image"]),
        lookImages="".join(device(name) for name in content["look"]["images"]),
        discoverCopy=copy(content["discover"]),
        featureHead=head(content["features"]),features="".join(features),deviceCopy=copy(content["devices"]),
        lookTitle=escape(content["look"]["title"]),lookBody=escape(content["look"]["body"]),
        reviews=reviews(),press=press(),
        closingTitle=escape(content["download"]["title"]),closingBody=escape(content["download"]["body"]),
        footerLinks="".join(link(href,f[key]) for key,href in urls),
        credit=f["credit"],providers=f["providers"],rights=f["rights"])
    for key in ["skip","menu","mainNav"]:
        values[key] = escape(content[key])
    for key in ["explore","free"]:
        values[key] = escape(hero[key])
    for key,target,prefix in [("discover","discover-stage","discover"),("devices","device-stage","device")]:
        section = content[key]
        values[prefix+"Controls"] = controls(section,target)
        values[prefix+"Image"] = device(section["choices"][0][0],"switch-image")
    template = Template((SOURCE / "templates/index.html").read_text(encoding="utf-8"))
    output.mkdir(exist_ok=True)
    (output / "index.html").write_text(template.substitute(values),encoding="utf-8")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--locale", choices=["de", "en-GB"])
    parser.add_argument("--legacy-redirects", action="store_true", help="Include the former legal and press page URLs in the deployment.")
    args = parser.parse_args()
    selected = args.locale
    for locale in ([selected] if selected else ["de", "en-GB"]):
        render(locale)
    if selected != "en-GB":
        write_redirect("index.html", "Zur deutschen Startseite")
    if args.legacy_redirects:
        for filename, label in [("impressum.html", "Impressum"), ("datenschutz.html", "Datenschutz"), ("pressekit.html", "Pressekit")]:
            write_redirect(filename, label)
