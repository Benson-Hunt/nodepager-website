#!/usr/bin/env python3
"""Generate the NodePager static site into dist/."""

from __future__ import annotations

import json
import os
import re
from html import escape
from pathlib import Path

from PIL import Image

ROOT = Path("/workspace")
DIST = ROOT / "dist"
UPLOADS = Path("/home/ubuntu/.cursor/projects/workspace/uploads")
ORIGIN = "https://nodepager.com"
APP = "https://apps.apple.com/ca/app/nodepager/id6759883083"
BH = "https://bensonhunt.com/"
ORG = "https://bensonhunt.com/#bh-organization"
DEV = "https://apps.apple.com/developer/benson-hunt-technologies/id6779004906"

NAV = [
    ("/how-it-works/", "How it works"),
    ("/security/", "Security"),
    ("/faq/", "FAQ"),
    ("/support/", "Support"),
]

FOOT = NAV + [
    ("/privacy/", "Privacy"),
    ("/replace-comlite-hardware/", "Failed Comlite panels"),
    ("/comlite-alternative/", "Comlite alternative"),
]

LINK_RE = re.compile(r"`([^`]+)`|\[([^\]]+)\]\(([^)]+)\)")


def render_inline(text: str) -> str:
    out: list[str] = []
    pos = 0
    for match in LINK_RE.finditer(text):
        out.append(escape(text[pos : match.start()]))
        code, label, url = match.group(1), match.group(2), match.group(3)
        if code is not None:
            out.append(f"<code>{escape(code)}</code>")
        else:
            rel = ""
            if url.startswith("http"):
                rel = ' rel="noopener noreferrer"'
            out.append(f'<a href="{escape(url, quote=True)}"{rel}>{escape(label)}</a>')
        pos = match.end()
    out.append(escape(text[pos:]))
    return "".join(out)


def plain_inline(text: str) -> str:
    text = re.sub(r"`([^`]+)`", r"\1", text)
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    return text


def org_node() -> dict:
    return {
        "@type": "Organization",
        "@id": ORG,
        "name": "Benson Hunt Technologies",
        "legalName": "1912340 Alberta Inc.",
        "url": BH,
        "email": "support@bensonhunt.com",
        "logo": {"@type": "ImageObject", "url": f"{ORIGIN}/img/icon-512.png"},
        "sameAs": [DEV],
        "contactPoint": {
            "@type": "ContactPoint",
            "contactType": "customer support",
            "email": "support@bensonhunt.com",
            "url": f"{ORIGIN}/support/",
        },
    }


def app_node() -> dict:
    return {
        "@type": "SoftwareApplication",
        "@id": f"{ORIGIN}/#app",
        "name": "NodePager",
        "alternateName": ["Node Pager"],
        "applicationCategory": "UtilitiesApplication",
        "operatingSystem": "iOS 26.0, iPadOS 26.0",
        "softwareRequirements": "iOS 26.0 or iPadOS 26.0 or later",
        "description": "Office paging app for iPad and iPhone. Visual and audio alerts over a local Wi-Fi or Bluetooth mesh. No server, no cloud, no account.",
        "downloadUrl": APP,
        "installUrl": APP,
        "isAccessibleForFree": True,
        "offers": {
            "@type": "Offer",
            "price": "0",
            "priceCurrency": "CAD",
            "url": APP,
        },
        "featureList": [
            "Visual and audio room paging, with 20 pager tones",
            "Peer-to-peer mesh over local Wi-Fi (Bonjour) or Bluetooth",
            "No server, no cloud, and no account",
            "Join PIN and Admin PIN",
            "Hide a room so a desk device can page without being listed",
            "In-office emergency alert with a fixed alarm",
        ],
        "screenshot": [
            f"{ORIGIN}/img/screen-paged.jpg",
            f"{ORIGIN}/img/screen-emergency.jpg",
        ],
        "image": f"{ORIGIN}/img/og.png",
        "publisher": {"@id": ORG},
        "creator": {"@id": ORG},
        "inLanguage": "en-CA",
    }


def crumbs_html(items: list[tuple[str, str]]) -> str:
    parts = ['<nav class="crumbs" aria-label="Breadcrumb"><ol>']
    for i, (href, name) in enumerate(items):
        if i == len(items) - 1:
            parts.append(f'<li><span aria-current="page">{escape(name)}</span></li>')
        else:
            parts.append(f'<li><a href="{escape(href)}">{escape(name)}</a></li>')
    parts.append("</ol></nav>")
    return "".join(parts)


def breadcrumb_node(items: list[tuple[str, str]]) -> dict:
    return {
        "@type": "BreadcrumbList",
        "@id": (ORIGIN + items[-1][0] if items[-1][0].startswith("/") else items[-1][0]) + "#breadcrumb",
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
                "name": q,
                "acceptedAnswer": {"@type": "Answer", "text": plain_inline(a)},
            }
            for _, q, a in pairs
        ],
    }


def faq_html(pairs: list[tuple[str, str, str]], level: int = 2) -> str:
    tag = "h2" if level == 2 else "h3"
    blocks = []
    for slug, question, answer in pairs:
        blocks.append(f'<{tag} id="{escape(slug)}">{escape(question)}</{tag}>')
        blocks.append(f"<p>{render_inline(answer)}</p>")
    return "\n".join(blocks)


def header(active: str) -> str:
    links = []
    for href, name in NAV:
        current = ' aria-current="page"' if href == active else ""
        links.append(f'<a href="{href}"{current}>{escape(name)}</a>')
    links.append(f'<a class="cta" href="{APP}" rel="noopener noreferrer">Free on the App Store</a>')
    return f"""<a class="skip" href="#main">Skip to content</a>
<header class="site-header">
  <div class="wrap mast">
    <a class="brand" href="/">
      <img src="/img/icon-64.png" width="28" height="28" alt="">
      <span>NodePager</span>
    </a>
    <a class="nav-store" href="{APP}" rel="noopener noreferrer">App Store</a>
    <nav class="nav" aria-label="Primary">
      {''.join(links)}
    </nav>
  </div>
</header>"""


def footer() -> str:
    links = []
    for href, name in FOOT:
        links.append(f'<a href="{href}">{escape(name)}</a>')
    links.append(f'<a href="{APP}" rel="noopener noreferrer">App Store</a>')
    return f"""<footer class="site-footer">
  <div class="wrap">
    <nav class="foot-nav" aria-label="Footer">
      {''.join(links)}
    </nav>
    <p class="built">Built by <a href="{BH}" rel="noopener noreferrer">Benson Hunt Technologies</a></p>
    <p class="legal">© 2026 Benson Hunt Technologies (1912340 Alberta Inc.)</p>
  </div>
</footer>"""


def dumps(obj: object) -> str:
    raw = json.dumps(obj, ensure_ascii=False, indent=2)
    return raw.replace("<", "\\u003c").replace(">", "\\u003e")


def tag_comparison_cells(body: str) -> str:
    def repl_table(match: re.Match[str]) -> str:
        table = match.group(0)
        thead = re.search(r"<thead>.*?</thead>", table, flags=re.S)
        heads = re.findall(r"<th[^>]*>(.*?)</th>", thead.group(0) if thead else "", flags=re.S)
        labels = [re.sub(r"<[^>]+>", "", head).strip() for head in heads]
        labels = [label for label in labels if label]
        if not labels:
            return table
        index = {"n": 0}

        def repl_td(td: re.Match[str]) -> str:
            label = labels[index["n"] % len(labels)]
            index["n"] += 1
            return f'<td data-col="{escape(label)}">'

        return re.sub(r"<td>", repl_td, table)

    return re.sub(r'<table class="(?:cmp|cost|vendors)">.*?</table>', repl_table, body, flags=re.S)


def write_page(
    path: str,
    title: str,
    description: str,
    body: str,
    graph: list[dict],
    og_type: str = "website",
    extra_head: str = "",
) -> None:
    url = ORIGIN + path
    canonical = url
    payload = {"@context": "https://schema.org", "@graph": graph}
    body = tag_comparison_cells(body)
    html = f"""<!DOCTYPE html>
<html lang="en-CA">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{escape(title)}</title>
  <meta name="description" content="{escape(description)}">
  <link rel="canonical" href="{canonical}">
  <meta name="apple-itunes-app" content="app-id=6759883083">
  <meta property="og:type" content="{escape(og_type)}">
  <meta property="og:site_name" content="NodePager">
  <meta property="og:locale" content="en_CA">
  <meta property="og:title" content="{escape(title)}">
  <meta property="og:description" content="{escape(description)}">
  <meta property="og:url" content="{canonical}">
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
  <link rel="stylesheet" href="/css/site.css">
  {extra_head}
  <script type="application/ld+json">
{dumps(payload)}
  </script>
</head>
<body>
{header(path)}
<main id="main" class="wrap">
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
    dest.write_text(html, encoding="utf-8")


def shot(stem: str, width: int, height: int, alt: str, caption: str, eager: bool = False) -> str:
    priority = ' fetchpriority="high"' if eager else ""
    return f"""<figure class="shot">
  <div class="bezel">
    <picture>
      <source srcset="/img/{stem}.webp" type="image/webp">
      <img src="/img/{stem}.jpg" width="{width}" height="{height}" alt="{escape(alt)}"{priority}>
    </picture>
  </div>
  <figcaption>{render_inline(caption)}</figcaption>
</figure>"""


def block(num: str, title: str, body: str, anchor: str = "") -> str:
    hid = f' id="{escape(anchor)}"' if anchor else ""
    label = f'<p class="idx">{escape(num)}</p>' if num else ""
    return f"""<section class="block">
  <div class="rail">
    {label}
    <h2{hid}>{title}</h2>
  </div>
  <div class="block-body">
{body}
  </div>
