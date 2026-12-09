"""Builds the whole website into ./public from content/*.json and static/. Run by Vercel on every deploy."""
import json, os, re, html

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "public")
STATIC = os.path.join(ROOT, "static")


def load(name):
    with open(os.path.join(ROOT, "content", name + ".json"), encoding="utf-8") as f:
        return json.load(f)


def img(path):
    """Image path stored by the admin panel ('/images/x.jpg') -> relative URL used in pages."""
    return (path or "").lstrip("/")


img_ = img
CUR = ' aria-current="page"'
CUR_T = ' aria-current="true"'
_S = load("settings")
SITE = _S["site_url"].rstrip("/")
NAME = _S["name"]
SLOGAN = _S["slogan"]
_C = load("contact")
EMAIL = _C["email"]
CONTACTS = {
    "india": dict(label="India", phone=_C["india_phone"], wa=re.sub(r"\D", "", _C["india_whatsapp"])),
    "intl": dict(label="International", phone=_C["intl_phone"], wa=re.sub(r"\D", "", _C["intl_whatsapp"])),
}
for _d in CONTACTS.values():
    _d["tel"] = "+" + re.sub(r"\D", "", _d["phone"])
    _d["url"] = "https://wa.me/" + _d["wa"]
CTX, BOTH = "india", True


def set_ctx(c):
    """c = 'india' or 'intl' for market pages (one number); None for general pages (both numbers shown, India is the default)."""
    global PHONE, WA_NUM, PHONE_PLAIN, WA, CTX, BOTH
    BOTH = c is None
    CTX = c or "india"
    d = CONTACTS[CTX]
    PHONE, WA_NUM, PHONE_PLAIN, WA = d["phone"], d["wa"], d["tel"], d["url"]


set_ctx(None)


def phones_text():
    if BOTH:
        return f"India: {CONTACTS['india']['phone']} · International: {CONTACTS['intl']['phone']}"
    return PHONE


def topline_phones():
    cs = ["india", "intl"] if BOTH else [CTX]
    return "".join(f'<a href="tel:{CONTACTS[c]["tel"]}">{CONTACTS[c]["label"]}: {CONTACTS[c]["phone"]}</a>' for c in cs)


def footer_contacts():
    cs = ["india", "intl"] if BOTH else [CTX]
    out = ""
    for c in cs:
        d = CONTACTS[c]
        out += (f'<li><a href="tel:{d["tel"]}">{d["label"]}: {d["phone"]}</a></li>'
                f'<li><a href="{d["url"]}" target="_blank" rel="noopener">WhatsApp {d["label"]}: {d["phone"]}</a></li>')
    return out + f'<li><a href="mailto:{EMAIL}">{EMAIL}</a></li>'


def wa_btns(text="WhatsApp", msg=""):
    q = ("?text=" + msg) if msg else ""
    if BOTH:
        return "".join(f'<a class="btn btn-wa" href="{CONTACTS[c]["url"]}{q}" target="_blank" rel="noopener">{ICON_WA}{text} {CONTACTS[c]["label"]}</a>' for c in ("india", "intl"))
    return f'<a class="btn btn-wa" href="{WA}{q}" target="_blank" rel="noopener">{ICON_WA}{text} {PHONE}</a>'
ADDRESS = _S["address"]
INSTAGRAM = _S["instagram"]
FACEBOOK = _S["facebook"]
MAPS = _S["maps_link"]
CREDIT = _S.get("footer_credit", "")

ICON_WA = '<svg viewBox="0 0 24 24" aria-hidden="true" fill="currentColor"><path d="M12.04 2C6.58 2 2.13 6.45 2.13 11.91c0 1.75.46 3.45 1.32 4.95L2.05 22l5.25-1.38a9.9 9.9 0 0 0 4.74 1.21c5.46 0 9.91-4.45 9.91-9.91C21.95 6.45 17.5 2 12.04 2Zm5.8 14.03c-.24.68-1.41 1.3-1.95 1.34-.5.05-1.12.07-1.8-.11-.42-.13-.95-.31-1.63-.6-2.87-1.24-4.74-4.13-4.88-4.32-.14-.19-1.17-1.56-1.17-2.97 0-1.41.74-2.11 1-2.4.26-.29.57-.36.76-.36h.55c.17 0 .41-.07.64.49.24.57.81 1.98.88 2.12.07.14.12.31.02.5-.1.19-.14.31-.29.48-.14.17-.3.37-.43.5-.14.14-.29.3-.13.59.17.29.74 1.22 1.59 1.98 1.09.97 2.01 1.27 2.3 1.41.29.14.45.12.62-.07.17-.19.71-.83.9-1.12.19-.29.38-.24.64-.14.26.1 1.67.79 1.96.93.29.14.48.21.55.33.07.12.07.69-.17 1.37Z"/></svg>'
ICON_IG = '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r="1" fill="currentColor"/></svg>'
ICON_FB = '<svg viewBox="0 0 24 24" aria-hidden="true" fill="currentColor"><path d="M14 8h3V4h-3c-2.8 0-4.5 1.8-4.5 4.6V11H7v4h2.5v7h4v-7h3l.5-4h-3.5V8.8c0-.5.3-.8.5-.8Z"/></svg>'
ICON_GLOBE = '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8"><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.5 2.6 3.8 5.6 3.8 9s-1.3 6.4-3.8 9c-2.5-2.6-3.8-5.6-3.8-9S9.5 5.6 12 3Z"/></svg>'

NAV = [("index.html", "Home"), ("about.html", "Company Profile"), ("products.html", "Products"),
       ("markets.html", "Market Areas"), ("gallery.html", "Gallery"), ("contact.html", "Contact Us")]

PRODUCTS = load("products")["items"]
SPECS = [(x["label"], x["value"]) for x in load("specs")["items"]]


def spec_table():
    rows = "".join(f"<tr><th scope=\"row\">{k}</th><td>{v}</td></tr>" for k, v in SPECS)
    return (f'<div class="table-wrap"><table class="spec"><caption class="sr" hidden>Typical specification</caption>{rows}</table></div>'
            '<p class="fine">Typical specification. Exact values are confirmed for each lot and order; lab reports can be shared on request.</p>')


