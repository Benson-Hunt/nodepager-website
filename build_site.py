#!/usr/bin/env python3
"""Generate the NodePager static site into dist/."""

from __future__ import annotations

import json
import re
import shutil
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DIST = ROOT / "dist"
ORIGIN = "https://nodepager.com"
APP = "https://apps.apple.com/ca/app/nodepager/id6759883083"
BH = "https://bensonhunt.com/"
DEV = "https://apps.apple.com/ca/developer/benson-hunt-technologies/id6779004906"
STAMP = "2026-12-23"

# Replaced in prepare_assets with /css/site.<hash>.css before pages are written.
CSS_HREF = "/css/site.css"

# Solid room state. Arrived is only the button staff tap. Finished clears a room.
SOLID = "Occupied"

COMPLIANCE = (
    "NodePager makes no compliance claims under HIPAA, PHIPA, HIA or PIPEDA. "
    "Your office decides how it fits your own privacy obligations."
)

UPLOAD_CANDIDATES = [
    Path("/home/ubuntu/.cursor/projects/agent-repos-nodepager-website/uploads"),
    Path("/home/ubuntu/.cursor/projects/workspace/uploads"),
]

NAV = [
    ("/how-it-works/", "How it works"),
    ("/features/", "Features"),
    ("/scenarios/", "Scenarios"),
    ("/alternatives/", "Compare"),
    ("/faq/", "FAQ"),
    ("/support/", "Support"),
]

FOOT = [
    (
        "Product",
        [
            ("/how-it-works/", "How it works"),
            ("/features/", "Features"),
            ("/scenarios/", "Scenarios"),
            ("/setup/", "Setup"),
            ("/emergency-alert/", "Emergency alert"),
        ],
    ),
    (
        "For offices",
        [
            ("/dental-office-paging/", "Dental office paging"),
            ("/medical-office-paging/", "Medical office paging"),
            ("/optometry-office-paging/", "Optometry office paging"),
            ("/veterinary-clinic-paging/", "Veterinary clinic paging"),
        ],
    ),
    (
        "Compare",
        [
            ("/alternatives/", "All systems"),
            ("/comlite-alternative/", "Comlite"),
            ("/bluenote-alternative/", "BlueNote"),
            ("/vs-altosignal/", "AltoSignal"),
            ("/venga-alternative/", "Venga"),
            ("/dental-signal-alternative/", "Dental Signal"),
            ("/visicom-alternative/", "VisiCom"),
            ("/replace-comlite-hardware/", "Failed Comlite panels"),
        ],
    ),
    (
        "Company",
        [
            ("/security/", "Security"),
            ("/faq/", "FAQ"),
            ("/privacy/", "Privacy"),
            ("/support/", "Support"),
            (BH, "Benson Hunt Technologies"),
        ],
    ),
]

FEATURES = [
    "A colour and a sound for each person",
    "Room board with wait timers",
    "Hold and room timers",
    "Hide a room for desk devices",
    "Emergency alert inside the office",
]

HAND = (
    '<svg class="hand" viewBox="0 0 48 64" aria-hidden="true" focusable="false">'
    '<rect x="16" y="34" width="18" height="16" rx="6" fill="#C25E00"/>'
    '<rect x="17" y="18" width="4" height="22" rx="2" fill="#C25E00"/>'
    '<rect x="23" y="10" width="4" height="30" rx="2" fill="#C25E00"/>'
    '<rect x="29" y="14" width="4" height="26" rx="2" fill="#C25E00"/>'
    '<rect x="12" y="40" width="5" height="16" rx="2" transform="rotate(-32 14 48)" fill="#C25E00"/>'
    "</svg>"
)


def uploads() -> Path:
    for path in UPLOAD_CANDIDATES:
        if path.is_dir():
            return path
    raise SystemExit("uploads folder not found")


def dumps(obj: object) -> str:
    raw = json.dumps(obj, ensure_ascii=False, indent=2)
    return raw.replace("<", "\\u003c").replace(">", "\\u003e")


def a(href: str, label: str, cls: str = "") -> str:
    rel = ' rel="noopener noreferrer"' if href.startswith("http") else ""
    klass = f' class="{cls}"' if cls else ""
    return f'<a href="{escape(href, quote=True)}"{klass}{rel}>{escape(label)}</a>'


def store_btn(label: str = "Free on the App Store", small: bool = False) -> str:
    cls = "btn btn-sm show-sm" if small else "btn"
    return f'<a class="{cls}" href="{APP}" rel="noopener noreferrer">{escape(label)}</a>'


def rich(text: str) -> str:
    safe = escape(text)
    return safe.replace(
        "support@bensonhunt.com",
        '<a href="mailto:support@bensonhunt.com">support@bensonhunt.com</a>',
    )


def yn(flag: bool) -> str:
    word = "Yes" if flag else "No"
    kind = "yes" if flag else "no"
    return f'<span class="mark {kind}">{word}</span>'


def cell(value: str) -> str:
    if value.startswith("<"):
        return value
    return escape(value)


def table(
    caption: str,
    headers: list[str],
    rows: list[list[str]],
    kind: str = "",
    num_cols: tuple[int, ...] = (),
) -> str:
    def num_attr(index: int) -> str:
        return ' class="num"' if index in num_cols else ""

    head = "".join(
        f'<th scope="col"{num_attr(i)}>{escape(h)}</th>' for i, h in enumerate(headers)
    )
    body: list[str] = []
    for row in rows:
        row_cls = ' class="is-us"' if row[0] == "NodePager" else ""
        cells = [f'<th scope="row">{escape(row[0])}</th>']
        for i, (header, value) in enumerate(zip(headers[1:], row[1:]), start=1):
            cells.append(
                f'<td data-col="{escape(header)}"{num_attr(i)}>{cell(value)}</td>'
            )
        body.append(f"<tr{row_cls}>" + "".join(cells) + "</tr>")
    klass = "cmp" + (f" {kind}" if kind else "")
    return (
        f'<div class="table-wrap"><table class="{klass}">'
        f"<caption>{escape(caption)}</caption>"
        f"<thead><tr>{head}</tr></thead><tbody>{''.join(body)}</tbody></table></div>"
    )


def img(name: str, alt: str, w: int, h: int, eager: bool = False, fold: bool = False) -> str:
    if eager:
        extra = ' fetchpriority="high"'
    elif fold:
        extra = ""
    else:
        extra = ' loading="lazy"'
    return (
        f'<img src="/img/{name}" width="{w}" height="{h}" alt="{escape(alt)}"{extra}>'
    )


def fig(name: str, alt: str, w: int, h: int) -> str:
    return f'<figure class="graphic panel">{img(name, alt, w, h)}</figure>'


def icon(name: str) -> str:
    return f'<img class="icon" src="/img/{name}" width="160" height="160" alt="">'


def board_aside() -> str:
    return shot(
        "ipad-board",
        "NodePager board on iPad with six rooms and six staff, demo office.",
        fold=True,
    )