</section>
"""


MESH = """<figure class="diagram">
<pre tabindex="0"><code>+--------+    +--------+
| room A |----| room B |
+--------+    +--------+
    |             |
+--------+    +--------+
| room C |----| room D |
+--------+    +--------+

Wi-Fi      Bonjour _nodepager._tcp
Bluetooth  each device relays
master     none
cloud      none</code></pre>
<figcaption>Equal peers on Wi-Fi or Bluetooth. No master device and no cloud relay.</figcaption>
</figure>"""

PRIVACY_LINE = (
    "NodePager does not collect, store, or send patient or client information. "
    "We do not make HIPAA, PHIPA, HIA, or PIPEDA compliance or certification claims."
)

CRYPTO_LINE = (
    "Bluetooth mesh frames and join/member secrets are encrypted with ChaChaPoly (CryptoKit). "
    "Secrets are stored in the iOS Keychain. Wi-Fi connections are member-authenticated with "
    "Join PIN and Admin PIN isolation. All traffic stays on the local office network, with no cloud."
)


FAQ: list[tuple[str, str, str]] = [
    (
        "what-is-nodepager",
        "What is NodePager?",
        "NodePager is a free office paging app for iPad and iPhone from Benson Hunt Technologies. Each device is a room. Tap someone's circle, then a room. The room flashes in their colour, and a pager tone can play, until they tap Arrived. Devices talk over local Wi-Fi or Bluetooth, with no server, no cloud, and no account.",
    ),
    (
        "does-nodepager-need-the-internet",
        "Does NodePager need the internet?",
        "No. The office picks Wi-Fi or Bluetooth at setup. Wi-Fi uses Bonjour (`_nodepager._tcp`) and stays on the LAN. Bluetooth is a device-to-device mesh. An internet outage does not stop paging, because the internet is not on the path.",
    ),
    (
        "power-outage",
        "Does it work in a power outage?",
        "In Bluetooth mode, yes. Phones and iPads keep paging on battery, with no router. In Wi-Fi mode the router has to stay powered, for example on a UPS. The devices can be on battery, but Wi-Fi mode has nothing to join if the router is off.",
    ),
    (
        "server-or-main-device",
        "Is there a server or a main device?",
        "No. Every iPad and iPhone is an equal peer. There is no master device, no broker, and no cloud relay. A device already on the network confirms a new member. If one device is off, the others keep paging.",
    ),
    (
        "wifi-or-bluetooth",
        "What is the difference between Wi-Fi and Bluetooth?",
        "Both stay in the office. Wi-Fi uses Bonjour (`_nodepager._tcp`) and needs the router powered. Bluetooth relays from device to device, needs no router, and keeps running on battery in a power cut. Neither mode uses an account, a server, or the internet.",
    ),
    (
        "how-much-does-it-cost",
        "How much does NodePager cost?",
        "Nothing. It is free on the Apple App Store. There is no subscription, no per-device fee, and no account. Benson Hunt Technologies (1912340 Alberta Inc.) publishes it. You supply the iPads or iPhones.",
    ),
    (
        "which-devices",
        "Which devices does it run on?",
        "iPhone and iPad, on iOS 26.0 or later and iPadOS 26.0 or later. iPhone is portrait only. iPad uses one window, so an Emergency alert cannot hide behind a second window. There is no Mac, Windows, Android, or web client.",
    ),
    (
        "how-do-you-page-someone",
        "How do you page someone?",
        "Tap their circle, then tap the room. Room names can be up to 9 characters, such as `Room 1`, `Front`, or `Lab`. The tile and their circle flash in their colour, with a wait timer, until they tap Arrived. If the paged room is off screen, an edge pill jumps to it. The room stays in place.",
    ),
    (
        "room-states",
        "What do the room states mean?",
        "Ready is a plain tile. Paged flashes in the person's colour. Occupied or Arrived is a solid fill once the person taps Arrived. A room that is on, with nobody in it, is amber. Hold is its own state. A room timer counts down on the tile. Emergency replaces the screen with a fixed red alert and a fixed alarm.",
    ),
    (
        "what-emergency-does",
        "What does Emergency do?",
        "Press and hold Emergency. Every joined device shows a fixed red screen and plays a fixed alarm, separate from the pager tones. Silence and I'm Responding are on that screen. The alert stays in the office. It does not call 911. NodePager is not a medical device.",
    ),
    (
        "does-it-make-a-sound",
        "Does NodePager make a sound?",
        "Yes, when you want it to. There are 20 bundled pager tones, and each person can have their own. Every device has a Silence or Play Sounds control, so a room or desk can stay quiet. Emergency uses a separate fixed alarm.",
    ),
    (
        "staff-colours",
        "Which colours can a person use?",
        "A person is a name and a colour. Any colour is allowed, including red and orange. Only very light colours are filtered out so the initial stays readable. Emergency does not use a staff colour. It always uses its own fixed red screen and fixed alarm.",
    ),
    (
        "hide-a-room",
        "Can a reception desk page rooms without being listed as a room?",
        "Yes. Any device can hide its own room tile. Use Hide Room on that tile's menu, or open Settings and choose Hide this device's room. A desk or hallway iPad can then watch the board and page people without appearing as a room.",
    ),
    (
        "patient-or-client-data",
        "Does any patient or client information leave the office?",
        "No. NodePager does not collect, store, or send patient or client information. We do not make HIPAA, PHIPA, HIA, or PIPEDA compliance or certification claims. There is no account and no analytics. Names, rooms, and pages stay on the joined devices.",
    ),
    (
        "how-an-office-is-secured",
        "How is an office secured?",
        "A Join PIN is required, and a member confirms the new device. A separate Admin PIN is needed to rename rooms, remove a device, or reset a device. Bluetooth frames and join secrets are encrypted with ChaChaPoly (CryptoKit), and secrets are stored in the iOS Keychain. Wi-Fi joins are member-authenticated. Traffic stays on the local network, with no cloud.",
    ),
    (
        "why-location",
        "Why does iOS ask for Location?",
        "Only during Wi-Fi setup, and only to read the Wi-Fi name (the SSID). Apple requires Location permission for that read. NodePager does not read a map position, store a location, or send one anywhere. Bluetooth setup does not need the permission.",
    ),
    (
        "two-offices",
        "Can two offices in one building use it?",
        "Yes. Each office has its own Join PIN and Admin PIN. The same building, even the same Wi-Fi name, does not merge them. A different Join PIN is a different mesh.",
    ),
    (
        "replace-a-hardware-panel",
        "Can it replace a hardware light panel?",
        "It replaces the room signal, not the wiring. Mount an iPad or iPhone and page over Wi-Fi or Bluetooth. NodePager does not repair Comlite panels, and Benson Hunt Technologies does not do that work. Pages are room signals only, with no free-text chat. See [Failed Comlite panels](/replace-comlite-hardware/).",
    ),
    (
        "windows-android-mac-web",
        "Does it run on Windows, Android, Mac, or the web?",
        "No. iPhone and iPad only, on iOS 26.0 or later and iPadOS 26.0 or later.",
    ),
    (
        "is-there-chat",
        "Is there messaging or chat?",
        "No. You page someone to a room with a visual alert and, if sound is on, a pager tone. There is no free-text message and no chat thread.",
    ),
    (
        "forgot-admin-pin",
        "What if we forget the Admin PIN?",
        "Benson Hunt Technologies cannot reset it. There is no account, and the PIN never leaves the office. Paging does not need the Admin PIN. You only need it to rename a room, remove a device, or reset a device. If someone in the office knows it, enter it on a joined device. If not, email [support@bensonhunt.com](mailto:support@bensonhunt.com), and do not send patient information.",
    ),
]

HARDWARE_FAQ: list[tuple[str, str, str]] = [
    (
        "which-panels",
        "Which Comlite panels does this page cover?",
        "Plug-in LCS4000 and LAS4000 units, also written LCS 4000 and LAS 4000, signal over the 110V powerline. Their manual also offers an RJ11 hardwire option. Built-in LCS4100 and LAS4100 units are hardwired from a central power supply. Comlite stopped making the panels in July 2011.",
    ),
    (
        "why-panels-fail",
        "Why do the plug-in panels fail?",
        "The LCS4000 and LAS4000 put the signal on the building's 110V wiring. A surge strip can block that path, and a 2-phase or 3-phase feed can split it. Ultrasonic cleaners, copiers, and printers add line noise. Comlite documents an RF bridge and a line-noise filter for those cases. The built-in LCS4100 and LAS4100 do not use that powerline path.",
    ),
    (
        "repair-still-offered",
        "Can a clinic still get a repair?",
        "The manual says there are no user-serviceable parts, and repair used to be a mail-in to the factory. Ask Comlite at 1-800-426-5271 whether repair is still offered. NodePager does not repair panels, and Benson Hunt Technologies does not either.",
    ),
    (
        "does-nodepager-rewire",
        "Does NodePager rewire the office?",
        "No. It does not connect to the panel, the powerline, or an RJ11 run. Wi-Fi mode uses the office Wi-Fi you already have. Bluetooth mode does not use a router. There is no control box and no new wiring.",
    ),
    (
        "las4000-voice",
        "What about the LAS4000 voice button?",
        "The LAS4000 has a voice and priority button. NodePager has no voice path. Urgent alerts are the on-screen Emergency alarm, heard only on joined devices. It does not call 911, and NodePager is not a medical device.",
    ),
]

COMPARE_FAQ: list[tuple[str, str, str]] = [
    (
        "is-nodepager-an-alternative",
        "Is NodePager a Comlite LAN4000 alternative?",
        "For room paging on iPad and iPhone, yes. Comlite LAN4000 runs on Windows for $34.99 to $59.99 a month, checked December 2026. NodePager is free, with no cloud and no account. It does not run on Windows.",
    ),
    (
        "licence-moves",
        "What happens to a Comlite licence if a PC is replaced?",
        "Comlite's support page says the MAC-tied licence frees up when you uninstall it from the old PC, or through Comlite support if that PC has died. NodePager has no licence and no account to move.",
    ),
    (
        "internet-down",
        "What happens when the internet is down?",
        "NodePager keeps paging, because it does not use the internet. Wi-Fi mode still needs the local router powered. Bluetooth mode runs on device battery. Confirm current network needs for Comlite LAN4000, BlueNote, and AltoSignal with those vendors.",
    ),
    (
        "when-another-product",
        "When would another product fit better?",
        "Choose Comlite LAN4000 or BlueNote when the rooms are Windows PCs and should stay that way. Choose AltoSignal when you need a cloud account, Android, or more than one site. NodePager is one office, on iPhone and iPad, with no chat.",
    ),
    (
        "failed-panels",
        "Where are the failed wall panels covered?",
        "On the [failed Comlite panels](/replace-comlite-hardware/) page. Plug-in LCS4000 and LAS4000 behaviour is different from built-in LCS4100 and LAS4100. This page compares current software.",
    ),
    (
        "does-either-call-911",
        "Does NodePager call 911?",
        "No. Emergency is a red screen and a fixed alarm on the devices that joined the office. It is not a medical device. Do not assume another product dials out. Check with that vendor.",
    ),
]


def home(paged: tuple[int, int], emerg: tuple[int, int]) -> str:
    paged_fig = shot(
        "screen-paged",
        paged[0],
        paged[1],
        "NodePager on an iPad. Three iPads are connected. Ann is paged to OPC: the tile is her blue, the wait timer reads 0:01, and Arrived is on the tile. OPA and OPB are ready.",
        "OPC paged for Ann. Wait timer running. Arrived ends the page.",
        eager=True,
    )
    emerg_fig = shot(
        "screen-emergency",
        emerg[0],
        emerg[1],
        "NodePager emergency on an iPad. A red full-screen alert reads EMERGENCY for room OPA, with Silence and I'm Responding.",
        "Fixed red screen and a fixed alarm on every joined device. It does not call 911.",
    )
    opener = (
        "NodePager is a free office paging app from Benson Hunt Technologies. "
        "Each iPad or iPhone stands in for one room. Tap a person's circle, then the room you need them in. "
        "That room flashes in their colour on every device until they tap Arrived, and devices set to Play Sounds also play one of 20 pager tones. "
        "The devices talk to each other over local Wi-Fi or Bluetooth, with no server, no cloud, and no account behind them."
    )
    how = """<ol>
  <li><p>Name each device after its room. Every iPad or iPhone is one room, and the name can be up to 9 characters, so <code>Room 1</code>, <code>Front</code>, and <code>Lab</code> all fit. A phone can be a room too.</p></li>
  <li><p>Tap a person's circle, then tap the room. A person is a name and a colour. Any colour is allowed, including red. Only very light colours are filtered out.</p></li>
  <li><p>The room tile and the person's circle flash in that colour on every device. Devices set to Play Sounds also play one of 20 pager tones. A wait timer runs until the person taps Arrived. If the paged room is off screen, an edge pill jumps you to it. The room itself does not move.</p></li>