# ---------- markets ----------
# (slug, name, kind, group, local context, logistics, uses)
_M = load("markets")
INDIA_STATES = [(x["slug"], x["name"], x["context"], x["logistics"], x["uses"]) for x in _M["states"]]
INDIA_CITIES = [(x["slug"], x["name"], x["state"], x["context"], x["logistics"], x["uses"]) for x in _M["cities"]]
COUNTRIES = [(x["slug"], x["name"], x["region"], x["context"], x["logistics"], x["uses"]) for x in _M["countries"]]


def esc(s):
    return html.escape(s, quote=True)


def head(title, desc, keywords, path, extra_ld=None):
    canonical = f"{SITE}/{path}" if path != "index.html" else f"{SITE}/"
    ld = ""
    if extra_ld:
        for obj in extra_ld:
            ld += f'<script type="application/ld+json">{json.dumps(obj, ensure_ascii=False)}</script>\n'
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{esc(title)}</title>
<meta name="claude:viewport-fit-sides" content="cover">
<meta name="description" content="{esc(desc)}">
<meta name="keywords" content="{esc(", ".join(keywords))}">
<link rel="canonical" href="{canonical}">
<meta property="og:type" content="website">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:image" content="{SITE}/images/logo.png">
<meta property="og:url" content="{canonical}">
<link rel="icon" href="images/logo-small.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,650;12..96,700&family=IBM+Plex+Mono:wght@500;600&family=Source+Sans+3:wght@400;600;700&display=swap">
<link rel="stylesheet" href="css/style.css">
{ld}</head>
<body>
'''


def header(active):
    links = "".join(
        f'<a href="{h}"{CUR if h == active else ""}>{t}</a>' for h, t in NAV)
    return f'''<div class="topline"><div class="wrap"><div class="tl-left">{topline_phones()}<span>{ADDRESS}</span></div>
<div class="tl-right">Manufacturer · Supplier · Wholesaler · Exporter</div></div></div>
<header class="site-header"><div class="wrap">
<a class="brand" href="index.html"><img src="images/logo.png" alt="{NAME} logo" width="96" height="87"><span><b>{NAME}</b><small>Sesame seeds · Odisha, India</small></span></a>
<nav class="nav" aria-label="Main">{links}</nav>
<div class="lang notranslate"><button class="lang-btn" type="button" aria-expanded="false" aria-haspopup="true">{ICON_GLOBE}<span class="lang-label">English</span></button>
<div class="lang-panel" hidden><label for="lang-search" class="sr" hidden>Search language</label><input id="lang-search" type="search" placeholder="Search language…" autocomplete="off">
<ul class="lang-list"></ul><p class="lang-note" hidden>Translation works once the website is live on its own domain. This preview cannot load the translation service.</p></div></div>
<button class="menu-btn" type="button" aria-expanded="false">Menu</button>
</div></header>
<main>
'''


def footer():
    prod = "".join(f'<li><a href="{p["slug"]}.html">{p["name"]}</a></li>' for p in PRODUCTS)
    mk = "".join(f'<li><a href="{s}">{n}</a></li>' for s, n in [
        ("sesame-seeds-supplier-in-mumbai.html", "Mumbai"), ("sesame-seeds-supplier-in-delhi.html", "Delhi"),
        ("sesame-seeds-supplier-in-kolkata.html", "Kolkata"), ("sesame-seeds-exporter-to-uae.html", "UAE"),
        ("sesame-seeds-exporter-to-china.html", "China"), ("sesame-seeds-exporter-to-usa.html", "USA"),
        ("markets.html", "All market areas →")])
    return f'''</main>
<footer class="site-footer"><div class="wrap">
<div class="f-grid">
<div class="f-brand"><img src="images/logo.png" alt="" width="72" height="72"><b style="font:700 1.3rem var(--f-display)">{NAME}</b>
<p class="muted" style="color:var(--on-band-muted)">{SLOGAN}. Manufacturer, supplier, wholesaler and exporter of red and brown sesame seeds.</p>
<div class="social"><a href="{WA}" target="_blank" rel="noopener">{ICON_WA}WhatsApp</a><a href="{INSTAGRAM}" target="_blank" rel="noopener">{ICON_IG}Instagram</a><a href="{FACEBOOK}" target="_blank" rel="noopener">{ICON_FB}Facebook</a></div></div>
<div><h4>Products</h4><ul>{prod}<li><a href="products.html">All products</a></li></ul></div>
<div><h4>Markets</h4><ul>{mk}</ul></div>
<div><h4>Contact</h4><ul>{footer_contacts()}<li><a href="{MAPS}" target="_blank" rel="noopener">{ADDRESS}</a></li><li><a href="contact.html">Send an enquiry</a></li></ul></div>
</div>
<div class="f-bottom"><span>© <span data-year>2026</span> {NAME}. All rights reserved.</span><span>{"Developed and Marketed by <b>" + esc(CREDIT) + "</b>" if CREDIT else ""}</span></div>
</div></footer>
<a class="wa-float" href="{WA}?text=Hello%20Jagannath%20Traders%2C%20I%20am%20interested%20in%20sesame%20seeds." target="_blank" rel="noopener" aria-label="Chat on WhatsApp">{ICON_WA}</a>
<script src="js/main.js"></script>
</body>
</html>
'''


def page(path, title, desc, keywords, body, ld=None):
    doc = head(title, desc, keywords, path, ld) + header(path if path in dict(NAV) else active_for(path)) + body + footer()
    open(os.path.join(OUT, path), "w").write(doc)
    return path


def active_for(path):
    if path.startswith("sesame-seeds-"):
        return "markets.html"
    if any(path == p["slug"] + ".html" for p in PRODUCTS):
        return "products.html"
    return path


ORG_LD = {
    "@context": "https://schema.org", "@type": "Organization", "name": NAME, "slogan": SLOGAN,
    "url": SITE + "/", "logo": SITE + "/images/logo.png", "telephone": CONTACTS["india"]["phone"], "email": EMAIL,
    "address": {"@type": "PostalAddress", "addressLocality": "Gabarghata", "addressRegion": "Odisha", "postalCode": "756087", "addressCountry": "IN"},
    "sameAs": [INSTAGRAM, FACEBOOK],
    "contactPoint": [
        {"@type": "ContactPoint", "telephone": CONTACTS["india"]["phone"], "email": EMAIL, "contactType": "sales", "areaServed": "IN", "name": "India (Domestic)", "availableLanguage": ["English", "Hindi", "Odia"]},
        {"@type": "ContactPoint", "telephone": CONTACTS["intl"]["phone"], "email": EMAIL, "contactType": "sales", "areaServed": "Worldwide", "name": "International (Export)", "availableLanguage": ["English", "Hindi"]}],
}


def cta_band(title="Need a price for your next lot?", text="Share the product, quantity and delivery location on WhatsApp. We reply with price, specification and dispatch time."):
    return f'''<section class="band section"><div class="wrap cta">