def shot(name: str, alt: str, eager: bool = False, fold: bool = False) -> str:
    phone = name.startswith("iphone")
    if phone:
        w, h, kind = 600, 1304, "phone"
        sizes = "(min-width: 900px) 300px, 78vw"
    else:
        w, h, kind = 600, 724, "ipad"
        sizes = "(min-width: 1024px) 440px, 92vw" if eager else "(min-width: 900px) 400px, 92vw"
    srcset = f"/img/{name}-400.webp 400w, /img/{name}-600.webp 600w"
    if not phone:
        srcset += f", /img/{name}-700.webp 700w"
    if eager:
        extra = ' fetchpriority="high"'
    elif fold:
        extra = ""
    else:
        extra = ' loading="lazy"'
    return (
        '<figure class="device-panel"><div class="bezel '
        f'{kind}"><img src="/img/{name}-600.webp" '
        f'srcset="{srcset}" '
        f'sizes="{sizes}" width="{w}" height="{h}" alt="{escape(alt)}"{extra}>'
        "</div></figure>"
    )


def visual(inner: str) -> str:
    return f'<div class="card-visual">{inner}</div>'


def state_minis() -> str:
    return '<span class="mini" aria-hidden="true"><i></i><i></i><i></i><i></i></span>'


def chips() -> str:
    swatches = (
        ("teal", "Teal"),
        ("blue", "Blue"),
        ("indigo", "Indigo"),
        ("violet", "Violet"),
        ("magenta", "Magenta"),
        ("green", "Green"),
        ("cyan", "Cyan"),
        ("gray", "Gray"),
    )
    items = "".join(
        f'<li><i class="{cls}"></i><span>{escape(name)}</span></li>' for cls, name in swatches
    )
    return f'<ul class="chips">{items}</ul>'


def section(title: str, inner: str, anchor: str) -> str:
    blob = f"{title} {re.sub(r'<[^>]+>', ' ', inner)}"
    words = len(re.sub(r"\s+", " ", blob).split())
    media = any(
        token in inner
        for token in (
            "<table",
            "<figure",
            'class="cards',
            'class="legend',
            'class="demo',
            'class="chips',
            "device-panel",
            'class="pair',
            'class="facts',
            'class="split-2',
            "state-row",
            "emergency-panel",
            'class="rows',
        )
    )
    tight = " tight" if (not media and words < 60) else ""
    return (
        f'<section class="band{tight}" aria-labelledby="{anchor}"><div class="wrap">'
        f'<div class="sec-head"><h2 id="{anchor}">{escape(title)}</h2></div>'
        f"{inner}</div></section>"
    )


def faq_html(items: list[tuple[str, str, str]]) -> str:
    blocks = []
    for fid, question, answer in items:
        blocks.append(
            f'<details class="fold" id="{escape(fid)}" open>'
            f"<summary><h3>{escape(question)}</h3></summary>"
            f'<div class="fold-body"><p>{rich(answer)}</p></div></details>'
        )
    return "\n".join(blocks)


def crumbs(items: list[tuple[str, str]], minis: bool = False) -> str:
    parts = ['<nav class="crumbs" aria-label="Breadcrumb" data-skip-words><ol>']
    for i, (href, name) in enumerate(items):
        if i == len(items) - 1:
            parts.append(f'<li><span aria-current="page">{escape(name)}</span></li>')
        else:
            parts.append(f"<li>{a(href, name)}</li>")
    parts.append("</ol></nav>")
    nav = "".join(parts)
    if not minis:
        return nav
    return f'<div class="crumb-row">{nav}{state_minis()}</div>'


def hero(h1: str, lead: str, nxt: str, nxt_label: str, trail: str = "", aside: str = "") -> str:
    copy = (
        f"{trail}<h1>{escape(h1)}</h1>"
        f'<p class="lead">{escape(lead)}</p>'
        f'<div class="cta">{store_btn()}{a(nxt, nxt_label, "textlink")}</div>'
    )
    if aside:
        return (
            '<section class="band hero"><div class="wrap hero-split">'
            f'<div class="hero-copy">{copy}</div><div class="hero-aside">{aside}</div>'
            "</div></section>"
        )
    return f'<section class="band hero"><div class="wrap">{copy}</div></section>'


def end() -> str:
    return (
        '<section class="band end"><div class="wrap"><div class="panel">'
        "<h2>Try it in your office today.</h2>"
        "<p>Free on the App Store. Works on iPhone and iPad with iOS 26 or later.</p>"
        f"{store_btn()}</div></div></section>"
    )


def legend() -> str:
    return (
        '<ul class="legend">'
        '<li><span class="tile idle"></span><b>Ready</b><span class="sub">Plain</span></li>'
        '<li><span class="tile paged"></span><b>Paged</b><span class="sub">Flashing</span></li>'
        f'<li><span class="tile occupied"></span><b>{escape(SOLID)}</b><span class="sub">Solid</span></li>'
        f'<li><span class="tile hold">{HAND}</span><b>Hold</b><span class="sub">Orange tint</span></li>'
        "</ul>"
    )


def demo() -> str:
    people = [("p1", "Ann", "A", "teal"), ("p2", "Raj", "R", "blue"), ("p3", "Mei", "M", "violet")]
    who = []
    for pid, name, initial, tone in people:
        checked = " checked" if pid == "p1" else ""
        who.append(
            f'<input type="radio" name="who" id="{pid}"{checked}>'
            f'<label class="pp {tone}" for="{pid}"><i>{initial}</i><span>{escape(name)}</span></label>'
        )
    tones = ["teal", "blue", "violet"]
    checked_at = {1: 3, 2: 4, 3: 1, 4: 1}
    rooms = []
    for n in range(1, 5):
        aria = [
            f"Room {n} ready",
            f"Room {n} paged for Ann",
            f"Room {n} {SOLID.lower()} by Ann",
            f"Room {n} paged for Raj",
            f"Room {n} {SOLID.lower()} by Raj",
            f"Room {n} paged for Mei",
            f"Room {n} {SOLID.lower()} by Mei",
        ]
        inputs = []
        for i, label in enumerate(aria, start=1):
            checked = " checked" if checked_at[n] == i else ""
            inputs.append(
                f'<input type="radio" name="r{n}" id="r{n}-{i}" aria-label="{escape(label)}"{checked}>'
            )
        labels = []
        for slot_i, radio in enumerate((2, 4, 6), start=1):
            labels.append(
                f'<label class="i{slot_i}" for="r{n}-{radio}"><b>Room {n}</b><span>Ready</span></label>'
            )
        for tone, radio in zip(tones, (3, 5, 7)):
            labels.append(
                f'<label class="c-{tone} is-paged" for="r{n}-{radio}">'
                f"<b>Room {n}</b><span>Paged</span></label>"
            )
        for tone in tones:
            labels.append(
                f'<label class="a-{tone} is-solid" for="r{n}-1">'
                f"<b>Room {n}</b><span>{escape(SOLID)}</span></label>"
            )
        rooms.append(
            f'<div class="room" role="radiogroup" aria-label="Room {n}">'
            + "".join(inputs)
            + "".join(labels)
            + "</div>"
        )
    return (
        '<div class="demo" role="group" aria-label="Tap demo" data-skip-words>'
        '<div class="demo-top"><fieldset><legend class="label">1 Pick a person</legend>'
        f'<div class="people">{"".join(who)}</div></fieldset>'
        '<ol class="steps">'
        "<li><b>2</b>Tap a room. It flashes in that colour.</li>"
        f"<li><b>3</b>Tap again. The tile shows {escape(SOLID)}.</li>"
        "<li><b>4</b>Tap once more. Finished clears it.</li>"
        "</ol></div>"
        f'<fieldset class="rooms-set"><legend class="label">Rooms</legend><div class="board">{"".join(rooms)}</div></fieldset>'
        "<p class=\"note\">Keyboard: Tab to a room, then use the arrow keys.</p>"
        "</div>"
    )