</ol>
<p>Drag a room to change the order. The new order syncs to every device, and reordering does not ask for a PIN.</p>"""
    network = f"""<p>You pick one of two local modes at setup. Neither one uses the internet.</p>
<p><strong>Local Wi-Fi</strong> uses Bonjour with the service type <code>_nodepager._tcp</code>, so devices find each other on the LAN. The router has to stay powered, for example on a UPS. If the internet uplink dies but the access point stays up, paging does not notice.</p>
<p><strong>Bluetooth mesh relay</strong> passes pages from device to device, with no access point. In a power outage the iPads and iPhones keep paging on battery, which Wi-Fi mode cannot do.</p>
{MESH}
<p><a href="/how-it-works/">How the mesh behaves when Wi-Fi, internet, or power fails</a></p>"""
    spec = """<dl class="spec">
  <dt>Topology</dt><dd>Full mesh. Equal peers. No master device.</dd>
  <dt>Discovery</dt><dd>Wi-Fi via Bonjour, or Bluetooth relay.</dd>
  <dt>Internet</dt><dd>Not used.</dd>
  <dt>Account</dt><dd>None.</dd>
  <dt>Alerts</dt><dd>Visual, plus 20 pager tones. Any device can stay quiet.</dd>
  <dt>OS</dt><dd>iOS 26.0 or later and iPadOS 26.0 or later. iPhone is portrait. Not Mac, Windows, Android, or web.</dd>
  <dt>Join</dt><dd>Join PIN, confirmed by a member already on the mesh.</dd>
  <dt>Admin</dt><dd>Separate Admin PIN. Rename, remove, reset.</dd>
  <dt>Publisher</dt><dd>Benson Hunt Technologies (1912340 Alberta Inc.)</dd>
</dl>"""
    states = """<dl class="states">
  <dt><i class="chip chip-ready" aria-hidden="true"></i>Ready</dt>
  <dd>Plain tile. Nobody has been paged there.</dd>
  <dt><i class="chip chip-paged" aria-hidden="true"></i>Paged</dt>
  <dd>Flashing, in the person's colour, with a wait timer. Their circle flashes too.</dd>
  <dt><i class="chip chip-occupied" aria-hidden="true"></i>Occupied / Arrived</dt>
  <dd>Solid fill. Tapping Arrived ends the flashing page.</dd>
  <dt><i class="chip chip-on" aria-hidden="true"></i>On, nobody in it</dt>
  <dd>Amber. The room is on and empty.</dd>
  <dt><i class="chip chip-hold" aria-hidden="true"></i>Hold</dt>
  <dd>The room is on hold. This is not the same as pressing and holding Emergency.</dd>
  <dt><i class="chip chip-timer" aria-hidden="true"></i>Room timer</dt>
  <dd>A countdown set on the room. It runs separately from the wait timer on a page.</dd>
  <dt><i class="chip chip-emergency" aria-hidden="true"></i>Emergency</dt>
  <dd>Fixed red screen and a fixed alarm, on every joined device.</dd>
</dl>"""
    emergency = f"""<p>Press and hold Emergency. Every joined iPad and iPhone shows a fixed red screen and plays a fixed alarm, separate from the 20 pager tones. Silence and I'm Responding are on that screen.</p>
<p>The alert does not call 911 or anyone outside this mesh. NodePager is not a medical device.</p>
<p>iPhone is portrait only. iPad runs NodePager as a single window, so the alert can never sit behind a second window. The setting behind this is on <a href="/how-it-works/">how it works</a>.</p>
<p>Staff can pick red as their colour, but Emergency red is separate from staff colours and never changes.</p>
{emerg_fig}"""
    questions = """<h3>What is NodePager?</h3>
<p>A free office paging app. Each device is a room. Alerts are visual, and a tone can play. <a href="/faq/#what-is-nodepager">Full answer</a></p>
<h3>Does it need the internet?</h3>
<p>No. Wi-Fi on the LAN, or Bluetooth relay. <a href="/faq/#does-nodepager-need-the-internet">Full answer</a></p>
<h3>What about a power outage?</h3>
<p>Bluetooth runs on battery. Wi-Fi mode needs the router powered, for example on a UPS. <a href="/faq/#power-outage">Full answer</a></p>
<h3>What does it cost?</h3>
<p>Free on the App Store. No subscription, no per-device fee, no account. <a href="/faq/#how-much-does-it-cost">Full answer</a></p>
<h3>What does Emergency call?</h3>
<p>Nothing outside the office. It does not contact 911. <a href="/faq/#what-emergency-does">Full answer</a></p>
<p><a href="/faq/">All questions</a></p>"""
    offices = """<p>Dental, medical, eye care, vet, and any other office with more than one room. The app works the same way in every trade: you page someone to a room.</p>
<p>There is no chart, no image store, and no client file. Those records do not belong here, and there is nowhere to put them.</p>"""
    panels = """<p>If a hardware light panel has failed, the two pages below cover the details. NodePager does not repair old wiring.</p>
<ul>
  <li><a href="/replace-comlite-hardware/">Failed Comlite panels, including LCS4000 and LAS4000</a></li>
  <li><a href="/comlite-alternative/">Comlite LAN4000 alternative: how the Windows software compares with NodePager</a></li>
</ul>"""
    return f"""
<div class="hero">
  <div class="hero-copy">
    <p class="kicker">NodePager / office paging app</p>
    <h1>Office paging on the iPads you already have</h1>
    <p>{opener}</p>
    <p class="cta-row"><a class="cta-fill" href="{APP}" rel="noopener noreferrer">Free on the App Store</a></p>
    <p class="fine">Runs on iOS 26.0 or later and iPadOS 26.0 or later. iPhone runs in portrait. There is no subscription and no per-device fee.</p>
  </div>
  {paged_fig}