<div class="stack"><p class="eyebrow">Get a quotation</p><h2>{title}</h2><p class="lead">{text}</p></div>
<div class="btn-row">{wa_btns()}<a class="btn btn-ghost" href="contact.html">Enquiry form</a></div>
</div></section>
'''


def product_cards():
    return '<div class="products">' + "".join(f'''<a class="p-card" href="{p["slug"]}.html"><div class="img"><img src="{img_(p["img"])}" alt="{p["name"]}" loading="lazy"></div>
<div class="body"><span class="chip">{p["chip"]}</span><h3>{p["name"]}</h3><p class="muted">{p["short"]}</p><span class="more">View specification →</span></div></a>''' for p in PRODUCTS) + "</div>"


def all_locations():
    """(display name, link) for India first, then states, cities and countries."""
    out = [("India", "markets.html")]
    out += [(s[1], market_slug("state", s[0])) for s in INDIA_STATES]
    out += [(c[1], market_slug("city", c[0])) for c in INDIA_CITIES]
    out += [(c[1], market_slug("country", c[0])) for c in COUNTRIES]
    return out


def location_keywords(p):
    """Location-wise keyword lines for one product: manufacturer, wholesaler, supplier & exporter in <location>."""
    n = p["name"]
    items = "".join(
        f'<li><a href="{href}">{n} Manufacturer, Wholesaler, Supplier &amp; Exporter in {loc}</a></li>'
        for loc, href in all_locations())
    return (f'<div class="loc-kw"><p>{NAME} is a leading <b>{n} manufacturer in India</b>, <b>{n} wholesaler in India</b>, '
            f'<b>{n} supplier in India</b> and <b>{n} exporter in India</b>, supplying buyers in every location below.</p>'
            f'<ul>{items}</ul></div>')


def product_kw_list(p):
    n = p["name"]
    roles = ["manufacturer", "wholesaler", "supplier", "exporter"]
    return [f"{n} {r} in {loc}" for loc, _ in all_locations() for r in roles]


def market_slug(kind, slug):
    return f"sesame-seeds-supplier-in-{slug}.html" if kind != "country" else f"sesame-seeds-exporter-to-{slug}.html"


def markets_regions(compact=False):
    states = "".join(f'<a href="{market_slug("state", s[0])}">{s[1]}</a>' for s in INDIA_STATES)
    cities = "".join(f'<a href="{market_slug("city", c[0])}">{c[1]}</a>' for c in INDIA_CITIES)
    regions = {}
    for c in COUNTRIES:
        regions.setdefault(c[2], []).append(c)
    order = ["Middle East", "Middle East & Europe", "Africa", "Europe", "Europe & Central Asia", "East Asia", "South-East Asia", "South Asia", "Americas"]
    groups = {"Middle East & Africa": ["Middle East", "Middle East & Europe", "Africa"], "Europe": ["Europe", "Europe & Central Asia"],
              "East & South-East Asia": ["East Asia", "South-East Asia"], "South Asia & Americas": ["South Asia", "Americas"]}
    cards = [f'<div class="region"><h3>Indian states <small>{len(INDIA_STATES)}</small></h3><div class="tags">{states}</div></div>',
             f'<div class="region"><h3>Indian cities <small>{len(INDIA_CITIES)}</small></h3><div class="tags">{cities}</div></div>']
    for g, keys in groups.items():
        cs = [c for k in keys for c in regions.get(k, [])]
        tags = "".join(f'<a href="{market_slug("country", c[0])}">{c[1]}</a>' for c in cs)
        cards.append(f'<div class="region"><h3>{g} <small>{len(cs)}</small></h3><div class="tags">{tags}</div></div>')
    return '<div class="region-grid">' + "".join(cards) + "</div>"


# ======================= PAGES =======================
def build_home():
    slides = [(x["image"], x["alt"], x["eyebrow"], x["heading"], x["sub"], (x["button_link"], x["button_label"]))
              for x in load("banner")["slides"]]
    sl = "".join(f'''<div class="slide" role="group" aria-roledescription="slide" aria-label="{i+1} of {len(slides)}">
<img src="{img_(img)}" alt="{esc(alt)}"{' loading="lazy"' if i else ''}>
<div class="slide-text wrap"><p class="eyebrow">{esc(eb)}</p><h2 class="slide-h">{esc(h)}</h2><p class="slide-sub">{esc(sub)}</p>
<div class="btn-row"><a class="btn btn-wa" href="{WA}" target="_blank" rel="noopener">{ICON_WA}Get a quote</a><a class="btn btn-ghost" href="{esc(cta[0])}">{esc(cta[1])}</a></div></div></div>'''
                 for i, (img, alt, eb, h, sub, cta) in enumerate(slides))
    dots = "".join(f'<button type="button" aria-label="Slide {i+1}"{CUR_T if i == 0 else ""}></button>' for i in range(len(slides)))
    banner = f'''<section class="banner" aria-roledescription="carousel" aria-label="{NAME} highlights">
