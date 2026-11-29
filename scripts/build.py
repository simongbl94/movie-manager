"""Render localized, standalone HTML using Python 3 and the standard library."""
import argparse
import json
from html import escape
from pathlib import Path
from string import Template

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "src"
PUBLIC = ROOT / "public"

def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))

def render(locale):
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
        src = f"assets/screens/{name}-"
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

    def press():
        cards = []
        for entry in content["press"]:
            if entry["headline"] and entry["url"]:
                logo = f'<img src="{escape(entry["logo"])}" alt="">' if entry.get("logo") else ""
                cards.append(f'<a href="{escape(entry["url"])}">{logo}<span>{escape(entry["publication"])}</span><strong>{escape(entry["headline"])}</strong></a>')
        if not cards:
            return ""
        return f'<section class="press wrap"><h2>{escape(content["pressTitle"])}</h2><div>{"".join(cards)}</div></section>'

    f = content["footer"]
    hero = content["hero"]
    brand = '<img width="38" height="38" src="assets/brand/icon-64.png" alt="">'
    urls = [("imprint","impressum.html"),("privacy",links["privacy"]),("support",links["support"]),("contact",links["contact"]),("store",links["store"])]
    features = []
    for symbol, title, body in content["features"]["items"]:
        features.append(f'<article>{icon(symbol)}<h3>{escape(title)}</h3><p>{escape(body)}</p></article>')
    badge = f'<a class="store-badge" href="{escape(links["store"])}"><img src="assets/brand/appstore-de.svg" width="150" height="50" alt="{escape(content["storeLabel"])}"></a>'
    site_base = links["websiteUrl"].rstrip("/") + "/" if links["websiteUrl"] else ""
    values = dict(
        lang=locale, locale=locale.replace("-","_") if "-" in locale else {"de":"de_DE"}.get(locale,locale),
        title=escape(content["title"]), description=escape(content["description"]),siteBase=escape(site_base),
        canonical=f'<link rel="canonical" href="{escape(site_base)}"><meta property="og:url" content="{escape(site_base)}">' if site_base else "",
        store=escape(links["store"]), brandIcon=brand, nav="".join(link("#"+a,b) for a,b in content["navigation"]),
        downloadIcon=icon("download"), menuIcon=icon("menu"),phoneIcon=icon("smartphone"),playIcon=icon("play"),
        heroLabel=escape(hero["label"]),headline=" ".join(f'<span>{escape(line)}</span>' for line in hero["lines"]),
        heroDevices="".join([
            device("ipad-discover", "hero-ipad", True),
            device("iphone-library", "hero-iphone", True),
            device("iphone-duo-movie-detail", "hero-duo", True),
        ]),
        storeBadge=badge,libraryCopy=copy(content["library"]),
        libraryImage=device(content["library"]["ipad"], "library-tablet"),
        libraryPhone=device(content["library"]["iphone"],"library-phone"),listCopy=copy(content["lists"]),
        listImages=device("iphone-list-details","list-rear")+device("iphone-lists","list-front"),
        channelCopy=copy(content["channels"]),channelImage=device(content["channels"]["image"]),
        lookImages="".join(device(name) for name in content["look"]["images"]),
        discoverCopy=copy(content["discover"]),
        featureHead=head(content["features"]),features="".join(features),deviceCopy=copy(content["devices"]),
        lookTitle=escape(content["look"]["title"]),lookBody=escape(content["look"]["body"]),press=press(),
        closingIcon='<img class="closing-icon" width="70" height="70" src="assets/brand/icon-192.png" alt="">',
        closingTitle=escape(content["download"]["title"]),closingBody=escape(content["download"]["body"]),
        closingPhone=device(content["download"]["image"],"end-phone"),footerLinks="".join(link(href,f[key]) for key,href in urls),
        credit=f["credit"],providers=f["providers"],rights=f["rights"])
    for key in ["skip","menu","mainNav","downloadButton"]:
        values[key] = escape(content[key])
    for key in ["explore","free"]:
        values[key] = escape(hero[key])
    for key,target,prefix in [("discover","discover-stage","discover"),("devices","device-stage","device")]:
        section = content[key]
        values[prefix+"Controls"] = controls(section,target)
        values[prefix+"Image"] = device(section["choices"][0][0],"switch-image")
    template = Template((SOURCE / "templates/index.html").read_text(encoding="utf-8"))
    (PUBLIC / "index.html").write_text(template.substitute(values),encoding="utf-8")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--locale",default="de")
    render(parser.parse_args().locale)