def org_node() -> dict:
    return {
        "@type": "Organization",
        "@id": f"{ORIGIN}/#org",
        "name": "Benson Hunt Technologies",
        "url": BH,
        "email": "support@bensonhunt.com",
        "sameAs": [DEV],
        "contactPoint": {
            "@type": "ContactPoint",
            "contactType": "customer support",
            "email": "support@bensonhunt.com",
            "url": f"{ORIGIN}/support/",
        },
    }


def website_node() -> dict:
    return {
        "@type": "WebSite",
        "@id": f"{ORIGIN}/#website",
        "url": f"{ORIGIN}/",
        "name": "NodePager",
        "publisher": {"@id": f"{ORIGIN}/#org"},
        "inLanguage": "en-CA",
    }


def app_full() -> dict:
    return {
        "@type": "SoftwareApplication",
        "@id": f"{ORIGIN}/#app",
        "name": "NodePager",
        "alternateName": ["Node Pager"],
        "description": (
            "Free office paging app for iPad and iPhone. Devices page each other "
            "over local Wi-Fi or Bluetooth with no server, no account and no internet."
        ),
        "applicationCategory": "BusinessApplication",
        "operatingSystem": "iPadOS, iOS",
        "downloadUrl": APP,
        "installUrl": APP,
        "isAccessibleForFree": True,
        "offers": {"@type": "Offer", "price": "0", "priceCurrency": "CAD", "url": APP},
        "featureList": FEATURES,
        "image": f"{ORIGIN}/img/og.png",
        "publisher": {"@id": f"{ORIGIN}/#org"},
        "inLanguage": "en-CA",
    }


def app_compact(with_features: bool = False) -> dict:
    node: dict = {
        "@type": "SoftwareApplication",
        "@id": f"{ORIGIN}/#app",
        "name": "NodePager",
        "url": f"{ORIGIN}/",
        "applicationCategory": "BusinessApplication",
        "operatingSystem": "iPadOS, iOS",
        "downloadUrl": APP,
        "isAccessibleForFree": True,
        "offers": {"@type": "Offer", "price": "0", "priceCurrency": "CAD", "url": APP},
    }
    if with_features:
        node["featureList"] = FEATURES
    return node


def breadcrumb_node(items: list[tuple[str, str]]) -> dict:
    last = items[-1][0]
    return {
        "@type": "BreadcrumbList",
        "@id": f"{ORIGIN}{last}#breadcrumb",
        "itemListElement": [
            {
                "@type": "ListItem",
                "position": i + 1,
                "name": name,
                "item": ORIGIN + href if href.startswith("/") else href,
            }
            for i, (href, name) in enumerate(items)
        ],
    }


def faq_node(url: str, pairs: list[tuple[str, str, str]]) -> dict:
    return {
        "@type": "FAQPage",
        "@id": url + "#faq",
        "url": url,
        "mainEntity": [
            {
                "@type": "Question",
                "name": question,
                "acceptedAnswer": {"@type": "Answer", "text": answer},
            }
            for _, question, answer in pairs
        ],
    }


def nav_links(active: str) -> str:
    links = []
    for href, name in NAV:
        current = ' aria-current="page"' if href == active else ""
        links.append(f'<a href="{href}"{current}>{escape(name)}</a>')
    links.append(store_btn())
    return "".join(links)


def header(active: str) -> str:
    links = nav_links(active)
    return f"""<a class="skip" href="#main">Skip to content</a>
<header class="site-header"><div class="wrap bar">
  <a class="brand" href="/"><img src="/img/icon-64.png" width="28" height="28" alt=""><span>NodePager</span></a>
  <nav class="nav-desk" aria-label="Primary">{links}</nav>
  <div class="bar-end">
    {store_btn("Get the app", small=True)}
    <details class="menu">
      <summary>
        <span class="menu-face"><span class="menu-open">Menu</span><span class="menu-shut">Close</span></span>
      </summary>
      <nav aria-label="Mobile">{links}</nav>
    </details>
  </div>
</div></header>"""


def footer() -> str:
    cols = []
    for title, links in FOOT:
        items = "".join(f"<li>{a(href, name)}</li>" for href, name in links)
        cols.append(f'<div><p class="label">{escape(title)}</p><ul>{items}</ul></div>')
    return f"""<footer class="site-footer"><div class="wrap">
  <div class="foot-grid">{"".join(cols)}</div>
  <p class="legal">© 2026 Benson Hunt Technologies</p>
</div></footer>"""


def write_page(path: str, title: str, description: str, body: str, graph: list[dict], og_type: str = "website") -> None:
    url = ORIGIN + path
    payload = {"@context": "https://schema.org", "@graph": graph}
    html = f"""<!DOCTYPE html>
<html lang="en-CA">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{escape(title)}</title>
  <meta name="description" content="{escape(description)}">
  <link rel="canonical" href="{url}">
  <meta name="apple-itunes-app" content="app-id=6759883083">
  <meta property="og:type" content="{escape(og_type)}">
  <meta property="og:site_name" content="NodePager">
  <meta property="og:locale" content="en_CA">
  <meta property="og:title" content="{escape(title)}">
  <meta property="og:description" content="{escape(description)}">
  <meta property="og:url" content="{url}">
  <meta property="og:image" content="{ORIGIN}/img/og.png">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{escape(title)}">
  <meta name="twitter:description" content="{escape(description)}">
  <meta name="twitter:image" content="{ORIGIN}/img/og.png">
  <link rel="icon" href="/favicon.ico" sizes="any">
  <link rel="icon" type="image/png" sizes="32x32" href="/img/icon-32.png">
  <link rel="icon" type="image/png" sizes="192x192" href="/img/icon-192.png">
  <link rel="apple-touch-icon" href="/apple-touch-icon.png">
  <link rel="stylesheet" href="{CSS_HREF}">
  <script type="application/ld+json">
{dumps(payload)}
  </script>
</head>
<body>
{header(path)}
<main id="main">
{body}
</main>
{footer()}
</body>
</html>
"""
    if path == "/":
        dest = DIST / "index.html"
    elif path.endswith(".html"):
        dest = DIST / path.strip("/")
    else:
        dest = DIST / path.strip("/") / "index.html"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(html.replace("Wi-Fi", "Wi\u2011Fi"), encoding="utf-8")


def write_inner(
    path: str,
    name: str,
    title: str,
    description: str,
    body: str,
    extra: list[dict] | None = None,
    kind: str = "WebPage",
    og_type: str = "website",
    with_features: bool = False,
) -> None:
    url = ORIGIN + path
    graph: list[dict] = [
        org_node(),
        website_node(),
        app_compact(with_features),
        {
            "@type": kind,
            "@id": url + "#webpage",
            "url": url,
            "name": title,
            "description": description,
            "isPartOf": {"@id": f"{ORIGIN}/#website"},
            "about": {"@id": f"{ORIGIN}/#app"},
            "inLanguage": "en-CA",
        },
        breadcrumb_node([("/", "Home"), (path, name)]),
    ]
    if extra:
        graph.extend(extra)
    write_page(path, title, description, body, graph, og_type)