<div class="slides" tabindex="0">{sl}</div>
<button class="bn-arrow bn-prev" type="button" aria-label="Previous slide">‹</button><button class="bn-arrow bn-next" type="button" aria-label="Next slide">›</button>
<div class="bn-dots">{dots}</div></section>
'''
    body = banner + f'''<section class="hero"><div class="wrap hero-grid">
<div>
<p class="eyebrow">Gabarghata, Odisha · India</p>
<h1 style="margin-top:1rem"><em>Red</em> &amp; <span class="b">Brown</span> Sesame Seeds, supplied in bulk to India and the world.</h1>
<p class="slogan">{SLOGAN}</p>
<p class="lead" style="margin-top:1rem">{NAME} is a manufacturer, supplier, wholesaler and exporter of natural sesame seeds. We clean, grade and pack every lot to your specification and ship by truck across India and by container worldwide.</p>
<div class="roles"><span>Manufacturer</span><span>Supplier</span><span>Wholesaler</span><span>Exporter</span></div>
<div class="btn-row">{wa_btns("Get a quote on WhatsApp")}<a class="btn btn-ghost" href="products.html">View products</a></div>
</div>
<div class="photo"><img src="images/red-sesame-seeds.svg" alt="Close-up of natural red sesame seeds">
<div class="spec-tag"><b>Red Sesame Seeds · typical lot</b><span>Purity</span><span>99.5 / 0.5</span><span>Moisture</span><span>6% max</span><span>Origin</span><span>Odisha, India</span><span>Packing</span><span>25 / 50 kg bags</span></div></div>
</div></section>

<section class="strip"><div class="wrap">
<div><b>Direct from source</b><span>Bought from sesame-growing belts of Odisha</span></div>
<div><b>Cleaned &amp; graded</b><span>Purity grades up to 99.95% sortex</span></div>
<div><b>Bulk ready</b><span>Truck loads and 20 ft containers</span></div>
<div><b>Export documents</b><span>Phytosanitary, origin and lab reports on request</span></div>
</div></section>

<section class="section"><div class="wrap">
<div class="section-head"><p class="eyebrow">Products &amp; categories</p><h2>Three natural sesame grades, packed to your order</h2><p class="lead">Choose the grade that fits your use: oil milling, sweets and confectionery, bakery or re-export.</p></div>
{product_cards()}
</div></section>

<section class="band section"><div class="wrap">
<div class="section-head"><p class="eyebrow">How every lot is prepared</p><h2>From the farm gate to your warehouse</h2></div>
<ol class="process">
<li><b>Sourcing</b><span>Seed bought from farmers and mandis in Odisha's sesame belts.</span></li>
<li><b>Cleaning</b><span>Machine cleaning removes dust, stones and stalks.</span></li>
<li><b>Grading</b><span>Sorted by size, colour and purity grade.</span></li>
<li><b>Quality check</b><span>Moisture, purity and oil checks for each lot.</span></li>
<li><b>Packing</b><span>25 / 50 kg PP or jute bags, private label on request.</span></li>
<li><b>Dispatch</b><span>Truck loads in India; containers from Indian ports.</span></li>
</ol>
</div></section>

<section class="section"><div class="wrap split">
<div class="prose"><p class="eyebrow">Typical specification</p><h2>Specification you can put in a contract</h2>
<p class="lead">International buyers ask for numbers, not adjectives. These are the parameters we quote against. Every lot is confirmed before dispatch.</p>
<div class="btn-row" style="margin-top:.5rem"><a class="btn btn-gold" href="contact.html">Ask for a sample</a></div></div>
<div>{spec_table()}</div>
</div></section>

<section class="section" style="padding-top:0"><div class="wrap">
<div class="section-head"><p class="eyebrow">Market areas</p><h2>Where we supply</h2><p class="lead">Regular dispatches to wholesalers, oil mills and processors across India, and export containers to buyers in Asia, the Middle East, Europe and the Americas.</p></div>
{markets_regions()}
<p style="margin-top:1.5rem"><a class="btn btn-ghost" href="markets.html">See all market areas</a></p>
</div></section>
''' + cta_band()
    ld = [dict(ORG_LD), {"@context": "https://schema.org", "@type": "WebSite", "name": NAME, "url": SITE + "/"}]
    return page("index.html", f"{NAME} | Red & Brown Sesame Seeds Manufacturer, Supplier & Exporter in India",
                "Jagannath Traders, Gabarghata, Odisha: manufacturer, supplier, wholesaler and exporter of red sesame seeds, brown sesame seeds and brown & red sesame seeds. Bulk supply across India and export worldwide.",
                ["sesame seeds supplier in India", "red sesame seeds supplier", "brown sesame seeds supplier", "sesame seeds exporter India", "sesame seeds manufacturer Odisha", "sesame seeds wholesaler"],
                body, ld)


def page_hero(crumb, eyebrow, h1, lead, kws=None):
    kw = ""
    if kws:
        kw = '<div class="kw">' + "".join(f"<span>{esc(k)}</span>" for k in kws) + "</div>"
    return f'''<section class="page-hero"><div class="wrap">
<nav class="crumbs" aria-label="Breadcrumb"><a href="index.html">Home</a>{crumb}</nav>
<p class="eyebrow">{eyebrow}</p><h1>{h1}</h1><p class="lead">{lead}</p>{kw}
</div></section>
'''


def build_about():
    rows = [("Company", NAME), ("Nature of business", "Manufacturer, Supplier, Wholesaler and Exporter"),
            ("Products", "Red Sesame Seeds, Brown Sesame Seeds, Brown & Red Sesame Seeds"),
            ("Location", ADDRESS), ("Supply", "Bulk and wholesale: truck loads in India, containers for export"),
            ("Packing", "25 kg / 50 kg PP or jute bags; private label available"),
            ("Markets", "All major Indian states and cities; Middle East, Asia, Europe and the Americas"),
            ("Phone / WhatsApp", phones_text()), ("Email", EMAIL)]
    table = '<div class="table-wrap"><table class="spec">' + "".join(f'<tr><th scope="row">{k}</th><td>{v}</td></tr>' for k, v in rows) + "</table></div>"
    body = page_hero(' › <span>Company Profile</span>', "About us", f"Company profile of {NAME}",
                     f"{SLOGAN}. A sesame seed business rooted in Odisha, supplying buyers across India and overseas.") + f'''