</div>
{block("01", "How a page works", how, "how")}
{block("02", "No server, no cloud, no account", network + spec, "network")}
{block("03", "Room states", states, "states")}
{block("04", "Emergency stays in the office", emergency, "emergency")}
{block("05", "Five questions", questions, "questions")}
{block("06", "Offices with rooms", offices, "offices")}
{block("07", "Replacing a wall panel", panels, "panels")}
"""


def how_it_works() -> str:
    trail = crumbs_html([("/", "Home"), ("/how-it-works/", "How it works")])
    mesh = """<p>Any device already on the network can confirm a new member. No PC has to stay awake, and if one iPad is off, the rest keep paging.</p>
""" + MESH + """
<p>Room names are at most 9 characters, so <code>Room 1</code>, <code>Front</code>, and <code>Lab</code> fit on the tile. Drag tiles to reorder. The order syncs to every peer, and reordering does not ask for a PIN. A paged room stays where it is, and an edge pill jumps to it if it has scrolled off screen.</p>"""
    wifi = """<p>Wi-Fi mode advertises DNS-SD service type <code>_nodepager._tcp</code>. Each device browses for that type and connects on the LAN. Traffic does not go to a vendor network, because there isn't one.</p>
<p>This mode needs the local Wi-Fi router powered, for example on a UPS. You can unplug the internet uplink, but not the access point. An iPad's battery does not stand in for the router.</p>
<p>During Wi-Fi setup, iOS asks for Location permission only to read the SSID. Detail is on the <a href="/privacy/">privacy policy</a>.</p>
<p>A neighbour on the same Wi-Fi can see that NodePager is running and can see the room names the service announces. They do not get page content unless they join with the Join PIN and a member confirms them. Wi-Fi connections are member-authenticated with the Join PIN and the Admin PIN.</p>"""
    bt = """<p>Bluetooth mode does not use the access point. Each iPad or iPhone relays pages to peers in radio range, so it needs no Wi-Fi, router, or Ethernet.</p>
<p>This is the mode for power outages. Building power can be out and the router can be dark, and the devices keep paging on their own batteries.</p>
<p>People nearby can see the Bluetooth office name, but page content stays on joined devices. Bluetooth mesh frames and join/member secrets are encrypted with ChaChaPoly (CryptoKit), and secrets are stored in the iOS Keychain. Wi-Fi connections are member-authenticated with Join PIN and Admin PIN isolation. All traffic stays on the local office network, with no cloud.</p>"""
    outage = """<div class="table-scroll" tabindex="0" role="region" aria-label="Outage behaviour">
  <table class="fit">
    <caption>What keeps paging. Wi-Fi mode and Bluetooth mode are different.</caption>
    <thead>
      <tr><th scope="col">Condition</th><th scope="col">Wi-Fi mode</th><th scope="col">Bluetooth mode</th></tr>
    </thead>
    <tbody>
      <tr><th scope="row">Internet out</th><td>Paging continues. Internet is not used.</td><td>Paging continues. Internet is not used.</td></tr>
      <tr><th scope="row">Router off</th><td>Paging stops. There is no LAN to join.</td><td>Paging continues. Bluetooth does not use the router.</td></tr>
      <tr><th scope="row">Building power out</th><td>Stops, unless the router has its own power.</td><td>Continues on device battery.</td></tr>
      <tr><th scope="row">One device off</th><td>The rest of the mesh keeps going.</td><td>The rest of the mesh keeps going.</td></tr>
    </tbody>
  </table>
</div>"""
    sound = """<p>Paging is visual, and audible when you want it to be. NodePager ships with 20 pager tones, and you can assign one to each person. Every device has its own Silence or Play Sounds control, so a treatment room can stay quiet while a desk plays the tone.</p>