# FAQ pairs are the visible text and the schema text.
HOW_FAQ = [
    (
        "server",
        "Is there a main device or server?",
        "No. Every device is an equal peer. If one is switched off, the rest keep paging.",
    ),
    (
        "reach",
        "How far does Bluetooth reach?",
        "About 10 metres per hop, and a page can pass through up to 7 hops, so it can cross more space than one radio reaches.",
    ),
    (
        "isolation",
        "Why will a device not join on Wi-Fi?",
        "Some office and guest networks use client isolation, which stops devices from seeing each other. Move the devices to a network without it, or use Bluetooth mode.",
    ),
]
FEAT_FAQ = [
    (
        "sound",
        "Can each person have their own page sound?",
        "Yes. Each person can have their own sound, played on every device when they are paged. Each device also has a Silence switch.",
    ),
    (
        "two",
        "Can two people be paged to the same room?",
        "Yes. The room tile shows who is paged and how many, for example one name plus a count.",
    ),
    (
        "hide",
        "Can a front desk device page without showing up as a room?",
        "Yes. Hide that device's room and it can still send pages.",
    ),
    (
        "vibrate",
        "Does NodePager vibrate?",
        "No. It uses sound and a flashing screen only.",
    ),
]
SETUP_FAQ = [
    (
        "choose",
        "Should we choose Wi-Fi or Bluetooth?",
        "Choose Wi-Fi if your router has backup power and devices can see each other. Choose Bluetooth if paging must continue in a power cut or Wi-Fi is unreliable. You choose when the office is created.",
    ),
    (
        "awake",
        "How do we stop the iPads from sleeping?",
        "Set Auto-Lock to Never in Settings, Display and Brightness, and keep each device on a charger. Guided Access can lock a device to NodePager. The app must stay open to take part.",
    ),
    (
        "join-block",
        "Which network settings stop a device joining?",
        "Client isolation, sometimes called AP isolation or guest mode, blocks devices from seeing each other. Also check that Local Network and Bluetooth permissions are allowed for NodePager.",
    ),
]
EMERG_FAQ = [
    (
        "911",
        "Does NodePager call 911?",
        "No. Emergency alerts the devices in your office only. Call 911 yourself if you need emergency services.",
    ),
    (
        "monitored",
        "Is Emergency a monitored panic alarm?",
        "No. Nobody monitors it. It is an internal alert between your own devices.",
    ),
    (
        "closed",
        "What if a device is locked or the app is closed?",
        "The app must be open on a device for that device to alert. Keep devices awake, charged and on the board.",
    ),
    (
        "silence",
        "Can staff silence the alert?",
        "Yes. The alert screen has a Silence button and an I'm Responding button.",
    ),
]
DENTAL_FAQ = [
    (
        "need",
        "What does a dental office need to run NodePager?",
        "Plan on one device in each operatory, running iOS or iPadOS 26 or later. A front desk iPad or iPhone is optional.",
    ),
    (
        "hygienist",
        "Can a hygienist page a dentist without leaving the operatory?",
        "Yes. Choose the dentist on that operatory device. The flash stays in the dentist's colour until Arrived.",
    ),
    (
        "panel",
        "Does it replace a wall light panel?",
        "Yes for the visual room signal. Leave the old panel in place. NodePager does not connect to, repair, or service wall hardware. See Failed Comlite panels.",
    ),
    (
        "device",
        "Is NodePager a medical device?",
        "No. Staff use it to call a person to a room. It is paging software for iPad and iPhone.",
    ),
    (
        "what-paging",
        "What is a dental office paging system?",
        "It is how staff call a person to an operatory. NodePager does that with a flashing room tile on iPad and iPhone, with no wall panel required.",
    ),
    (
        "intercom",
        "Can NodePager replace a dental intercom?",
        "It replaces the visual room signal. It has no voice. Keep a phone or intercom if staff must talk.",
    ),
    (
        "internet",
        "Does it work if the internet goes down?",
        "Yes. Devices page each other over local Wi-Fi or Bluetooth. The internet is not used.",
    ),
    (
        "fee",
        "Is there a monthly fee?",
        "No. NodePager is free on the App Store, with no subscription and no per-device fee.",
    ),
]
MED_FAQ = [
    (
        "nurse",
        "Is NodePager a nurse call system?",
        "No. It is a staff paging board that shows who is needed in which room. It has no voice, is not a medical device and is not monitored.",
    ),
    (
        "floors",
        "Does it work across several floors?",
        "On Wi-Fi it works wherever devices share the network and can see each other. In Bluetooth mode a page can pass through up to 7 hops of about 10 metres each.",
    ),
    (
        "other-offices",
        "Do eye care, veterinary and physio offices use it?",
        "NodePager pages someone to a room, which any office with rooms does. We name no customers and publish no usage figures.",
    ),
    (
        "flags",
        "Can NodePager replace exam room door flags?",
        "It can show Ready, Paged, Occupied and Hold on every device. It does not hang a flag on the door.",
    ),
    (
        "buttons",
        "Does it replace call buttons in exam rooms?",
        "No. NodePager is not a patient call button and not a nurse call system. Staff page each other. Patients do not call from the room.",
    ),
    (
        "fee",
        "Is there a monthly fee?",
        "No. NodePager is free on the App Store, with no subscription and no per-device fee.",
    ),
]
SEC_FAQ = [
    (
        "neighbour",
        "Can someone on my Wi-Fi join my office?",
        "Not without the Join PIN and confirmation from a member. They can see that NodePager is running and the room names it announces.",
    ),
    (
        "patient",
        "Does NodePager collect patient or client information?",
        "No. It has no server to send it to and is not built to hold it. Staff names, rooms and pages stay on your devices.",
    ),
    (
        "compliance",
        "Is NodePager HIPAA, PHIPA, HIA or PIPEDA compliant?",
        COMPLIANCE,
    ),
]
PAGE_FAQ = [
    (
        "what",
        "What is NodePager?",
        "A free app that turns the iPads and iPhones in an office into one paging board. Each device is a room. Tap someone, then a room, and it flashes in their colour on every device until they tap Arrived.",
    ),
    (
        "cost",
        "How much does NodePager cost?",
        "Nothing. It is free on the App Store, with no subscription, no per-device fee and no account. You supply the iPads or iPhones.",
    ),
    (
        "devices",
        "Which devices does it run on?",
        "iPhone and iPad on iOS or iPadOS 26.0 or later. iPhone stays in portrait, including iPhone Duo. iPad works in portrait or landscape. It does not run on Mac, Windows, Android or the web.",
    ),
    (
        "internet",
        "Does NodePager need the internet?",
        "No. Devices page each other over your local Wi-Fi or by Bluetooth. An internet outage does not stop paging.",
    ),
    (
        "power",
        "Does it work in a power cut?",
        "In Bluetooth mode, yes, on device batteries. In Wi-Fi mode paging stops unless the router has backup power, for example a UPS.",
    ),
    (
        "awake",
        "Do the devices need to keep the app open?",
        "Yes. The app must stay open on each device to take part. Keep devices awake and charging.",
    ),
    (
        "colour",
        "Can each person have their own colour and sound?",
        "Yes. Ten light and dark presets sit beside a full colour wheel, and each person can have one of 20 tones. A name can be a display name such as Dr. Anh. The emergency screen stays red.",
    ),
    (
        "emergency",
        "What does Emergency do?",
        "Press and hold it and every joined device shows a red screen and alarm. It stays in your office and does not call 911.",
    ),
    (
        "join",
        "How do people join an office?",
        "A new device enters the 6-digit Join PIN and a member already in the office confirms it. Tries are limited.",
    ),
    (
        "admin",
        "What is the Admin PIN for?",
        "Renaming rooms, removing a device and resetting a device. Paging does not need it.",
    ),
    (
        "forgot",
        "What if we forget the Admin PIN?",
        "We cannot look it up, because there is no account. Reset that device from the app and set it up again, or email support@bensonhunt.com. Do not send patient or client information.",
    ),
    (
        "two",
        "Can two offices in one building use it?",
        "Yes. Each office has its own Join PIN and its own network, even on the same Wi-Fi.",
    ),
    (
        "location",
        "Why does iOS ask for Location?",
        "Only to read the name of the Wi-Fi network. NodePager never reads or stores where you are.",
    ),
    (
        "chat",
        "Is there chat, or does it run on Android, Windows, Mac or the web?",
        "No to all. You page someone to a room. There is no free-text chat and no other platform.",
    ),
]
ALT_FAQ = [
    (
        "kinds",
        "What kinds of office paging system are there?",
        "Wall light panels, software on Windows PCs, cloud apps for phones and tablets, and local apps that page device to device.",
    ),
    (
        "offline",
        "Which paging systems work without the internet?",
        "BlueNote, VisiCom and NodePager say they run without it. AltoSignal keeps signalling on the office network in an outage but is a cloud service with an account. Dental Signal says it works over an internet connection.",
    ),
    (
        "choose",
        "How do I choose?",
        "List what each room has: Windows PCs, tablets or neither. Then decide whether you need Android, several locations, chat or voice. NodePager suits offices that want iPads as the board and nothing to host.",
    ),
]
HW_FAQ = [
    (
        "models",
        "Which Comlite panels does this cover?",
        "The LCS4000 and LAS4000 plug-in units, and the built-in LCS4100 and LAS4100. Comlite stopped making these hardware panels in July 2011.",
    ),
    (
        "why",
        "Why do plug-in panels stop talking to each other?",
        "The 4000 models signal over the building's AC wiring. Comlite's manual names surge-protected power strips, 2-phase and 3-phase wiring, and line noise from ultrasonic cleaners and similar equipment.",
    ),
    (
        "repair",
        "Can I still get a Comlite panel repaired?",
        "Comlite's site lists software, not panels. Call Comlite at 1-800-426-5271 to ask whether repair is still offered. Benson Hunt does not repair Comlite hardware.",
    ),
    (
        "voice",
        "What replaces the LAS4000 voice button?",
        "Nothing in NodePager. It has no voice. Its Emergency button covers the priority alert inside the office.",
    ),
]
COM_FAQ = [
    (
        "alt",
        "Is NodePager an alternative to Comlite's software?",
        "For room paging on iPad and iPhone, yes. LAN4000 runs on Windows. NodePager is native on iPad and iPhone, free, and does not run on Windows.",
    ),
    (
        "licence",
        "How does Comlite license its software?",
        "Per Comlite's support page, the key is tied to each computer's MAC address. Uninstall on the old PC to free it, or call Comlite support if that PC has died.",
    ),
    (
        "stay",
        "When should an office stay with Comlite?",
        "If the rooms already use Windows PCs and you want to keep them, or you want Comlite's trial and phone support. NodePager will not run on Windows.",
    ),
    (
        "offline",
        "Do both keep working without the internet?",
        "NodePager does not use the internet. For Comlite's software, check its network requirements with Comlite.",
    ),
]
BN_FAQ = [
    (
        "cloud",
        "Do BlueNote and NodePager both work without the cloud?",
        "Yes. BlueNote says it is serverless and runs on the internal office network. NodePager has no server or account and pages device to device.",
    ),
    (
        "ipad",
        "Does BlueNote run on iPad?",
        "Its main software is Windows. BlueNote's Remote View lets a browser on the office network, including an iPad, view and control lights. It is not a native iPad app.",
    ),
    (
        "price",
        "What is the main difference in cost?",
        "BlueNote sells a one-time Core or Plus licence. NodePager is free, and you supply the devices.",
    ),
]
AS_FAQ = [
    (
        "down",
        "Does AltoSignal work when the internet is down?",
        "AltoSignal says devices on the same office network keep signalling each other. Changing buttons or channels waits for the connection. NodePager does not use the internet at all.",
    ),
    (
        "price",
        "What does AltoSignal cost?",
        "Its pricing page lists $25 a month for 5 devices, then a lower price per extra device, with a 30-day free trial. NodePager is free.",
    ),
    (
        "multi",
        "Which should a multi-location group choose?",
        "AltoSignal lists several locations on one account. NodePager is one office per Join PIN and has no sync between sites.",
    ),
]