<section class="section"><div class="wrap split">
<div class="prose">
<h2>Who we are</h2>
<p>{NAME} is based in Gabarghata, Odisha, in the middle of one of eastern India's sesame-growing regions. We work in one crop and know it well: natural red and brown sesame seeds.</p>
<p>We buy seed directly from farmers and local mandis, clean and grade it in our facility, and supply it in bulk to oil mills, sweet and snack makers, wholesalers and exporters. Being close to the source lets us choose good lots at harvest and offer steady supply through the year.</p>
<h2>What we stand for</h2>
<ul><li><b>Honest specification.</b> We quote purity, moisture and admixture in numbers and confirm them for each lot.</li>
<li><b>Reliable dispatch.</b> Orders are packed and loaded on the dates we commit to.</li>
<li><b>Fair dealing.</b> Long-term buyers get consistent quality and transparent pricing.</li></ul>
</div>
<div class="stack"><div class="photo" style="aspect-ratio:4/3"><img src="images/sesame-field.svg" alt="Sesame plants with seed capsules in the field"></div>{table}</div>
</div></section>

<section class="band section"><div class="wrap">
<div class="section-head"><p class="eyebrow">Our process</p><h2>How we prepare every order</h2></div>
<ol class="process">
<li><b>Sourcing</b><span>Seed bought from farmers and mandis in Odisha's sesame belts.</span></li>
<li><b>Cleaning</b><span>Machine cleaning removes dust, stones and stalks.</span></li>
<li><b>Grading</b><span>Sorted by size, colour and purity grade.</span></li>
<li><b>Quality check</b><span>Moisture, purity and oil checks for each lot.</span></li>
<li><b>Packing</b><span>25 / 50 kg PP or jute bags, private label on request.</span></li>
<li><b>Dispatch</b><span>Truck loads in India; containers from Indian ports.</span></li>
</ol></div></section>

<section class="section"><div class="wrap">
<div class="section-head"><p class="eyebrow">Why buyers work with us</p><h2>Built for wholesale and export buyers</h2></div>
<div class="facts">
<div class="fact"><b>Close to the crop</b><span>Located in Odisha's sesame region, so we buy fresh lots at harvest.</span></div>
<div class="fact"><b>Grades for every use</b><span>From mill-grade natural seed to 99.95% sortex-cleaned lots.</span></div>
<div class="fact"><b>Export-ready paperwork</b><span>Commercial invoice, packing list, certificate of origin, phytosanitary and lab reports on request.</span></div>
<div class="fact"><b>Flexible packing</b><span>25 kg and 50 kg bags, PP or jute, with your brand printed.</span></div>
<div class="fact"><b>East-coast ports</b><span>Easy access to Kolkata / Haldia, Paradip, Dhamra and Visakhapatnam.</span></div>
<div class="fact"><b>Quick replies</b><span>Prices and specifications on WhatsApp, usually the same day.</span></div>
</div></div></section>
''' + cta_band()
    return page("about.html", f"Company Profile | {NAME}, Sesame Seeds Manufacturer & Exporter, Odisha",
                f"About {NAME}: sesame seeds manufacturer, supplier, wholesaler and exporter from Gabarghata, Odisha, India. Natural red and brown sesame seeds for oil mills, food processors and importers.",
                ["about Jagannath Traders", "sesame seeds company Odisha", "sesame seeds manufacturer India", "sesame seeds exporter company"], body, [ORG_LD])


def build_products():
    body = page_hero(' › <span>Products</span>', "Products &amp; categories", "Natural sesame seeds",
                     "Three grades of natural (unhulled) sesame seeds, cleaned, graded and packed to buyer specification.",
                     ["red sesame seeds", "brown sesame seeds", "brown & red sesame seeds", "natural sesame seeds", "bulk sesame supplier"]) + f'''
<section class="section"><div class="wrap">
<div class="section-head"><p class="eyebrow">Category · Natural sesame seeds</p><h2>Choose your grade</h2></div>
{product_cards()}
</div></section>
<section class="section" style="padding-top:0"><div class="wrap split">
<div class="prose"><p class="eyebrow">Applies to all grades</p><h2>Typical specification</h2><p class="lead">Purity grade, packing and labelling are chosen per order. Samples can be sent before you confirm a contract.</p></div>
<div>{spec_table()}</div></div></section>
''' + "".join(f'''<section class="section" style="padding-top:0"><div class="wrap">
<div class="section-head"><p class="eyebrow">{p["chip"]} · supply locations</p><h2>{p["name"]} Manufacturer, Wholesaler, Supplier &amp; Exporter</h2>
<p class="lead">{p["short"]} <a href="{p["slug"]}.html" style="color:var(--gold-ink);font-weight:700">View {p["name"]} →</a></p></div>
{location_keywords(p)}</div></section>
''' for p in PRODUCTS) + cta_band()
    ld = [{"@context": "https://schema.org", "@type": "ItemList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "url": f"{SITE}/{p['slug']}.html", "name": p["name"]} for i, p in enumerate(PRODUCTS)]}]
    page("products.html", f"Sesame Seeds Products | Red, Brown, Brown & Red Sesame | {NAME}",
         "Red sesame seeds, brown sesame seeds and brown & red sesame seeds from Jagannath Traders, Odisha. Bulk supply with purity up to 99.95%, 25/50 kg packing, export worldwide.",
         ["sesame seeds products", "red sesame seeds", "brown sesame seeds", "natural sesame seeds supplier India"], body, ld)

    for p in PRODUCTS:
        others = [o for o in PRODUCTS if o is not p]
        uses = "".join(f"<li>{u}</li>" for u in p["uses"])
        other_links = "".join(f'<a href="{o["slug"]}.html">{o["name"]}</a>' for o in others)
        top_markets = "".join(f'<a href="{market_slug("city", c[0])}">{p["name"]} supplier in {c[1]}</a>' for c in INDIA_CITIES[:6]) + \
                      "".join(f'<a href="{market_slug("country", c[0])}">{p["name"]} exporter to {c[1]}</a>' for c in COUNTRIES[:6])
        body = page_hero(f' › <a href="products.html">Products</a> › <span>{p["name"]}</span>', p["chip"],
                         f'{p["name"]} manufacturer, supplier &amp; exporter', p["short"], p["kw"]) + f'''