<p>Emergency does not use those tones. It plays a separate fixed alarm on every joined device, with a fixed full-screen red (<code>#C8161D</code>).</p>"""
    pins = """<p>They are different secrets.</p>
<dl class="spec">
  <dt>Join PIN</dt><dd>Required to become a member. A device already in the office confirms the new one.</dd>
  <dt>Admin PIN</dt><dd>Rename rooms, remove a device, reset a device. Paging does not ask for it. Reordering rooms does not ask for it.</dd>
  <dt>Storage</dt><dd>Secrets live in the iOS Keychain. ChaChaPoly (CryptoKit) protects the Bluetooth frames and the join secrets. Benson Hunt Technologies never receives the PIN.</dd>
</dl>
<p>Write both PINs down and keep them in the office. If the Admin PIN is lost, read <a href="/support/#forgot-admin-pin">Forgot Admin PIN</a>. There is no reset email, because there is no account.</p>"""
    hide = """<p>Any device can hide its own room tile. Use Hide Room on that tile's menu, or open Settings and choose Hide this device's room.</p>
<p>A reception desk, a hallway iPad, or a pocket phone can then watch the board and page people without showing up as a room. The hidden device stays on the mesh. It no longer shows up as a destination for pages.</p>"""
    isolate = """<p>Each office creates its own network. Two suites on the same floor can share a Wi-Fi name and still be two meshes, because the Join PIN is the boundary. They do not see each other's rooms or people.</p>
<p>There is no multi-location sync. A second site is a second network, on its own devices, with its own PINs.</p>"""
    window = """<p>NodePager sets <code>UIApplicationSupportsMultipleScenes = false</code>, so on iPad it always runs as a single window. That way an Emergency alert takes over the whole screen and can never be parked behind another window. Portrait is required on iPhone only, and this page does not promise a landscape layout.</p>
<p>Staff colour is not restricted to a short palette. Red and orange are allowed. Only very light colours are filtered out so the letter on the circle stays readable.</p>"""
    not_included = """<ul>
  <li>No Mac, Windows, Android, or web client.</li>
  <li>No paging in from outside the office. No cloud relay.</li>
  <li>No free-text chat.</li>
  <li>No sync of several sites into one directory.</li>
  <li>No repair of wired light panels.</li>
</ul>
<p>Security details are on the <a href="/security/">security page</a>, and short answers are on the <a href="/faq/">FAQ</a>.</p>"""
    return f"""
{trail}
<header class="page-head">
  <h1>How NodePager works without a server or the internet</h1>
  <p>NodePager is an office paging app. The iPads and iPhones in one office are equal peers. They find each other and carry pages themselves. There is no master device, no broker, no server, and no cloud relay.</p>
</header>
{block("", "Full mesh, no main device", mesh, "mesh")}
{block("", "Local Wi-Fi, Bonjour", wifi, "wifi")}
{block("", "Bluetooth mesh relay", bt, "bt")}
{block("", "Internet, Wi-Fi, and power", outage, "outages")}
{block("", "Sound, and when a room stays quiet", sound, "sound")}
{block("", "Join PIN and Admin PIN", pins, "pins")}
{block("", "Hide a room", hide, "hide")}
{block("", "Two offices, one building", isolate, "isolate")}
{block("", "One iPad window", window, "window")}
{block("", "What it will not do", not_included, "not")}
"""


def security() -> str:
    trail = crumbs_html([("/", "Home"), ("/security/", "Security")])
    local = """<pre tabindex="0"><code>device &lt;-&gt; device &lt;-&gt; device

Wi-Fi:     Bonjour _nodepager._tcp
Bluetooth: ChaChaPoly mesh frames
cloud hop: none
account:   none
analytics: none</code></pre>
<p>This website is a set of static files. It is not on the paging path, and the app does not send office data to it.</p>"""
    keys = f"""<ul>
  <li>Join PIN and Admin PIN are different secrets. An existing member confirms each join, and the Admin PIN is for renaming rooms, removing a device, and resetting a device.</li>
  <li>{CRYPTO_LINE}</li>
  <li>Benson Hunt Technologies does not receive the PIN, the rooms, or the pages. There is no account that could hold them.</li>
</ul>
<p>Room order syncs by drag and drop with no PIN, because reordering is not an admin action.</p>"""
    observe = """<ul>
  <li>On Wi-Fi, other machines on the LAN can see that the app is running and can see the room names announced over Bonjour (<code>_nodepager._tcp</code>).</li>
  <li>Nearby, a Bluetooth observer can see the office name.</li>
</ul>
<p>Page content and people's names are not part of that announcement. They stay on devices that joined with the Join PIN, and none of it is sent to Benson Hunt Technologies.</p>"""
    collect = f"""<p>There is no account, no email signup in the app, no analytics SDK, and no tracking SDK. <code>NSPrivacyTracking = false</code>, and the privacy nutrition label lists zero collected data types. Nothing is uploaded. Crash and hang diagnostics stay on the device. Alerts are generated on the device, and there is no push service on the path.</p>
<p>{PRIVACY_LINE}</p>
<p>NodePager is not a medical device. Emergency does not contact 911.</p>"""
    colours = """<p>A person picks any colour, including red and orange. Only very light colours are filtered out so the initial stays readable. Emergency does not borrow a staff colour. The screen is a fixed red and the alarm is fixed, separate from the 20 pager tones.</p>
<p><code>UIApplicationSupportsMultipleScenes = false</code>, so iPad runs one window. iPhone is portrait only. Silence and I'm Responding are on the alert itself.</p>"""
    isolate = """<p>Isolation is the Join PIN. Two suites in one building, even on one Wi-Fi name, stay apart when the PINs differ. There is no directory of offices at Benson Hunt Technologies that could merge them.</p>
<p>The full wording is in the <a href="/privacy/">privacy policy</a>. Outage behaviour is covered on <a href="/how-it-works/">how it works</a>.</p>"""
    return f"""
{trail}
<header class="page-head">
  <h1>What stays in your office</h1>
  <p>All of it. NodePager is an office paging app with no server on the path. The mesh is the office's own iPads and iPhones. A page is not uploaded, because there is nowhere to upload it.</p>
</header>
{block("", "Local only", local, "arch")}
{block("", "PINs, Keychain, ChaChaPoly", keys, "keys")}
{block("", "What a neighbour can see", observe, "observe")}
{block("", "What is not collected", collect, "collect")}
{block("", "Colour, sound, and one window", colours, "readability")}
{block("", "Offices do not share a mesh by accident", isolate, "isolate")}
"""


def faq() -> str:
    trail = crumbs_html([("/", "Home"), ("/faq/", "FAQ")])
    parts = [
        f"""
{trail}
<header class="page-head">
  <h1>NodePager questions, answered</h1>
  <p>Short answers on setup, price, devices, sound, Wi-Fi and Bluetooth, outages, privacy, and hardware light panels. NodePager is an office paging app, and each iPad or iPhone is a room.</p>
</header>
"""
    ]
    for slug, question, answer in FAQ:
        parts.append(block("", escape(question), f"<p>{render_inline(answer)}</p>", slug))
    return "\n".join(parts)


def privacy() -> str:
    trail = crumbs_html([("/", "Home"), ("/privacy/", "Privacy")])
    who = f"""<p>Benson Hunt Technologies, legal name 1912340 Alberta Inc. Support: <a href="mailto:support@bensonhunt.com">support@bensonhunt.com</a>. Company site: <a href="{BH}" rel="noopener noreferrer">bensonhunt.com</a>.</p>"""
    short = """<p>The app has no server and no account. We do not collect office data. The app does not upload office data. Pages move between the iPads and iPhones that joined your office, over local Wi-Fi or Bluetooth, and stop there.</p>"""
    local = """<p>Room names, people's names, colours, room order, and page state are stored on the joined devices. You remove them by leaving the network on those devices. We never receive a copy.</p>
<ul>
  <li>Join PIN and Admin PIN hashes, and the office secrets, are stored in the iOS Keychain.</li>
  <li>Bluetooth mesh frames and join/member secrets are encrypted with ChaChaPoly (CryptoKit).</li>
  <li>Wi-Fi connections are member-authenticated with the Join PIN and the Admin PIN.</li>
  <li>Alerts are generated on the device. NodePager does not use a push notification service.</li>
</ul>
<p>A person in the app is a name and a colour. The app does not ask for a job title.</p>"""
    not_collected = f"""<p>The app does not collect, and does not send to us:</p>
<ul>
  <li>patient, client, or chart data (there is no field for it)</li>
  <li>pages, room names, or people's names</li>
  <li>PINs</li>
  <li>a location</li>
  <li>analytics events or advertising identifiers</li>
</ul>
<p><code>NSPrivacyTracking = false</code>. Zero data types are listed as collected. Nothing is uploaded by the app. If iOS records a crash or a hang, that diagnostic stays on the device.</p>
<p>{PRIVACY_LINE}</p>
<p>NodePager is not a medical device. Emergency is an on-screen alarm for the devices in the office. It does not contact 911.</p>"""
    location = """<p>iOS asks for Location permission only during Wi-Fi setup. NodePager uses it for one read: the name of the local Wi-Fi network, the SSID. Apple requires Location permission before an app can read that name.</p>
<p>The app does not read GPS coordinates, does not store a location, and does not send a location anywhere. Bluetooth setup does not need this permission.</p>"""
    neighbors = """<ul>
  <li>Devices on the same Wi-Fi can see that NodePager is running, and can see the room names it announces with Bonjour (<code>_nodepager._tcp</code>).</li>
  <li>People nearby can see a Bluetooth office's name.</li>
</ul>
<p>That is discovery, not a copy of your pages. Page content is not sent to Benson Hunt Technologies and not sent to a cloud. Joining still takes the Join PIN and a confirmation from an existing member.</p>"""
    site = """<p>nodepager.com is a set of static files. The pages set no analytics cookie and load no third-party script. The host may keep ordinary connection logs, such as IP address, user agent, and the URL requested, in order to serve the site. Those logs are not joined to anything from the app. The app does not send office data to this website.</p>
<p>The old address <code>/home/privacy-policy</code> redirects here. <code>/home</code> redirects to the home page.</p>"""
    contact = """<p>Questions about this policy: <a href="mailto:support@bensonhunt.com">support@bensonhunt.com</a>. If this policy changes, the date at the top changes. Please do not send patient or client information.</p>"""
    return f"""
{trail}
<header class="page-head">
  <h1>Privacy policy</h1>
  <p class="byline">Last updated <time datetime="2026-12-01">1 December 2026</time></p>
  <p>This policy covers the NodePager app and the website at nodepager.com. NodePager is an office paging app published by Benson Hunt Technologies (1912340 Alberta Inc.).</p>
</header>
{block("", "Who we are", who, "who")}
{block("", "The short version", short, "short")}
{block("", "What stays on the devices", local, "local")}
{block("", "What the app does not collect", not_collected, "not")}
{block("", "Why iOS asks for Location", location, "location")}
{block("", "What other devices can already see", neighbors, "neighbors")}
{block("", "This website", site, "site")}
{block("", "Contact", contact, "contact")}
"""


def support() -> str:
    trail = crumbs_html([("/", "Home"), ("/support/", "Support")])
    start = f"""<ol>
  <li><p>Install NodePager from the <a href="{APP}" rel="noopener noreferrer">App Store</a> on each iPad or iPhone. You need iOS 26.0 or later, or iPadOS 26.0 or later. iPhone is portrait only. It does not run on Mac, Windows, Android, or the web.</p></li>
  <li><p>On the first device, create the office and choose Local Wi-Fi (Bonjour, <code>_nodepager._tcp</code>) or Bluetooth mesh relay.</p></li>
  <li><p>Set a Join PIN and a different Admin PIN. Write both down and keep them in the office. We cannot look them up later.</p></li>
  <li><p>Give the device a room name of up to 9 characters, such as <code>Room 1</code>, <code>Front</code>, or <code>Lab</code>. To use a desk iPad only for paging, hide its room (see below).</p></li>
  <li><p>Add each person with Add Staff. A person is a name and a colour. Any colour is allowed, including red. Only very light colours are filtered out. Assign one of the 20 pager tones if you want sound for that person.</p></li>
  <li><p>On each other device, join with the Join PIN. A device that is already a member confirms the new one.</p></li>
  <li><p>To page: tap someone's circle, then tap a room. The tile flashes in their colour on every device, with a wait timer, until they tap Arrived. Set Silence or Play Sounds on each device.</p></li>
  <li><p>Drag rooms to reorder. The order syncs to every device without a PIN. If a paged room is off screen, an edge pill jumps to it. The room stays in place.</p></li>
</ol>
<p>The Admin PIN is for renaming rooms, removing a device, or resetting a device. It is not part of a normal page.</p>
<p>If Wi-Fi setup asks for Location, it is only to read the SSID. See the <a href="/privacy/#location">privacy policy</a>.</p>"""
    hide = """<p>Open Hide Room on that device's tile menu, or go to Settings and choose Hide this device's room. The iPad still sees the board and can still page. It does not appear as a destination. This is the usual setup for a reception desk or a hallway.</p>"""
    forgot = """<p>There is no remote reset. The Admin PIN lives in the iOS Keychain on the office devices. Benson Hunt Technologies does not store it and does not have a copy.</p>
<ul>
  <li>Paging still works. The Admin PIN is not on the paging path.</li>
  <li>Renaming a room, removing a device, and resetting a device do need it.</li>
  <li>If someone in the office still knows the PIN, enter it on a joined device.</li>
  <li>If the PIN is gone, email <a href="mailto:support@bensonhunt.com">support@bensonhunt.com</a>. Tell us whether you use Wi-Fi or Bluetooth, and whether a joined device is still in the office. Do not send patient or client names. We cannot recover the old PIN.</li>
</ul>"""
    write = """<ul>
  <li>Wi-Fi mode or Bluetooth mode.</li>
  <li>iOS or iPadOS version.</li>
  <li>What you expected, and what the screen shows.</li>
  <li>How many devices are joined.</li>
</ul>
<p>Leave out patient and client details.</p>
<p>Related: <a href="/how-it-works/">how it works</a>, <a href="/security/">security</a>, <a href="/faq/">FAQ</a>.</p>"""
    return f"""
{trail}
<header class="page-head">
  <h1>Support</h1>
  <p>Email <a href="mailto:support@bensonhunt.com">support@bensonhunt.com</a>. There is no remote login. NodePager has no account, so we cannot see your office, your rooms, or your PINs.</p>
</header>
{block("", "Getting started", start, "start")}
{block("", "Hide this device's room", hide, "hide-room")}
{block("", "Forgot Admin PIN", forgot, "forgot-admin-pin")}
{block("", "What to include in an email", write, "write")}
"""


def hardware(paged: tuple[int, int]) -> str:
    trail = crumbs_html([("/", "Home"), ("/replace-comlite-hardware/", "Failed Comlite panels")])
    fig = shot(
        "screen-paged",
        paged[0],
        paged[1],
        "NodePager on an iPad. Ann is paged to OPC: the tile is her blue, the wait timer reads 0:01, and Arrived is on the tile.",
        "The room signal on an iPad: a page, a wait timer, and Arrived.",
    )
    was = """<p>Comlite put a wall panel in each room. The panel was the indicator: a light that told someone which room needed them.</p>
<p>Two families of panel are still on clinic walls. The plug-in pair is the LCS4000 and the LAS4000, also written LCS 4000 and LAS 4000. These units send their signal over the building's 110V powerline, and the manual also describes an RJ11 hardwire option alongside that powerline path. The built-in pair is the LCS4100 and the LAS4100. These units are hardwired from a central power supply and do not use the 110V powerline.</p>
<p>Manufacturing of the panels stopped in July 2011. The manual says there are no user-serviceable parts, and repairs were done by mailing the unit back to the factory. Only Comlite can say whether that service still exists. Their number is 1-800-426-5271.</p>"""
    why = """<p>On an LCS4000 or LAS4000, the message shares the copper with the power. That works when the electrical path is simple and quiet.</p>
<ol>
  <li><p><strong>Surge-protector strips.</strong> A strip exists to blunt spikes. Panels plugged in downstream can stop hearing the rest of the system. Moving the plug to the wall socket is how offices discover the strip was the network.</p></li>
  <li><p><strong>2-phase and 3-phase circuits.</strong> The signal has to cross from one panel to the others. Split phases and three-phase distribution break that path. Comlite's documented workaround is an RF bridge between the phases.</p></li>
  <li><p><strong>Line noise.</strong> Ultrasonic cleaners, copiers, and printers put noise on the branch. Comlite also documents a line-noise filter for that. This is not an IP network with a retry counter you can read.</p></li>
</ol>
<p>A replacement plug-in board from the same era inherits the same copper, unless the office uses the manual's RJ11 hardwire option instead. Built-in LCS4100 and LAS4100 units are a different install: they are fed from a central power supply, not from the powerline carrier.</p>
<figure class="diagram">
<pre tabindex="0"><code>LCS4000 / LAS4000 (plug-in)
110V powerline, or RJ11 hardwire
surge strip can break the path
2-phase / 3-phase: RF bridge
line noise: filter, or the noise wins

LCS4100 / LAS4100 (built-in)
hardwired from a central supply
not a 110V powerline carrier

NODEPAGER
iPad, Wi-Fi or Bluetooth
no panel, no powerline, no RJ11</code></pre>
<figcaption>Plug-in panels, built-in panels, and an iPad are three different networks.</figcaption>
</figure>"""
    voice = """<p>The LAS4000 has a voice and priority button on the panel. NodePager has no voice path and no intercom. For urgent alerts it has Emergency, a fixed red screen and a fixed alarm on every joined device. That alarm stays in the office and does not call 911.</p>"""
    now = """<p>Some offices still look for used LCS4000 and LAS4000 boards. That means buying a used assembly for a product Comlite stopped making in July 2011, and keeping the same powerline or RJ11 run.</p>
<p>Comlite's current product is Windows software called LAN4000, priced at $34.99 to $59.99 a month as of December 2026. The software comparison, which also covers BlueNote and AltoSignal, is on the <a href="/comlite-alternative/">Comlite LAN4000 alternative</a> page. This page sticks to the panels.</p>"""
    instead = f"""<p>A wall-mounted iPad, or an iPhone, becomes the room signal. NodePager is free on the <a href="{APP}" rel="noopener noreferrer">App Store</a>, with no subscription, no per-device fee, and no account. iPhone is portrait only. iPad and iPhone need iOS 26.0 or iPadOS 26.0 or later.</p>
<p>The devices form a peer-to-peer mesh. Local Wi-Fi uses Bonjour, service <code>_nodepager._tcp</code>. Bluetooth mesh relay runs device to device and keeps working on battery when the router is off. Wi-Fi mode still needs the router powered. Neither mode uses the internet.</p>
<p>NodePager has no connection to the old panel. You can leave the panel dark on the wall or take it down. NodePager does not talk to it, and Benson Hunt Technologies does not repair it.</p>
<p>Paging works the same way as in any NodePager office: tap a person's circle, tap a room, and the tile flashes in their colour with a wait timer until they tap Arrived. A pager tone can play as well. For urgent alerts, use Emergency.</p>
{fig}"""
    else_fit = """<ul>
  <li>The office wants Windows PCs in the rooms. Comlite LAN4000 and BlueNote run on Windows. NodePager does not.</li>
  <li>You need Android, a browser, or several sites on one account. That is a different product. See the <a href="/comlite-alternative/">software comparison</a>.</li>
  <li>You need free-text chat. NodePager pages a person to a room. That is the whole message.</li>
  <li>You want the existing panel repaired or a replacement board installed. Call Comlite at 1-800-426-5271 and ask if repair is still offered. RJ11 or powerline work is a job for an electrician. Benson Hunt Technologies does not do that work.</li>
</ul>"""
    sources = """<p>Company background: <a href="https://comliteinfo.com/about" rel="noopener noreferrer">comliteinfo.com/about</a>. Support, including the MAC-tied licence: <a href="https://comliteinfo.com/support" rel="noopener noreferrer">comliteinfo.com/support</a>. Current Windows pricing: <a href="https://comliteinfo.com/free-trial" rel="noopener noreferrer">comliteinfo.com/free-trial</a>, checked December 2026. Panel behaviour on this page (July 2011 stop, powerline versus central supply, RJ11, line-noise filter, RF bridge, LAS4000 voice button) is from Comlite's public materials.</p>
<p>Comlite is a trademark of its owner. NodePager and Benson Hunt Technologies (1912340 Alberta Inc.) are not affiliated with Comlite and do not repair Comlite panels, wiring, or intercoms.</p>"""
    return f"""
{trail}
<article>
<header class="page-head">
  <h1>When a Comlite light panel fails: page from iPads instead</h1>
  <p class="byline">Benson Hunt Technologies, <time datetime="2026-12-01">1 December 2026</time></p>
  <p>Comlite stopped making its light panels in July 2011. If a plug-in LCS4000 or LAS4000 has failed, or a built-in LCS4100 or LAS4100, NodePager gives you free room paging on iPads and iPhones over local Wi-Fi or Bluetooth instead. It does not repair the panel.</p>
  <div class="callout warn">
    <p>This page covers the Comlite dental light system, meaning the room-light panels. It does not cover Comelit. NodePager is software. Benson Hunt Technologies does not repair Comlite wiring, panels, or intercom hardware.</p>
  </div>
</header>
{block("", "What was on the wall", was, "hardware")}
{block("", "Why plug-in panels lose the signal", why, "why")}
{block("", "Voice on the LAS4000", voice, "voice")}
{block("", "What offices do now", now, "now")}
{block("", "Replacing Comlite panels without rewiring", instead, "instead")}
{block("", "When another option may still fit better", else_fit, "else")}
{block("", "Questions", faq_html(HARDWARE_FAQ, level=3), "hw-faq")}
{block("", "Sources and trademark", sources, "source")}
</article>
"""


def compare() -> str:
    trail = crumbs_html([("/", "Home"), ("/comlite-alternative/", "Comlite alternative")])
    table = """<div class="table-scroll" tabindex="0" role="region" aria-label="Paging software comparison">
  <table class="vendors">
    <caption>Office paging software as of December 2026. Confirm current terms with each vendor.</caption>
    <colgroup><col class="c-label"><col><col><col><col></colgroup>
    <thead>
      <tr>
        <th scope="col"></th>
        <th scope="col">NodePager</th>
        <th scope="col">Comlite LAN4000</th>
        <th scope="col">BlueNote</th>
        <th scope="col">AltoSignal</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <th scope="row">Price</th>
        <td>$0. No subscription.</td>
        <td>$34.99 to $59.99 a month.</td>
        <td>One-time $835 or $995.</td>
        <td>Cloud, from $25 a month for 5 devices.</td>
      </tr>
      <tr>
        <th scope="row">Runs on</th>
        <td>iPad and iPhone. iOS 26.0 or iPadOS 26.0 or later.</td>
        <td>Windows PCs.</td>
        <td>Windows. Local network.</td>
        <td>Cloud service. Check AltoSignal for device list.</td>
      </tr>
      <tr>
        <th scope="row">Network</th>
        <td>Local Wi-Fi (Bonjour) or Bluetooth mesh. No internet required.</td>
        <td>Office LAN to the Windows PCs. Check Comlite for details.</td>
        <td>Local. No cloud in the product BlueNote describes.</td>
        <td>Cloud account.</td>
      </tr>
      <tr>
        <th scope="row">Account</th>
        <td>None.</td>
        <td>Check with Comlite.</td>
        <td>Check with BlueNote.</td>
        <td>Required. It is a cloud product.</td>
      </tr>
      <tr>
        <th scope="row">Licence</th>
        <td>None to move.</td>
        <td>MAC-tied. Frees when uninstalled, or via Comlite support if the PC died.</td>
        <td>One-time Windows licence. Confirm transfer rules with BlueNote.</td>
        <td>Subscription. Check AltoSignal.</td>
      </tr>
      <tr>
        <th scope="row">Power cut</th>
        <td>Bluetooth mesh runs on device battery. Wi-Fi mode needs the router powered.</td>
        <td>Needs the PCs and their LAN powered.</td>
        <td>Needs the Windows PCs and their LAN powered.</td>
        <td>Needs the cloud and a network path. Check AltoSignal.</td>
      </tr>
      <tr>
        <th scope="row">Chat</th>
        <td>No free-text chat. Visual and audio room paging only.</td>
        <td>Check with Comlite.</td>
        <td>Check with BlueNote.</td>
        <td>Check with AltoSignal.</td>
      </tr>
      <tr>
        <th scope="row">Failed panels</th>
        <td>Not a repair. See the panel page.</td>
        <td>Windows software does not revive a dead LCS4000.</td>
        <td>Not a panel repair.</td>
        <td>Not a panel repair.</td>
      </tr>
    </tbody>
  </table>
</div>
<p>Prices and platforms above were checked in December 2026. Comlite pricing is on <a href="https://comliteinfo.com/free-trial" rel="noopener noreferrer">comliteinfo.com/free-trial</a>. The MAC-tied licence note is on <a href="https://comliteinfo.com/support" rel="noopener noreferrer">comliteinfo.com/support</a>. Cells that say check with the vendor are outside those sources.</p>"""
    difference = """<p><strong>Platform.</strong> Comlite LAN4000 and BlueNote run on Windows. AltoSignal is a cloud service. NodePager runs on iPad and iPhone only. If the office has no devices on iOS 26 or iPadOS 26, NodePager is not an option.</p>
<p><strong>Where the page lives.</strong> NodePager has no server and no account, and the iPads talk over local Wi-Fi or Bluetooth. AltoSignal's path runs through a cloud account. Comlite and BlueNote keep the software on Windows machines in the office.</p>
<p><strong>Price.</strong> NodePager is free. Comlite LAN4000 is $34.99 to $59.99 a month. BlueNote is a one-time $835 or $995. AltoSignal starts at $25 a month for 5 devices. Vendor figures are as of December 2026.</p>"""
    panels = """<p>Plug-in LCS4000 and LAS4000 panels signal over 110V powerline, with an RJ11 option in the manual. Built-in LCS4100 and LAS4100 panels are hardwired from a central supply. Comlite stopped making the hardware in July 2011. None of the software in the table repairs that hardware. The electrical detail is on <a href="/replace-comlite-hardware/">Failed Comlite panels</a>.</p>"""
    stay = """<ul>
  <li>Rooms already have Windows PCs and the office wants them to stay Windows. Comlite LAN4000 or BlueNote matches that. NodePager will not run on those PCs.</li>
  <li>You want a one-time Windows purchase and a local network. That is the BlueNote shape. Confirm the $835 and $995 tiers with BlueNote before you buy.</li>
  <li>You want Android, several locations, or a cloud account with a browser. AltoSignal is built in that direction. NodePager is one office on one Join PIN, on iPhone and iPad.</li>
  <li>You do not have iPads or iPhones on a current iOS, and you do not want them.</li>
</ul>
<p>NodePager fits when you can mount iPads or iPhones, you want the signal off the old panel wiring, and you want no monthly fee. Bluetooth mode keeps paging if the router loses power. Wi-Fi mode does not.</p>"""
    neither = """<p>Free-text chat and multi-location sync are not NodePager features. If the requirement is one of those, this table will not settle it. Pick a product that lists the thing you need.</p>"""
    mark = f"""<p>On this page, Comlite means the Comlite dental light system. It is not Comelit. Comlite, BlueNote, and AltoSignal are trademarks of their owners. NodePager and Benson Hunt Technologies (1912340 Alberta Inc.) are not affiliated with them.</p>
<p>We do not repair Comlite panels or wiring. For repairs, call Comlite at 1-800-426-5271.</p>
<p><a href="/how-it-works/">How NodePager works</a>. <a href="/security/">Security</a>. <a href="/faq/">FAQ</a>. <a href="{APP}" rel="noopener noreferrer">Free on the App Store</a>.</p>"""
    return f"""
{trail}
<article>
<header class="page-head">
  <h1>A Comlite LAN4000 alternative for iPad and iPhone</h1>
  <p>Comlite's current software, LAN4000, runs on Windows PCs for $34.99 to $59.99 a month. NodePager is a free office paging app for iPad and iPhone. The devices talk over local Wi-Fi or Bluetooth, with no cloud and no account.</p>
  <p>This page compares software. Failed wall panels are a separate problem. They get one row in the table and a full write-up on <a href="/replace-comlite-hardware/">Failed Comlite panels</a>.</p>
</header>
{block("", "Side by side, December 2026", table, "table")}
{block("", "The real difference", difference, "difference")}
{block("", "Panels, in one paragraph", panels, "panels")}
{block("", "When another product fits better", stay, "stay")}
{block("", "What this comparison will not decide", neither, "neither")}
{block("", "Questions", faq_html(COMPARE_FAQ, level=3), "cmp-faq")}
{block("", "Trademark", mark, "mark")}
</article>
"""


def not_found() -> str:
    return """
<header class="page-head">
  <h1>Page not found</h1>
  <p>That address is not on this site. The <a href="/">NodePager home page</a> is the office paging app for iPad and iPhone.</p>
</header>
"""

def process_images() -> tuple[tuple[int, int], tuple[int, int]]:
    img_dir = DIST / "img"
    img_dir.mkdir(parents=True, exist_ok=True)
    icon_src = Image.open(UPLOADS / "AppIcon-1024_b9f5.png").convert("RGB")
    for size, name in (
        (16, "icon-16.png"),
        (32, "icon-32.png"),
        (64, "icon-64.png"),
        (180, "icon-180.png"),
        (192, "icon-192.png"),
        (512, "icon-512.png"),
        (1024, "icon-1024.png"),
    ):
        frame = icon_src.resize((size, size), Image.Resampling.LANCZOS)
        frame.save(img_dir / name, "PNG", optimize=True)
    icon_src.resize((180, 180), Image.Resampling.LANCZOS).save(
        DIST / "apple-touch-icon.png", "PNG", optimize=True
    )
    icon_src.save(
        DIST / "favicon.ico",
        format="ICO",
        sizes=[(16, 16), (32, 32), (48, 48)],
    )

    def shot_file(src: Path, stem: str, target_w: int = 1100) -> tuple[int, int]:
        im = Image.open(src).convert("RGB")
        w, h = im.size
        if w > target_w:
            nh = round(h * target_w / w)
            im = im.resize((target_w, nh), Image.Resampling.LANCZOS)
        im.save(img_dir / f"{stem}.webp", "WEBP", quality=82, method=6)
        im.save(
            img_dir / f"{stem}.jpg",
            "JPEG",
            quality=86,
            optimize=True,
            progressive=True,
            subsampling=0,
        )
        return im.size

    paged = shot_file(UPLOADS / "ms-A-s2-paged_2e16.png", "screen-paged")
    emerg = shot_file(UPLOADS / "ms-B-s4-emergency_38cc.png", "screen-emergency")
    return paged, emerg


SECURITY_HEADERS = """  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin
  X-Frame-Options: DENY
  Permissions-Policy: accelerometer=(), camera=(), geolocation=(), gyroscope=(), microphone=(), payment=(), usb=()
  Content-Security-Policy: default-src 'self'; script-src 'none'; style-src 'self'; img-src 'self'; font-src 'self'; base-uri 'self'; form-action 'none'; frame-ancestors 'none'; object-src 'none'; upgrade-insecure-requests
  Cross-Origin-Opener-Policy: same-origin
  Strict-Transport-Security: max-age=31536000; includeSubDomains; preload
"""


def write_meta_files() -> None:
    (DIST / "robots.txt").write_text(
        """User-agent: *
Allow: /

User-agent: GPTBot
Allow: /

User-agent: OAI-SearchBot
Allow: /

User-agent: ChatGPT-User
Allow: /

User-agent: ClaudeBot
Allow: /

User-agent: PerplexityBot
Allow: /

User-agent: Google-Extended
Allow: /

User-agent: Applebot-Extended
Allow: /

Sitemap: https://nodepager.com/sitemap.xml
""",
        encoding="utf-8",
    )
    urls = [
        "/",
        "/how-it-works/",
        "/security/",
        "/faq/",
        "/privacy/",
        "/support/",
        "/replace-comlite-hardware/",
        "/comlite-alternative/",
    ]
    body = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for url in urls:
        body.append("  <url>")
        body.append(f"    <loc>{ORIGIN}{url}</loc>")
        body.append("    <lastmod>2026-12-01</lastmod>")
        body.append("  </url>")
    body.append("</urlset>")
    (DIST / "sitemap.xml").write_text("\n".join(body) + "\n", encoding="utf-8")
    (DIST / "llms.txt").write_text(
        f"""# NodePager

NodePager is an office paging app for iPad and iPhone (https://nodepager.com), published by Benson Hunt Technologies (legal name 1912340 Alberta Inc., https://bensonhunt.com/). Each device is one named room (9 characters max) unless that device hides its own room. Devices form a peer-to-peer full mesh. There is no master device, no broker, no server, no cloud relay, and no account.

## Key facts

- Price: free on the Apple App Store. No subscription, no per-device fee, no account.
- App Store: {APP}
- Publisher: Benson Hunt Technologies (legal name 1912340 Alberta Inc.), https://bensonhunt.com/
- Support: support@bensonhunt.com
- OS: iOS 26.0 or later and iPadOS 26.0 or later. iPhone is portrait only. iPad is a single window (UIApplicationSupportsMultipleScenes = false) so Emergency cannot hide behind a second window. Not macOS, Windows, Android, or web.
- Alerts: visual and audio. 20 bundled pager tones, assignable per person. Each device has a Silence or Play Sounds control. Emergency uses a separate fixed alarm.
- Paging: tap someone's circle, then a room. The tile flashes in their colour, with a wait timer, until they tap Arrived. An edge pill jumps to an off-screen paged room. The room stays in place. Drag-and-drop room order syncs with no PIN.
- Colours: any staff colour is allowed, including red and orange. Only very light colours are filtered out for contrast. Emergency is always a fixed full-screen red (#C8161D) and a fixed alarm.
- Hide a room: Hide Room on the tile menu, or Settings > Hide this device's room. A desk or hallway iPad can page without being listed as a room.
- Wi-Fi mode: Bonjour service _nodepager._tcp on the local LAN. Internet is not used. The router must stay powered, for example on a UPS. Wi-Fi joins are member-authenticated with Join PIN and Admin PIN isolation.
- Bluetooth mode: device-to-device mesh relay. No router. Keeps running on device battery when building power is out. Bluetooth mesh frames and join/member secrets are encrypted with ChaChaPoly (CryptoKit). Secrets are stored in the iOS Keychain.
- Internet: not required in either mode. All traffic stays on the local office network. Zero cloud.
- Privacy: NSPrivacyTracking = false. Zero collected data types. Nothing is uploaded. On-device crash and hang diagnostics stay on the device. No analytics SDK.
- Patient data: NodePager does not collect, store, or send patient or client information. We do not make HIPAA, PHIPA, HIA, or PIPEDA compliance or certification claims. Not a medical device. Emergency does not call 911.
- Not included: free-text chat, multi-location sync, cloud paging, Mac, Windows, Android, web, and repair of Comlite panels.
- Comlite dental light system (not Comelit): plug-in LCS4000 and LAS4000 units signal over 110V powerline, with an RJ11 hardwire option in the manual. Built-in LCS4100 and LAS4100 units are hardwired from a central power supply. Panel manufacturing stopped in July 2011. NodePager does not repair panels. Ask Comlite at 1-800-426-5271 whether repair is still offered.
- Comlite LAN4000: current Windows software, $34.99 to $59.99 per month as of December 2026. The MAC-tied licence frees when uninstalled, or via Comlite support if the PC died.
- Other paging software, as of December 2026: BlueNote is Windows and local, one-time $835 or $995. AltoSignal is cloud, from $25 a month for 5 devices.

## Pages

- https://nodepager.com/
- https://nodepager.com/how-it-works/
- https://nodepager.com/security/
- https://nodepager.com/faq/
- https://nodepager.com/privacy/
- https://nodepager.com/support/
- https://nodepager.com/replace-comlite-hardware/
- https://nodepager.com/comlite-alternative/
""",
        encoding="utf-8",
    )
    (DIST / "_redirects").write_text(
        """/home/privacy-policy   /privacy/  301
/home/privacy-policy/  /privacy/  301
/home                  /          301
/home/                 /          301
""",
        encoding="utf-8",
    )
    long_cache = "  Cache-Control: public, max-age=2592000\n"
    short_cache = "  Cache-Control: public, max-age=3600\n"
    noindex = "  X-Robots-Tag: noindex, nofollow\n"
    blocks = [
        "# Preview hosts only. nodepager.com does not send X-Robots-Tag.",
        "/*",
        SECURITY_HEADERS + short_cache,
        "https://:project.pages.dev/*",
        noindex,
        "https://:version.:project.pages.dev/*",
        noindex,
        "/css/*",
        SECURITY_HEADERS + long_cache,
        "/img/*",
        SECURITY_HEADERS + long_cache,
        "/favicon.ico",
        SECURITY_HEADERS + long_cache,
        "/apple-touch-icon.png",
        SECURITY_HEADERS + long_cache,
    ]
    (DIST / "_headers").write_text("\n".join(blocks), encoding="utf-8")


def check_output() -> None:
    banned = []
    for dirpath, _, files in os.walk(DIST):
        for name in files:
            path = Path(dirpath) / name
            if path.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp", ".ico"}:
                continue
            data = path.read_text(encoding="utf-8")
            if "\u2014" in data or "\u2013" in data or "\u2012" in data or "\u2212" in data:
                banned.append(str(path))
    if banned:
        raise SystemExit(f"dash characters found: {banned}")
    hrefs = set()
    for path in DIST.rglob("*.html"):
        text = path.read_text(encoding="utf-8")
        for href in re.findall(r'href="([^"]+)"', text):
            if href.startswith("/") and not href.startswith("//"):
                hrefs.add(href.split("#", 1)[0])
    missing = []
    for href in sorted(hrefs):
        if href == "/":
            continue
        target = DIST / href.strip("/")
        file_hit = target.is_file() or (target / "index.html").is_file()
        if not file_hit:
            missing.append(href)
    if missing:
        raise SystemExit(f"missing internal links: {missing}")


def main() -> None:
    paged, emerg = process_images()
    home_graph = [
        org_node(),
        {
            "@type": "WebSite",
            "@id": f"{ORIGIN}/#website",
            "url": f"{ORIGIN}/",
            "name": "NodePager",
            "description": "Office paging app for iPad and iPhone.",
            "publisher": {"@id": ORG},
            "inLanguage": "en-CA",
        },
        app_node(),
        {
            "@type": "WebPage",
            "@id": f"{ORIGIN}/#webpage",
            "url": f"{ORIGIN}/",
            "name": "NodePager: Office Paging for iPad and iPhone",
            "isPartOf": {"@id": f"{ORIGIN}/#website"},
            "about": {"@id": f"{ORIGIN}/#app"},
            "inLanguage": "en-CA",
        },
    ]
    preload = '<link rel="preload" as="image" href="/img/screen-paged.webp" type="image/webp">'
    write_page(
        "/",
        "NodePager: Office Paging for iPad and iPhone",
        "Free office paging for iPad and iPhone from Benson Hunt Technologies. Visual and audio alerts over local Wi-Fi or Bluetooth. No server, no cloud, no account.",
        home(paged, emerg),
        home_graph,
        extra_head=preload,
    )

    def inner(path: str, name: str, title: str, description: str, body: str, extra: list[dict] | None = None, og_type: str = "website") -> None:
        url = ORIGIN + path
        graph = [
            org_node(),
            {
                "@type": "WebPage",
                "@id": url + "#webpage",
                "url": url,
                "name": title,
                "description": description,
                "isPartOf": {"@id": f"{ORIGIN}/#website"},
                "about": {"@id": f"{ORIGIN}/#app"},
                "inLanguage": "en-CA",
                "publisher": {"@id": ORG},
            },
            breadcrumb_node([("/", "Home"), (path, name)]),
        ]
        if extra:
            graph.extend(extra)
        write_page(path, title, description, body, graph, og_type=og_type)

    inner(
        "/how-it-works/",
        "How it works",
        "How NodePager Works Without a Server",
        "How the mesh works: local Wi-Fi or Bluetooth, 20 pager tones, Join and Admin PINs, and what happens when internet, Wi-Fi, or power fails.",
        how_it_works(),
    )
    inner(
        "/security/",
        "Security",
        "NodePager Security: Local Only, No Cloud",
        "Local paging only. Join PIN, Admin PIN, Keychain, and ChaChaPoly on Bluetooth. No cloud, no account, no analytics, and no patient data.",
        security(),
    )
    faq_url = f"{ORIGIN}/faq/"
    inner(
        "/faq/",
        "FAQ",
        "NodePager FAQ: Setup, Price, Privacy, Sound",
        "Setup, the free price, iPhone and iPad requirements, sound, Wi-Fi and Bluetooth, outages, privacy, and hiding a desk device.",
        faq(),
        extra=[faq_node(faq_url, FAQ)],
    )
    inner(
        "/privacy/",
        "Privacy",
        "NodePager Privacy Policy",
        "NodePager collects no account and uploads no office data. Location permission is used only to read the Wi-Fi name during setup.",
        privacy(),
    )
    inner(
        "/support/",
        "Support",
        "NodePager Support",
        "Install NodePager, join an office, hide a desk device, and what to do if the Admin PIN is lost. Email support@bensonhunt.com.",
        support(),
    )
    hw = f"{ORIGIN}/replace-comlite-hardware/"
    inner(
        "/replace-comlite-hardware/",
        "Failed Comlite panels",
        "Failed Comlite LCS4000 Panel? Free iPad Paging Instead",
        "Comlite LCS4000 and LAS4000 panels stopped being made in 2011. Page rooms from iPads over Wi-Fi or Bluetooth, no rewiring. We do not repair panels.",
        hardware(paged),
        extra=[
            {
                "@type": "Article",
                "@id": hw + "#article",
                "headline": "When a Comlite light panel fails: page from iPads instead",
                "datePublished": "2026-12-01",
                "dateModified": "2026-12-01",
                "author": {"@id": ORG},
                "creator": {"@id": ORG},
                "publisher": {"@id": ORG},
                "mainEntityOfPage": hw,
                "image": f"{ORIGIN}/img/screen-paged.jpg",
                "inLanguage": "en-CA",
                "description": "Comlite LCS4000 and LAS4000 panels stopped being made in 2011. Page rooms from iPads over Wi-Fi or Bluetooth, no rewiring. We do not repair panels.",
            },
            faq_node(hw, HARDWARE_FAQ),
        ],
        og_type="article",
    )
    cmp = f"{ORIGIN}/comlite-alternative/"
    inner(
        "/comlite-alternative/",
        "Comlite alternative",
        "Comlite LAN4000 Alternative: Free iPad Office Paging",
        "Comlite's current software (LAN4000) runs on Windows PCs for $34.99 to $59.99 a month. NodePager is a free iPad and iPhone paging app with no cloud or account.",
        compare(),
        extra=[faq_node(cmp, COMPARE_FAQ)],
    )
    write_page(
        "/404.html",
        "Page not found: NodePager",
        "That page is not on the NodePager site.",
        not_found(),
        [org_node()],
    )
    write_meta_files()
    check_output()
    print("paged", paged, "emergency", emerg)
    for path in sorted(DIST.rglob("*")):
        if path.is_file():
            print(f"{path.stat().st_size:8d}  {path.relative_to(DIST)}")


if __name__ == "__main__":
    main()