SETUP_STEPS = [
    (
        "Create the office",
        "On the first device, create the office and choose Wi-Fi or Bluetooth.",
    ),
    (
        "Add people",
        "Give each person a name or display name, a colour and, if you want, a page sound.",
    ),
    (
        "Join the other devices",
        "Enter the 6-digit Join PIN. A member already in the office confirms each device.",
    ),
    (
        "Send a test page",
        "Tap a person, then a room, and confirm the tile flashes on every device until they tap Arrived.",
    ),
]


def home_body() -> str:
    lead = (
        "NodePager is a free office paging app for iPad and iPhone. Put a device in each room, "
        "tap someone, then tap a room, and that room flashes in their colour on every screen until they tap Arrived. "
        "Devices connect over your Wi-Fi or Bluetooth, so there is no server, no account and no internet needed."
    )
    hero_block = f"""<section class="band hero"><div class="wrap hero-grid">
  <div class="copy">
    <p class="eyebrow label"><span class="mini" aria-hidden="true"><i></i><i></i><i></i><i></i></span>Paging for iPad and iPhone</p>
    <h1>Office paging on the iPads you already have</h1>
    <p class="lead">{escape(lead)}</p>
    <div class="cta">{store_btn()}{a("/how-it-works/", "How it works", "textlink")}</div>
  </div>
  {shot("ipad-board", "NodePager board on iPad with six rooms and six staff, demo office.", eager=True)}
</div>
<div class="wrap">
  <p class="label block">Room states</p>
  {legend()}
</div>
</section>"""
    how = section(
        "How a page works",
        "<p>Pick a person, then tap a room. The tile flashes in their colour until you tap Arrived.</p>"
        f"{demo()}"
        "<p class=\"note\">A demo. Every device shows the same board.</p>",
        "how",
    )
    fails = section(
        "When the internet or power fails",
        f"""<div class="cards cols-2">
  <article class="card">{visual(img("internet-down.svg", "A cloud with a line through it, and devices below it still linked.", 800, 460))}<h3>Internet down</h3><p>Paging continues. The internet is not used.</p></article>
  <article class="card">{visual(img("power-cut.svg", "A grey router with the power mark off, and devices below it still linked.", 800, 430))}<h3>Power cut</h3><p>Bluetooth keeps paging on battery. Wi-Fi needs the router powered.</p></article>
</div>
<p>{a("/how-it-works/", "How it works")}</p>""",
        "fails",
    )
    emergency = section(
        "Emergency stays in the office",
        f"""<div class="emergency-panel">
  <div><div class="emark" aria-hidden="true"><i></i></div>
  {img("emergency-local.svg", "Red room tiles inside a grey outline, with no line leaving the set.", 640, 500)}</div>
  <div>
    <p>Hold the button and every joined device shows a red screen and alarm. It stays in the office and does not call 911.</p>
    <p>{a("/emergency-alert/", "Emergency alert")}</p>
  </div>
</div>""",
        "emergency",
    )
    sound = section(
        "Loud or quiet",
        f"""<div class="pair">
  <figure><span class="mini-tile">Tone</span><figcaption>One sound for each person. 20 tones.</figcaption></figure>
  <figure><span class="mini-tile">Silence</span><figcaption>Each device can silence pages. The tile still flashes.</figcaption></figure>
</div>
<p>{a("/features/", "Features")}</p>""",
        "sound",
    )
    free = section(
        "Free, with nothing to sign up for",
        """<div class="facts">
  <div><strong>Free</strong><span>No subscription</span></div>
  <div><strong>No account</strong><span>Nothing to sign up for</span></div>
  <div><strong>No server</strong><span>Devices talk to each other</span></div>
  <div><strong>No internet</strong><span>Wi-Fi or Bluetooth</span></div>
</div>""",
        "free",
    )
    nxt = section(
        "Where to next",
        f"""<div class="cards fit">
  <a class="card" href="/dental-office-paging/">{icon("icon-tooth.svg")}<h3>Dental office</h3></a>
  <a class="card" href="/medical-office-paging/">{icon("icon-clinic.svg")}<h3>Medical office</h3></a>
  <a class="card" href="/scenarios/">{icon("icon-scenarios.svg")}<h3>Scenarios</h3></a>
  <a class="card" href="/setup/">{icon("icon-join.svg")}<h3>Setup</h3></a>
  <a class="card" href="/alternatives/">{icon("icon-compare.svg")}<h3>Compare</h3></a>
</div>""",
        "next",
    )
    questions = section(
        "Five questions",
        """<p>Short answers on the FAQ.</p>
<ul class="rows">
  <li><a href="/faq/#what">What is NodePager?</a></li>
  <li><a href="/faq/#cost">How much does it cost?</a></li>
  <li><a href="/faq/#devices">Which devices does it need?</a></li>
  <li><a href="/faq/#internet">Does it need the internet?</a></li>
  <li><a href="https://apps.apple.com/ca/app/nodepager/id6759883083" rel="noopener noreferrer">Where do I get it?</a></li>
</ul>""",
        "questions",
    )
    return hero_block + how + fails + emergency + sound + free + nxt + questions + end()