<section class="section"><div class="wrap split">
<div class="stack"><div class="photo" style="aspect-ratio:4/3"><img src="{img_(p["img"])}" alt="{p["name"]} close-up"></div>
<div class="photo" style="aspect-ratio:16/9"><img src="{img_(p["bowl"])}" alt="{p["name"]} ready for packing" loading="lazy"></div></div>
<div class="prose">
<h2>About this product</h2>{"".join(f"<p>{b}</p>" for b in p["body"])}
<h2>Common uses</h2><ul>{uses}</ul>
<h2>Specification</h2>{spec_table()}
<div class="btn-row" style="margin-top:.5rem">{wa_btns("Get price:", esc("Hello, I need a quote for " + p["name"]))}</div>
<h2>Other products</h2><div class="tags">{other_links}</div>
</div></div></section>
<section class="section" style="padding-top:0"><div class="wrap"><div class="section-head"><p class="eyebrow">Supply locations</p><h2>{p["name"]} Manufacturer, Wholesaler, Supplier &amp; Exporter by location</h2></div>{location_keywords(p)}</div></section>
''' + cta_band()
        ld = [{"@context": "https://schema.org", "@type": "Product", "name": p["name"], "description": p["short"],
               "image": f"{SITE}/{img(p['img'])}", "brand": {"@type": "Brand", "name": NAME},
               "countryOfOrigin": "India", "manufacturer": {"@type": "Organization", "name": NAME}}]
        page(f'{p["slug"]}.html', f'{p["name"]} Manufacturer, Supplier & Exporter in India | {NAME}',
             f'{p["name"]} supplier and exporter from Odisha, India. {p["short"]} Bulk packing 25/50 kg, purity up to 99.95%. Get a quote on WhatsApp {PHONE}.',
             p["kw"] + [f'{p["name"]} {r} in India' for r in ("manufacturer", "wholesaler", "supplier", "exporter")], body, ld)


def build_gallery():
    items = [(x["image"], x["title"]) for x in load("gallery")["items"]]
    grid = "".join(f'<button type="button"><div class="g-img"><img src="{img_(f)}" alt="{esc(t)}" loading="lazy"></div><span>{esc(t)}</span></button>' for f, t in items)
    body = page_hero(' › <span>Gallery</span>', "Gallery", "Our products, packing and crop",
                     "A look at our sesame seed grades, packing and the crop they come from. Click any image to enlarge.") + f'''
<section class="section"><div class="wrap"><div class="gallery">{grid}</div></div></section>
<dialog class="lightbox" aria-label="Image viewer"><img src="" alt=""><p><span class="cap"></span><button class="close" type="button">Close</button></p></dialog>
''' + cta_band()
    page("gallery.html", f"Gallery | Sesame Seeds Photos | {NAME}",
         "Photos of red sesame seeds, brown sesame seeds, packing and the sesame crop from Jagannath Traders, Odisha.",
         ["sesame seeds photos", "red sesame seeds image", "brown sesame seeds image"], body)


def build_contact():
    products = "".join(f"<option>{p['name']}</option>" for p in PRODUCTS)
    body = page_hero(' › <span>Contact Us</span>', "Contact us", "Ask for a price or a sample",
                     "Call or WhatsApp us, or fill in the form. The form prepares your enquiry as a WhatsApp message so it reaches us directly.") + f'''
<section class="section"><div class="wrap contact-grid">
<div class="c-card">
<div class="c-row"><span class="label">India (Domestic): phone &amp; WhatsApp</span><span class="val"><span>{CONTACTS["india"]["phone"]}</span><button class="copy notranslate" type="button" data-copy="{CONTACTS["india"]["phone"]}">Copy</button></span></div>
<div class="c-row"><span class="label">International: phone &amp; WhatsApp</span><span class="val"><span>{CONTACTS["intl"]["phone"]}</span><button class="copy notranslate" type="button" data-copy="{CONTACTS["intl"]["phone"]}">Copy</button></span></div>
<div class="c-row"><span class="label">Email</span><span class="val"><span>{EMAIL}</span><button class="copy notranslate" type="button" data-copy="{EMAIL}">Copy</button></span></div>
<div class="c-row"><span class="label">Address</span><span class="val"><span>{ADDRESS}</span></span><a href="{MAPS}" target="_blank" rel="noopener" style="color:var(--gold-ink);font-weight:600">Open in Google Maps →</a></div>
<div class="c-row"><span class="label">Business</span><span>Manufacturer, Supplier, Wholesaler &amp; Exporter of sesame seeds</span></div>
<div class="btn-row">{wa_btns("Chat on WhatsApp")}</div>
<div class="c-row"><span class="label">Follow us</span><div class="social"><a href="{INSTAGRAM}" target="_blank" rel="noopener">{ICON_IG}Instagram</a><a href="{FACEBOOK}" target="_blank" rel="noopener">{ICON_FB}Facebook</a><a href="{WA}" target="_blank" rel="noopener">{ICON_WA}WhatsApp</a></div></div>
</div>
<form class="enquiry c-card" data-wa="{WA_NUM}" data-wa-india="{CONTACTS["india"]["wa"]}" data-wa-intl="{CONTACTS["intl"]["wa"]}" novalidate>
<h2 class="full" style="font-size:1.6rem">Enquiry form</h2>
<label>Your name<input id="f-name" name="name" required autocomplete="name" placeholder="e.g. Ahmed Al Mansoori"></label>
<label>Company<input id="f-company" name="company" autocomplete="organization" placeholder="e.g. Gulf Foods LLC"></label>
<label>Enquiring from<select id="f-region" name="region"><option value="india">India</option><option value="intl">Another country</option></select></label>
<label>Country / city<input id="f-country" name="country" required placeholder="e.g. Dubai, UAE"></label>
<label>Product<select id="f-product" name="product">{products}<option>Not sure yet</option></select></label>
<label class="full">Quantity<input id="f-qty" name="qty" placeholder="e.g. 2 × 20 ft containers, or 10 MT"></label>
<label class="full">Message<textarea id="f-message" name="message" placeholder="Purity grade, packing, delivery port, timeline…"></textarea></label>
<div class="full"><button class="btn btn-gold" type="submit">Prepare WhatsApp enquiry</button></div>
<div class="form-result" hidden><b>Your enquiry is ready.</b><pre style="white-space:pre-wrap;margin:0;font:500 .9rem var(--f-mono)"></pre><a class="btn btn-wa" href="{WA}" target="_blank" rel="noopener">{ICON_WA}Send on WhatsApp</a></div>
</form>
</div></section>
'''
    ld = [dict(ORG_LD, **{"@type": "LocalBusiness"})]
    page("contact.html", f"Contact {NAME} | Sesame Seeds Supplier, Gabarghata, Odisha",
         f"Contact Jagannath Traders for red and brown sesame seeds. India: {CONTACTS['india']['phone']}, International: {CONTACTS['intl']['phone']}. Email {EMAIL}. Address: {ADDRESS}.",
         ["contact sesame seeds supplier", "sesame seeds supplier Odisha contact", "Jagannath Traders phone"], body, ld)


def build_markets_hub():
    body = page_hero(' › <span>Market Areas</span>', "Market areas", "Where we supply sesame seeds",
                     f"We supply red and brown sesame seeds across {len(INDIA_STATES)} Indian states, {len(INDIA_CITIES)} major cities and {len(COUNTRIES)} countries. Pick a location for delivery details.",
                     ["sesame seeds supplier in India", "sesame seeds exporter", "red sesame seeds supplier", "brown sesame seeds supplier"]) + f'''
<section class="section"><div class="wrap">{markets_regions()}</div></section>
<section class="band section"><div class="wrap split">
<div class="prose"><p class="eyebrow">Domestic supply</p><h2>Across India by road and rail</h2><p class="lead">Full and part truck loads from Gabarghata to wholesale markets, oil mills and food processors. Rail rakes for large contracts.</p></div>
<div class="prose"><p class="eyebrow">Export</p><h2>Worldwide by container</h2><p class="lead">FOB or CIF from Kolkata / Haldia, Paradip, Visakhapatnam, Mundra or Nhava Sheva. Land routes to Nepal and Bangladesh.</p></div>
</div></section>
''' + cta_band()
    page("markets.html", f"Market Areas | Sesame Seeds Supplier in India & Exporter Worldwide | {NAME}",
         "Jagannath Traders supplies red and brown sesame seeds to Mumbai, Delhi, Kolkata, Chennai and all major Indian cities, and exports to UAE, China, Japan, USA, UK, Europe and more.",
         ["sesame seeds supplier in India", "sesame seeds exporter", "sesame seeds supplier cities", "sesame seeds export countries"], body)


def build_market_pages():
    all_items = []
    for s in INDIA_STATES:
        all_items.append(dict(kind="state", slug=s[0], name=s[1], parent="India", ctx=s[2], log=s[3], uses=s[4], group="India"))
    for c in INDIA_CITIES:
        all_items.append(dict(kind="city", slug=c[0], name=c[1], parent=c[2], ctx=c[3], log=c[4], uses=c[5], group="India"))
    for c in COUNTRIES:
        all_items.append(dict(kind="country", slug=c[0], name=c[1], parent=c[2], ctx=c[3], log=c[4], uses=c[5], group=c[2]))

    built = []
    for i, m in enumerate(all_items):
        n = m["name"]
        set_ctx("intl" if m["kind"] == "country" else "india")
        path = market_slug(m["kind"], m["slug"])
        if m["kind"] == "country":
            kws = [f"red sesame seeds exporter to {n}", f"brown sesame seeds exporter to {n}", f"sesame seeds supplier in {n}",
                   f"Indian sesame seeds importer {n}", f"natural sesame seeds {n}"]
            h1 = f"Red &amp; Brown Sesame Seeds Exporter to {n}"
            title = f"Sesame Seeds Exporter to {n} | Red & Brown Sesame Supplier from India | {NAME}"
            desc = f"Jagannath Traders exports red sesame seeds, brown sesame seeds and brown & red sesame seeds from India to {n}. {m['log']} Quote on WhatsApp {PHONE}."
            where = f"to {n}"
            lead = f"Indian natural sesame seeds for importers, processors and wholesalers in {n}, shipped from Odisha, India."
        else:
            loc = n if m["kind"] == "state" else f"{n}, {m['parent']}"
            kws = [f"red sesame seeds supplier in {n}", f"brown sesame seeds supplier in {n}", f"sesame seeds wholesaler in {n}",
                   f"sesame seeds manufacturer for {n}", f"til supplier in {n}"]
            h1 = f"Red &amp; Brown Sesame Seeds Supplier in {n}"
            title = f"Red & Brown Sesame Seeds Supplier in {n} | Wholesaler | {NAME}"
            desc = f"Jagannath Traders supplies red sesame seeds, brown sesame seeds and brown & red sesame seeds in {loc} in bulk. {m['log']} Call / WhatsApp {PHONE}."
            where = f"in {n}"
            lead = f"Bulk natural sesame seeds for wholesalers, oil mills and food makers in {loc}, supplied direct from Odisha."

        prods = "".join(f'''<a class="p-card" href="{p["slug"]}.html"><div class="img"><img src="{img_(p["img"])}" alt="{p["name"]} supplier {where}" loading="lazy"></div>