def how_body() -> str:
    trail = crumbs([("/", "Home"), ("/how-it-works/", "How it works")])
    lead = (
        "NodePager devices page each other directly. In Wi-Fi mode they talk over your office network, "
        "so the router must stay powered. In Bluetooth mode they relay from device to device, about 10 metres "
        "per hop and up to 7 hops, with no router. The internet is not used in either mode."
    )
    head = hero(
        "How NodePager works with no server and no internet",
        lead,
        "/setup/",
        "Setup",
        trail,
        aside=shot(
            "iphone-paging",
            "NodePager on iPhone while a staff member is being paged, demo office.",
            fold=True,
        ),
    )
    short = section(
        "The short version",
        fig(
            "page-steps.svg",
            "Four steps shown as shapes: a person, an empty room tile, a flashing teal tile, and a solid teal tile.",
            1600,
            320,
        )
        + faq_html(HOW_FAQ[:1])
        + f"<p>The app must stay open. {a('/setup/', 'Setup')} covers Auto-Lock.</p>",
        "short",
    )
    modes = section(
        "Wi-Fi or Bluetooth",
        f"""<div class="cards cols-2">
  <article class="card"><p class="label">Wi-Fi</p><div class="mode-frame">{img("wifi-mode.svg", "Phones and tablets linked to a router in the centre.", 800, 480)}</div><p>Devices talk over the office network. The router must stay powered.</p></article>
  <article class="card"><p class="label">Bluetooth</p><div class="mode-frame">{img("bluetooth-mode.svg", "Phones and tablets linked in a chain, with no router.", 800, 200)}</div><p>Devices relay about 10 metres per hop, up to 7 hops. No router.</p></article>
</div>
{faq_html(HOW_FAQ[1:2])}""",
        "modes",
    )
    keep = section(
        "What keeps paging when something fails",
        table(
            "Outage",
            ["Situation", "Wi-Fi", "Bluetooth"],
            [
                ["Internet down", yn(True), yn(True)],
                ["Router off", yn(False), yn(True)],
                ["One device off", yn(True), yn(True)],
                ["App closed", yn(False), yn(False)],
            ],
        )
        + "<p class=\"note\">Yes means paging continues. The app has to be open either way.</p>",
        "keep",
    )
    pins = section(
        "Joining and the two PINs",
        fig(
            "join-pin.svg",
            "A new device, six dots for a PIN, a check, and a device already in the office.",
            800,
            500,
        )
        + "<p>A 6-digit Join PIN, with limited tries, and a member confirms the new device. A separate Admin PIN is for rename, remove and reset.</p>"
        + faq_html(HOW_FAQ[2:]),
        "pins",
    )
    offices = section(
        "Two offices in one building",
        """<div class="split-2">
  <div class="panel"><p class="label">Office A</p><p>Its own Join PIN and its own network.</p></div>
  <div class="panel"><p class="label">Office B</p><p>A different PIN, even on the same Wi-Fi name.</p></div>
</div>""",
        "offices",
    )
    will_not = section(
        "What it will not do",
        f"<p>No chat or voice. No Android, Windows, Mac or web. Not a medical device. Emergency does not call 911. Sound, Hold and timers are on {a('/features/', 'features')}.</p>",
        "limits",
    )
    tech = section(
        "Technical detail",
        """<details class="fold"><summary>Wi-Fi, Bluetooth and keys</summary>
<div class="fold-body tech">
<p>Wi-Fi mode uses Bonjour service _nodepager._tcp on the office LAN. Joins are member-authenticated. Page content is not part of that announcement. Room names are.</p>
<p>Bluetooth frames and join secrets are encrypted with ChaChaPoly. Secrets stay in the iOS Keychain.</p>
</div></details>""",
        "tech",
    )
    return head + short + modes + keep + pins + offices + will_not + tech + end()