<div class="body"><h3>{p["name"]}</h3><p class="muted">{p["name"]} {"exporter" if m["kind"]=="country" else "supplier"} {where}. {p["short"]}</p><span class="more">Specification →</span></div></a>''' for p in PRODUCTS)

        # related: same group first, then others
        same = [x for x in all_items if x is not m and x["group"] == m["group"]]
        rest = [x for x in all_items if x is not m and x["group"] != m["group"]]
        related = (same[:8] + rest[i % max(1, len(rest)):][:4])[:10]
        rel = "".join(f'<a href="{market_slug(x["kind"], x["slug"])}">{"Exporter to" if x["kind"]=="country" else "Supplier in"} {x["name"]}</a>' for x in related)

        faq = [
            (f"Do you supply sesame seeds {where}?",
             f"Yes. {NAME} supplies red sesame seeds, brown sesame seeds and brown &amp; red sesame seeds {where}. {m['log']}"),
            ("What is the minimum order quantity?",
             "For domestic orders we usually supply from one truck load; for export, from one 20 ft container (about 18–19 MT). Smaller trial lots can be discussed."
             if True else ""),
            ("Can I get a sample before ordering?",
             "Yes. We can send a sample of the grade you need, with the typical specification, so you can check it before confirming the order."),
            (f"How do I get a price for delivery {where}?",
             f"Send the product, quantity, packing and delivery location on WhatsApp at {PHONE}. We reply with a price and dispatch time."),
        ]
        faq_html = "".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in faq)
        ld = [
            {"@context": "https://schema.org", "@type": "Service", "serviceType": "Sesame seeds supply",
             "provider": {"@type": "Organization", "name": NAME, "telephone": PHONE, "url": SITE + "/"},
             "areaServed": {"@type": "Country" if m["kind"] == "country" else ("State" if m["kind"] == "state" else "City"), "name": n},
             "name": re.sub("&amp;", "&", h1)},
            {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
                {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub("&amp;", "&", a)}} for q, a in faq]},
            {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
                {"@type": "ListItem", "position": 2, "name": "Market Areas", "item": SITE + "/markets.html"},
                {"@type": "ListItem", "position": 3, "name": n, "item": f"{SITE}/{path}"}]},
        ]
        region_label = "India" if m["kind"] != "country" else m["parent"]
        body = page_hero(f' › <a href="markets.html">Market Areas</a> › <span>{n}</span>', f"Market area · {region_label}", h1, lead, kws) + f'''
<section class="section"><div class="wrap split">
<div class="prose">
<h2>Sesame seeds {"export to" if m["kind"]=="country" else "supply in"} {n}</h2>
<p>{m["ctx"]}</p>
<p>{NAME}, based in Gabarghata, Odisha, is a manufacturer, supplier, wholesaler and exporter of natural sesame seeds. Buyers {where} order red sesame seeds, brown sesame seeds and our brown &amp; red mix in bulk, cleaned and graded to the purity they need.</p>
<h2>How orders reach {n}</h2>
<p>{m["log"]} Every lot is packed in 25 kg or 50 kg PP or jute bags, with the buyer's label on request.</p>
<h2>How sesame is used {where}</h2>
<p>{m["uses"]}</p>
</div>
<div class="facts" style="grid-template-columns:1fr;align-content:start">
<div class="fact"><b>Products</b><span>Red, Brown, and Brown &amp; Red sesame seeds</span></div>
<div class="fact"><b>Minimum order</b><span>{"One 20 ft container (approx. 18–19 MT)" if m["kind"]=="country" else "One truck load; trial lots on request"}</span></div>
<div class="fact"><b>{"Shipping" if m["kind"]=="country" else "Delivery"}</b><span>{m["log"]}</span></div>
<div class="fact"><b>Contact</b><span>Phone / WhatsApp {PHONE}<br>{EMAIL}</span></div>
</div>
</div></section>

<section class="section" style="padding-top:0"><div class="wrap">
<div class="section-head"><p class="eyebrow">Products available {where}</p><h2>Choose a grade</h2></div>
<div class="products">{prods}</div></div></section>

<section class="section" style="padding-top:0"><div class="wrap split">
<div class="prose"><p class="eyebrow">Specification</p><h2>Typical specification for {n}</h2><p class="lead">Grade, packing and documents are agreed per order. {"Export documents include commercial invoice, packing list, certificate of origin and phytosanitary certificate." if m["kind"]=="country" else "GST invoice and e-way bill with every dispatch."}</p></div>
<div>{spec_table()}</div></div></section>

<section class="section" style="padding-top:0"><div class="wrap">
<div class="section-head"><p class="eyebrow">Questions</p><h2>Frequently asked questions</h2></div>
<div class="faq">{faq_html}</div></div></section>

<section class="section" style="padding-top:0"><div class="wrap">
<div class="section-head"><p class="eyebrow">Nearby &amp; related markets</p><h2>Other places we supply</h2></div>
<div class="tags">{rel}<a href="markets.html">All market areas →</a></div></div></section>
''' + cta_band(f"Buying sesame seeds {where}?", f"Tell us the grade, quantity and delivery point {where}. We reply on WhatsApp with price and dispatch time.")
        page(path, title, desc, kws, body, ld)
        built.append(path)
    set_ctx(None)
    return built


def build_sitemap(paths):
    urls = "".join(f"<url><loc>{SITE}/{'' if p=='index.html' else p}</loc><changefreq>monthly</changefreq><priority>{'1.0' if p=='index.html' else ('0.8' if not p.startswith('sesame-seeds-') else '0.7')}</priority></url>\n" for p in paths)
    open(os.path.join(OUT, "sitemap.xml"), "w").write(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n')
    open(os.path.join(OUT, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\nDisallow: /admin/\nSitemap: {SITE}/sitemap.xml\n")


if __name__ == "__main__":
    import shutil
    shutil.rmtree(OUT, ignore_errors=True)
    shutil.copytree(STATIC, OUT)
    paths = ["index.html", "about.html", "products.html"] + [p["slug"] + ".html" for p in PRODUCTS] + ["markets.html", "gallery.html", "contact.html"]
    build_home(); build_about(); build_products(); build_gallery(); build_contact(); build_markets_hub()
    paths += build_market_pages()
    build_sitemap(paths)
    print(len(paths), "pages")