def features_body() -> str:
    trail = crumbs([("/", "Home"), ("/features/", "Features")])
    lead = (
        "NodePager gives each person a name and a colour, each device a room, and each page a flashing tile "
        "with a wait timer. You can give people their own sound, hold or time a room, hide a desk device from "
        "the board, and press and hold Emergency. It is free and runs on iPad and iPhone."
    )
    head = hero(
        "What NodePager does in a room",
        lead,
        "/how-it-works/",
        "How it works",
        trail,
        aside=shot(
            "ipad-paging",
            "NodePager on iPad while paging a staff member, with the prompt to tap a room, demo office.",
            fold=True,
        ),
    )
    people = section(
        "People, names and colours",
        "<p>A display name such as Dr. Anh is optional. Staff colours include ten light and dark presets and a full colour wheel. The emergency screen stays red. Sample presets:</p>"
        + chips(),
        "people",
    )
    rooms = section(
        "Rooms and what they show",
        "<p>Ready is a plain tile. Paged flashes. "
        + f"{escape(SOLID)} is solid in that person's colour. Hold is an orange tint. Finished clears the room. Arrived is the button staff tap.</p>"
        + legend(),
        "rooms",
    )
    sound = section(
        "Sound, loud or quiet",
        "<p>Each person can have one of 20 bundled tones, synced across devices. Each device has a Silence switch.</p>" + faq_html(FEAT_FAQ[:1]),
        "sound",
    )
    timers = section(
        "Timers and Hold",
        """<p>Hold is an orange tint with a raised hand. A room timer counts down on the tile. Timer Done is its own state.</p>
<div class="state-row"><span class="swatch hold">Hold</span><span class="swatch timer">Timer</span><span class="swatch done">Timer Done</span></div>""",
        "timers",
    )
    several = section(
        "Several people, one room",
        "<p>Their colours take turns on the tile.</p>" + faq_html(FEAT_FAQ[1:2]),
        "several",
    )
    hide = section(
        "Hide a room",
        "<p>A desk device can leave the board and still send pages.</p>" + faq_html(FEAT_FAQ[2:3]),
        "hide",
    )
    emergency = section(
        "Emergency",
        f"<p>Press and hold. Every joined device shows a red screen. iPad uses a larger EMERGENCY button. It does not call 911. {a('/emergency-alert/', 'Emergency alert')}</p>",
        "emergency",
    )
    missing = section(
        "What is not included",
        "<p>No chat, no voice, and no Mac, Windows, Android or web. Not a medical device.</p>" + faq_html(FEAT_FAQ[3:]),
        "missing",
    )
    return head + people + rooms + sound + timers + several + hide + emergency + missing + end()


def scenarios_body() -> str:
    trail = crumbs([("/", "Home"), ("/scenarios/", "Scenarios")])
    lead = (
        "These are illustrative examples, not customer stories. In each one someone taps a person and a room, "
        "the room flashes in that person's colour on every device, and the person taps Arrived. "
        "The six cover a busy room, a dropped internet line, a power cut, an Emergency, a quiet room and a new hire joining."
    )
    head = hero(
        "Six moments NodePager is made for",
        lead,
        "/how-it-works/",
        "How it works",
        trail,
        aside=board_aside(),
    )
    stories = [
        (
            "A busy room needs Ann",
            "busy",
            img(
                "page-steps.svg",
                "Four steps shown as shapes: a person, an empty room tile, a flashing teal tile, and a solid teal tile.",
                1600,
                320,
                fold=True,
            ),
            "Someone in Room 3 taps Ann, then the room. Her colour flashes on every device until she taps Arrived and the room is Occupied.",
        ),
        (
            "The internet goes down at 9:10",
            "net",
            img("internet-down.svg", "A crossed cloud above devices that stay linked.", 800, 460, fold=True),
            "The office line drops. Paging carries on, because the devices never used the internet.",
        ),
        (
            "The power goes out",
            "power",
            img("power-cut.svg", "A grey router above devices that stay linked.", 800, 430),
            "In Bluetooth mode the devices keep paging on battery. Wi-Fi mode needs the router powered, for example on a UPS.",
        ),
        (
            "Someone holds Emergency",
            "emerg",
            icon("icon-emergency.svg"),
            "Every joined screen turns red and an alarm sounds. A colleague taps I'm Responding. Nobody outside the office is called.",
        ),
        (
            "A quiet consult room",
            "quiet",
            icon("icon-mute.svg"),
            "That device is set to Silence, so it shows the flash and plays no tone. The desk device still plays the person's sound.",
        ),
        (
            "A new hire joins",
            "hire",
            img("join-pin.svg", "A new device, six PIN dots, a check, and a member device.", 800, 220),
            "She enters the 6-digit Join PIN. A device already in the office confirms her.",
        ),
    ]
    cards = []
    for title, _anchor, picture, text in stories:
        cards.append(
            f'<article class="card"><h2>{escape(title)}</h2>{visual(picture)}<p>{escape(text)}</p></article>'
        )
    blocks = [
        head,
        '<section class="band"><div class="wrap"><div class="cards cols-2">'
        + "".join(cards)
        + "</div></div></section>",
    ]
    blocks.append(
        section(
            "Try it in your office",
            f"<p>Install NodePager and send one test page. {a('/setup/', 'Setup')} walks through it. Offices with operatories can read {a('/dental-office-paging/', 'dental paging')}. Clinics can read {a('/medical-office-paging/', 'medical paging')}.</p>",
            "try",
        )
    )
    blocks.append(end())
    return "".join(blocks)


def setup_body() -> str:
    trail = crumbs([("/", "Home"), ("/setup/", "Setup")])
    lead = (
        "Install NodePager free on each iPad or iPhone running iOS or iPadOS 26 or later. On the first device, "
        "create the office and choose Wi-Fi or Bluetooth. Name the device and add people, then join the other "
        "devices with the Join PIN and have a member confirm each one. Keep the app open on every device."
    )
    head = hero(
        "Set up NodePager in four steps",
        lead,
        "/how-it-works/",
        "How it works",
        trail,
        aside=shot(
            "iphone-board",
            "NodePager board on iPhone with rooms and staff, demo office.",
            fold=True,
        ),
    )
    before = section(
        "Before you start",
        "<p>iPhone stays in portrait, including iPhone Duo: a scrolling board on the outer screen and a fitted board when unfolded. iPad works in portrait or landscape. You need one device per room, on iOS or iPadOS 26 or later. The office supplies the devices.</p>"
        + faq_html(SETUP_FAQ[:1]),
        "before",
    )
    steps = []
    anchors = ["step1", "step2", "step3", "step4"]
    titles = [
        "Step 1: create the office",
        "Step 2: add people",
        "Step 3: join the other devices",
        "Step 4: send a test page",
    ]
    for (name, text), title, anchor in zip(SETUP_STEPS, titles, anchors):
        extra = ""
        if anchor == "step3":
            extra = fig(
                "join-pin.svg",
                "A new device, six dots for a PIN, a check, and a device already in the office.",
                800,
                220,
            )
        if anchor == "step4":
            extra = fig(
                "page-steps.svg",
                "Four steps shown as shapes: a person, an empty room tile, a flashing teal tile, and a solid teal tile.",
                1600,
                320,
            )
        steps.append(section(title, extra + f"<p>{escape(text)}</p>", anchor))
    awake = section(
        "Keep devices awake",
        "<p>A locked or closed device may not alert. Keep each one charging, with the app open.</p>" + faq_html(SETUP_FAQ[1:2]),
        "awake",
    )
    stuck = section(
        "If a device will not join",
        "<p>Guest Wi-Fi often uses client isolation, which blocks devices from seeing each other. Use a network without it, or switch the office to Bluetooth.</p>"
        + faq_html(SETUP_FAQ[2:])
        + f"<p>Still stuck? {a('/support/', 'Support')} and the {a('/faq/', 'FAQ')}.</p>",
        "stuck",
    )
    return head + before + "".join(steps) + awake + stuck + end()


def emergency_body() -> str:
    trail = crumbs([("/", "Home"), ("/emergency-alert/", "Emergency alert")])
    lead = (
        "Press and hold Emergency in NodePager and every joined iPad and iPhone shows a red screen and sounds an alarm. "
        "It reaches the devices in your office only. It does not call 911, contact a monitoring service or alert anyone outside, "
        "and the app must be open on a device for that device to alert."
    )
    head = hero(
        "An emergency alert that stays inside your office",
        lead,
        "/setup/",
        "Setup",
        trail,
        aside=shot(
            "iphone-emergency",
            "NodePager emergency alert on iPhone, a red screen that says you sent this alert, demo office.",
            fold=True,
        ),
    )
    happens = section(
        "What happens when someone holds Emergency",
        "<p>Hold the button for a full-screen red alarm on every joined device. The alarm is separate from page sounds.</p>"
        + faq_html(EMERG_FAQ[:1]),
        "happens",
    )
    respond = section(
        "Responding and silencing",
        "<p>The alert screen has I'm Responding and Silence.</p>" + faq_html(EMERG_FAQ[3:]),
        "respond",
    )
    will_not = section(
        "What it does not do",
        "<p>It does not call 911 or a monitoring service. NodePager is not a medical device.</p>" + faq_html(EMERG_FAQ[1:2]),
        "limits",
    )
    day = section(
        "Make it work on the day",
        "<p>The app must be open, the device awake, and the battery charged. A locked device may not alert.</p>"
        + faq_html(EMERG_FAQ[2:3]),
        "day",
    )
    plan = section(
        "Where it fits in your emergency plan",
        f"<p>Use it to call colleagues inside the office. Phone 911 yourself when you need emergency services. {a('/how-it-works/', 'How it works')} covers the network. {a('/features/', 'Features')} covers the button.</p>",
        "plan",
    )
    return head + happens + respond + will_not + day + plan + end()


def dental_body() -> str:
    trail = crumbs([("/", "Home"), ("/dental-office-paging/", "Dental office paging")])
    lead = (
        "NodePager replaces wall light panels and calling down the hall with a paging board on iPads and iPhones. "
        "Staff tap a person and a room, and the room flashes in their colour on every device. It is free, needs no "
        "server, account or internet, and is not built to hold patient information."
    )
    head = hero(
        "A dental office paging system on the iPads you already own",
        lead,
        "/setup/",
        "Setup",
        trail,
        aside=shot(
            "ipad-board",
            "NodePager board on iPad with six rooms and six staff, demo office.",
            fold=True,
        ),
    )
    day = section(
        "A day in the operatory",
        "<p>A hygienist taps the dentist, then the room. The tile flashes in the dentist's colour on every device until they tap Arrived.</p>"
        + faq_html(DENTAL_FAQ[1:2]),
        "day",
    )
    desk = section(
        "Reception to operatory",
        "<p>Hide the front desk room and that device can still page. It does not have to appear as a room on the board.</p>",
        "desk",
    )
    panels = section(
        "Replacing old wall light panels",
        f"<p>NodePager replaces the room signal, not the wiring. It does not connect to or repair old panels. {a('/replace-comlite-hardware/', 'Failed Comlite panels')}</p>"
        + faq_html(DENTAL_FAQ[2:3]),
        "panels",
    )
    comms = section(
        "Dental office communication, intercom and light systems",
        "<p>Offices search for a dental office communication system, a dental office intercom system, a dental office call system, or a dental office communication light system. NodePager is the visual room signal: a flashing tile, with no voice. Keep a phone or intercom if staff must talk.</p>",
        "comms",
    )
    team = section(
        "Colours and sounds for a team",
        "<p>Each person gets a colour and can get one of 20 tones. A device set to Silence still shows the flash.</p>",
        "team",
    )
    needs = section(
        "What a dental office needs",
        "<p>One iPad or iPhone per room, on iOS or iPadOS 26 or later, plus the front desk if you want it. The app is free. It is not a medical device and it is not built to hold patient information.</p>"
        + faq_html(DENTAL_FAQ[:1] + DENTAL_FAQ[3:4]),
        "needs",
    )
    faq = section(
        "Dental office paging FAQ",
        faq_html(DENTAL_FAQ[4:]),
        "faq",
    )
    compare = section(
        "Compare other systems",
        f"<p>Windows rooms may fit {a('/comlite-alternative/', 'Comlite')}, {a('/bluenote-alternative/', 'BlueNote')} or {a('/venga-alternative/', 'Venga')} better. Browser or older iPad rooms may fit {a('/dental-signal-alternative/', 'Dental Signal')}. Wall mount units fit {a('/visicom-alternative/', 'VisiCom')}. See {a('/dental-office-paging-cost/', 'what a paging system costs')}, {a('/alternatives/', 'compare systems')} and {a('/scenarios/', 'scenarios')}.</p>",
        "compare",
    )
    return head + day + desk + panels + comms + team + needs + faq + compare + end()


def medical_body() -> str:
    trail = crumbs([("/", "Home"), ("/medical-office-paging/", "Medical office paging")])
    lead = (
        f"NodePager lets clinic staff page each other from any iPad or iPhone. Tap a person and an exam room, "
        "and that room flashes in their colour on every device until they tap Arrived. It is free, works over "
        "Wi-Fi or Bluetooth, and needs no server, account or internet."
    )
    head = hero(
        "A medical office paging system with no server to look after",
        lead,
        "/setup/",
        "Setup",
        trail,
        aside=shot(
            "iphone-board",
            "NodePager board on iPhone with rooms and staff, demo office.",
            fold=True,
        ),
    )
    desk = section(
        "Front desk to exam room",
        "<p>Tap a person, then the exam room. The tile flashes until they tap Arrived. Hide the desk device if it should not be a room.</p>",
        "desk",
    )
    colours = section(
        "Colours, rooms and wait timers",
        "<p>Each person has a colour. A page shows a wait timer. Hold, a room timer and Timer Done are separate states on the tile.</p>",
        "colours",
    )
    status = section(
        "Doctor office paging, call lights and exam room status",
        f"<p>A medical office paging system, a doctor office paging system, medical office call lights, or an exam room status light system all point at the same job: show who is needed where. NodePager uses Ready, Paged flashing with a wait timer, Occupied solid, and Hold. Clinics that still use hallway flags can compare {a('/exam-room-door-flags/', 'exam room door flags')}.</p>",
        "status",
    )
    replace = section(
        "Replacing an outdated medical office communication system",
        "<p>If the clinic still relies on hallway calls or an aging light board, an iPad or iPhone in each room can carry the same staff signal. NodePager does not connect to old hardware and has no voice.</p>",
        "replace",
    )
    fails = section(
        "When the internet or power fails",
        f"<p>The internet is not used. Bluetooth keeps paging on battery in a power cut. Wi-Fi needs the router powered. {a('/how-it-works/', 'How it works')}</p>"
        + faq_html(MED_FAQ[1:2]),
        "fails",
    )
    is_not = section(
        "What it is not",
        "<p>It is not a nurse call system, it has no voice, and it is not monitored. It is not a medical device.</p>"
        + faq_html(MED_FAQ[:1] + MED_FAQ[3:5]),
        "isnot",
    )
    other = section(
        "Other kinds of office",
        f"<p>Any office with rooms can page someone to a room. See {a('/optometry-office-paging/', 'optometry office paging')} and {a('/veterinary-clinic-paging/', 'veterinary clinic paging')}. We name no customers and publish no usage figures.</p>"
        + faq_html(MED_FAQ[2:3] + MED_FAQ[5:]),
        "other",
    )
    compare = section(
        "Compare other systems",
        f"<p>See {a('/dental-office-paging-cost/', 'what a paging system costs')} and {a('/alternatives/', 'compare systems')}. For the in-office alarm, see {a('/emergency-alert/', 'emergency alert')}.</p>",
        "compare",
    )
    return head + desk + colours + status + replace + fails + is_not + other + compare + end()


def main() -> None:
    import build_rest

    build_rest.main()


if __name__ == "__main__":
    main()
