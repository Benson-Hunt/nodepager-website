#!/usr/bin/env python3
"""Generate the NodePager static site into dist/."""

from __future__ import annotations

import json
import os
import re
from html import escape
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path("/workspace")
DIST = ROOT / "dist"
UPLOADS = Path("/home/ubuntu/.cursor/projects/workspace/uploads")
ORIGIN = "https://nodepager.com"
APP = "https://apps.apple.com/ca/app/node-pager/id6759883083"
BH = "https://bensonhunt.com/"
DEV = "https://apps.apple.com/developer/benson-hunt-technologies/id6779004906"

NAV = [
    ("/how-it-works/", "How it works"),
    ("/security/", "Security"),
    ("/faq/", "FAQ"),
    ("/support/", "Support"),
]

FOOT = NAV + [
    ("/privacy/", "Privacy"),
    ("/replace-comlite-hardware/", "Comlite dental light panels"),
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
        "@id": f"{ORIGIN}/#org",
        "name": "Benson Hunt",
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
        "alternateName": "silent office paging app",
        "applicationCategory": "BusinessApplication",
        "operatingSystem": "iOS 26.0, iPadOS 26.0",
        "description": "Silent office paging app. Each iPad or iPhone is a room. Devices form a peer-to-peer mesh over local Wi-Fi or Bluetooth. No server, no cloud, no account.",
        "downloadUrl": APP,
        "installUrl": APP,
        "isAccessibleForFree": True,
        "offers": {
            "@type": "Offer",
            "price": "0",
            "priceCurrency": "USD",
            "url": APP,
        },
        "featureList": "Peer-to-peer full mesh with no master node, no broker, and no cloud relay. Local Wi-Fi via Bonjour (_nodepager._tcp) or Bluetooth mesh relay. Join PIN and Admin PIN. Room paging with a wait timer until Arrived. In-office emergency alert. No account.",
        "screenshot": [
            f"{ORIGIN}/img/screen-paged.jpg",
            f"{ORIGIN}/img/screen-emergency.jpg",
        ],
        "image": f"{ORIGIN}/img/og.png",
        "publisher": {"@id": f"{ORIGIN}/#org"},
        "creator": {"@id": f"{ORIGIN}/#org"},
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
    <p class="built">Built by <a href="{BH}" rel="noopener noreferrer">Benson Hunt</a></p>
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

    return re.sub(r'<table class="(?:cmp|cost)">.*?</table>', repl_table, body, flags=re.S)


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
  <picture>
    <source srcset="/img/{stem}.webp" type="image/webp">
    <img src="/img/{stem}.jpg" width="{width}" height="{height}" alt="{escape(alt)}"{priority} decoding="async">
  </picture>
  <figcaption>{render_inline(caption)}</figcaption>
</figure>"""


FAQ: list[tuple[str, str, str]] = [
    (
        "what-is-nodepager",
        "What is NodePager?",
        "NodePager is a silent office paging app for iPad and iPhone. Each device is one named room or location. Tap someone's circle, then tap a room, and that room flashes in their color on every device until they tap Arrived. The devices are a peer-to-peer full mesh: no master node, no broker, no server, no cloud, and no account.",
    ),
    (
        "does-nodepager-need-the-internet",
        "Does NodePager need the internet?",
        "No. Zero internet is required. At setup the office picks one local mode. Wi-Fi mode discovers peers with Bonjour, service type `_nodepager._tcp`, and never leaves the LAN. Bluetooth mode is a device-to-device mesh relay. An internet outage does not stop paging in either mode, because the internet is not on the path.",
    ),
    (
        "power-outage",
        "Does it work in a power outage?",
        "Bluetooth mesh mode keeps running on device battery alone. The router can be dark. Wi-Fi mode does not. Wi-Fi mode needs the local Wi-Fi router to stay powered, for example from a UPS. The iPads can be on battery in Wi-Fi mode, but they have no network to join if the router is off.",
    ),
    (
        "server-or-main-device",
        "Is there a server or a main device?",
        "No. Every iPad and iPhone is an equal peer in a full mesh. There is no master node, no broker, and no cloud relay. A device already on the network confirms a new member. If one device is off, the others keep paging.",
    ),
    (
        "wifi-or-bluetooth",
        "What is the difference between Wi-Fi mode and Bluetooth mode?",
        "Both are chosen at setup, and both stay inside the office. Wi-Fi mode uses Bonjour (`_nodepager._tcp`) on the local network and needs the router powered. Bluetooth mesh relay hops from device to device, does not use the router, and keeps running on battery when power is out. Neither mode uses an account, a server, or the internet.",
    ),
    (
        "how-much-does-it-cost",
        "How much does NodePager cost?",
        "Nothing. NodePager is free on the Apple App Store. There is no subscription, no per-device fee, and no account. Publisher: Benson Hunt Technologies (1912340 Alberta Inc.). You supply the iPads or iPhones.",
    ),
    (
        "which-devices",
        "Which devices does it run on?",
        "iPad and iPhone only, in portrait, on iOS 26.0 or later and iPadOS 26.0 or later. It does not run on macOS, Windows, Android, or the web. One device is one named room. A phone can be a room.",
    ),
    (
        "how-do-you-page-someone",
        "How do you page someone?",
        "Tap their circle, then tap the room. The room name is at most 9 characters, such as `OP 1` or `Lab`. That room tile and their circle flash in their color on every joined device, with a wait timer, until they tap Arrived. If the paged room is off the screen, an edge pill jumps to it. The room stays where it is in the list.",
    ),
    (
        "room-states",
        "What do the room states mean?",
        "Ready is a plain tile. Paged flashes in the person's color. Occupied or Arrived is a solid fill after they tap Arrived. A room that is on with nobody in it is amber. Hold is its own state on the tile, separate from press-and-hold on Emergency. Countdown room timers are separate from the wait timer on a page. Emergency replaces the screen with fixed red `#C8161D` and a fixed alarm.",
    ),
    (
        "what-emergency-does",
        "What does Emergency do?",
        "Press and hold Emergency (the button reads hold to alert all staff). Every joined device shows a fixed red screen, `#C8161D`, and a fixed alarm. Silence and I'm Responding are on that screen. The alert is internal to the office. It does not call 911 or a monitoring service. NodePager is not a medical device. iPad is locked to a single window (`UIApplicationSupportsMultipleScenes = false`), portrait only, so the alert cannot sit behind a split view.",
    ),
    (
        "patient-or-client-data",
        "Does any patient or client information leave the office?",
        "No. NodePager collects no patient or client data and has no server to send it to. There is no account, no analytics SDK, and no tracking SDK. Names, rooms, and pages stay on the joined devices. NodePager is not HIPAA certified and not PHIPA compliant. It is not a medical device. The fact is narrower than a certification: that data is not collected and not sent.",
    ),
    (
        "how-an-office-is-secured",
        "How is an office secured?",
        "A Join PIN is required to become a member, and a device already on the network has to confirm the join. A separate Admin PIN is required to rename rooms, remove a device, or reset a device. Day to day paging does not ask for the Admin PIN, and neither does drag-and-drop room order. PIN hashes and office secrets are stored in the iOS Keychain. CryptoKit encrypts them on the device. Bluetooth traffic is encrypted with the office key.",
    ),
    (
        "why-location",
        "Why does iOS ask for Location?",
        "Only on Wi-Fi setup, and only to read the local Wi-Fi name (the SSID). Apple gates that read on Location permission. NodePager does not read a map position, does not store a location, and does not send one anywhere. Bluetooth setup does not need the permission.",
    ),
    (
        "two-offices",
        "Can two offices in one building use it?",
        "Yes. Each office is its own Join PIN network, with its own Admin PIN. Same building, same floor, even the same Wi-Fi SSID: a different Join PIN is a different mesh. They do not see each other's rooms or people.",
    ),
    (
        "replace-a-hardware-panel",
        "Can it replace a hardware light panel?",
        "It can replace the room signal, not the wiring. Mount an iPad or iPhone where the panel was. NodePager pages over local Wi-Fi or Bluetooth, with no control box and no rewire. It does not repair a Comlite dental light system panel, the 110V powerline, or any intercom hardware, and Benson Hunt does not do that repair work. It also has no free-text chat, no Windows or Android client, and no multi-location sync. Panel failure notes are on the [Comlite dental light system page](/replace-comlite-hardware/).",
    ),
    (
        "windows-android-mac-web",
        "Does it run on Windows, Android, Mac, or the web?",
        "No. iPad and iPhone only, portrait, iOS 26.0 or later and iPadOS 26.0 or later.",
    ),
    (
        "is-there-chat",
        "Is there messaging or chat?",
        "No. You page someone to a room. There is no free-text message and no chat thread.",
    ),
    (
        "forgot-admin-pin",
        "What if we forget the Admin PIN?",
        "Benson Hunt cannot reset it. There is no account, and the PIN is never sent to us. The hash stays in the iOS Keychain on the office devices. Paging does not need the Admin PIN. Renaming rooms, removing a device, and resetting a device do. If someone still knows the PIN, enter it on a joined device. If nobody does, email [support@bensonhunt.com](mailto:support@bensonhunt.com) and say the Admin PIN is lost. Do not send patient or client information. The steps we can talk through are on the [support page](/support/).",
    ),
]

HARDWARE_FAQ: list[tuple[str, str, str]] = [
    (
        "which-panels",
        "Which Comlite dental light system panels does this cover?",
        "The wall panels still mounted in clinics: LCS4000, LAS4000, LCS4100, and LAS4100. Comlite stopped manufacturing those hardware panels in July 2011.",
    ),
    (
        "why-panels-fail",
        "Why do these panels fail on a surge strip or a 3-phase feed?",
        "They signal over the building's 110V powerline, so the electrical path is the network. A surge-protector strip filters or breaks that path. A 2-phase or 3-phase distribution splits it, which is why those installs needed an RF bridge between phases. Ultrasonic cleaners, copiers, and printers put noise on the line and corrupt a clear signal. That is powerline physics, not a setting in the panel.",
    ),
    (
        "can-we-still-get-parts",
        "Can a clinic still get parts?",
        "Not as a current product. The Comlite manual says there are no user-serviceable parts. Repair was a mail-in to the factory. The fallback now is a used panel (those boards show up on eBay) or Comlite's Windows-only software at $34.99 to $59.99 per month, checked November 2026, with the license locked to each PC's network card.",
    ),
    (
        "does-nodepager-rewire",
        "Does NodePager replace the wiring or repair the intercom?",
        "No. NodePager does not connect to the old panel, the powerline, a coupler, or an intercom. Benson Hunt does not repair that hardware. The iPads ignore the copper. Wi-Fi mode uses the office Wi-Fi you already have. Bluetooth mode does not use a router. There is no control box and no rewire.",
    ),
    (
        "cost-compared-with-comlite",
        "What does it cost next to Comlite's Windows software?",
        "NodePager is free on the App Store. No subscription and no per-device fee. Comlite's Windows software, checked November 2026, is $34.99 per month up to 6 devices, $44.99 for 7 to 15, and $59.99 for 16 or more, per office. Confirm the current price with Comlite before you buy. A 30-day trial is listed on their site, and a one-time license is listed as contact them.",
    ),
]

COMPARE_FAQ: list[tuple[str, str, str]] = [
    (
        "is-nodepager-an-alternative",
        "Is NodePager a Comlite dental light system alternative?",
        "For room paging on iPad and iPhone, yes. Comlite's current software runs on Windows at $34.99 to $59.99 per month (checked November 2026) and the license is locked to each PC's network card. NodePager is free, native on iPad and iPhone, and the mesh is local Wi-Fi or Bluetooth with no cloud and no account. It does not run on Windows, and it does not repair Comlite panels.",
    ),
    (
        "old-panels",
        "Does NodePager work with LCS4000 or LAS4000 panels?",
        "No. It does not speak to Comlite dental light system hardware, and it does not ride the 110V powerline. You put an iPad or iPhone in the room and page on that screen. The failed panel can stay dark or come off the wall.",
    ),
    (
        "internet-down",
        "What happens when the internet is down?",
        "NodePager keeps paging. Internet is not used. Wi-Fi mode still needs the local router powered. Bluetooth mesh mode does not use the router and runs on device battery. For the Comlite Windows software, confirm current network requirements with Comlite. The old panels did not use the internet. They used the powerline.",
    ),
    (
        "when-stay-with-comlite",
        "When should an office stay with Comlite?",
        "Stay if the rooms are Windows PCs and you want them to stay Windows PCs. Stay if you want Comlite's own trial and support for that Windows product. Stay if you do not have iPads or iPhones on iOS 26 or iPadOS 26. Repairing a live powerline is an electrician's job, not a software install, and not a Benson Hunt service.",
    ),
    (
        "does-either-call-911",
        "Does either product call 911?",
        "NodePager does not. Emergency is a fixed red screen and a fixed alarm on the devices that joined the office. It is not a medical device and not a monitoring service. Do not assume a Comlite panel or the Windows software dials out. Check with Comlite.",
    ),
]


def home(paged: tuple[int, int], emerg: tuple[int, int]) -> str:
    pw, ph = paged
    ew, eh = emerg
    paged_fig = shot(
        "screen-paged",
        pw,
        ph,
        "NodePager on an iPad named OPA. Three iPads are connected. Ann is paged to OPC: the tile is her blue, the wait timer reads 0:01, and Arrived is on the tile. OPA and OPB are ready. Bo is the other person.",
        "OPC paged for Ann. Wait timer running. Arrived ends the page. OPA and OPB stay ready.",
        eager=True,
    )
    emerg_fig = shot(
        "screen-emergency",
        ew,
        eh,
        "NodePager emergency on an iPad named OPB. A red full-screen alert reads EMERGENCY for room OPA, with Silence and I'm Responding. The office board is dimmed behind it.",
        "Fixed red screen, fixed alarm, on every joined device. Silence and I'm Responding sit on the alert. It does not call 911.",
    )
    return f"""
<div class="hero">
  <div>
    <p class="kicker">NodePager / silent office paging app</p>
    <h1>Silent office paging on the iPads you already have</h1>
    <p>NodePager is a silent office paging app. Each iPad or iPhone is one named room. Tap someone's circle, then tap a room. That room flashes in their color on every device until they tap Arrived.</p>
    <p>The devices are a peer-to-peer full mesh. No master node, no broker, no server, no cloud relay, no account.</p>
    <p class="cta-row"><a class="cta" href="{APP}" rel="noopener noreferrer">Free on the App Store</a></p>
    <p class="fine">iOS 26.0 or later. iPadOS 26.0 or later. Portrait only. No subscription, no per-device fee.</p>
  </div>
  {paged_fig}
</div>

<section class="block" aria-labelledby="how">
  <p class="idx" id="how">01</p>
  <h2>How a page works</h2>
  <ol class="steps">
    <li><p>Name the device. Every iPad or iPhone is one room or location, up to 9 characters. <code>OP 1</code> and <code>Lab</code> both fit. A phone can be a room.</p></li>
    <li><p>Tap someone's circle, then tap the room. A person is a name and a color. Luminance is checked so the initial stays readable on that color.</p></li>
    <li><p>The room tile and their circle flash in that color on every device. A wait timer runs. They tap Arrived and the tile goes solid. If the room is off the screen, an edge pill jumps to it. The room stays put in the list.</p></li>
  </ol>
  <p>Drag a room to change the order. The order syncs to every device. Reordering does not ask for a PIN.</p>
</section>

<section class="block" aria-labelledby="network">
  <p class="idx" id="network">02</p>
  <h2>No server, no cloud, no account</h2>
  <div class="split wide">
    <div>
      <p>Two local modes, chosen at setup. Internet is not used in either one.</p>
      <p><strong>Local Wi-Fi.</strong> Bonjour, service type <code>_nodepager._tcp</code>. Devices advertise and browse on the LAN. The router has to stay powered. If the uplink to the internet dies and the access point stays up, paging does not notice.</p>
      <p><strong>Bluetooth mesh relay.</strong> Device to device. No access point. In a power outage the iPads and iPhones keep paging on battery. Wi-Fi mode cannot do that.</p>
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
broker     none
cloud      none</code></pre>
      <p><a href="/how-it-works/">How the mesh behaves when Wi-Fi, internet, or power fails</a></p>
    </div>
    <dl class="spec">
      <dt>Topology</dt>
      <dd>Full mesh. Equal peers. No master node.</dd>
      <dt>Discovery</dt>
      <dd>Bonjour <code>_nodepager._tcp</code>, or Bluetooth relay.</dd>
      <dt>Internet</dt>
      <dd>Not used. Not required.</dd>
      <dt>Account</dt>
      <dd>None. No sign-up.</dd>
      <dt>Price</dt>
      <dd>0. Free on the App Store.</dd>
      <dt>OS</dt>
      <dd>iOS 26.0+ and iPadOS 26.0+. Portrait only. Not macOS, Windows, Android, or web.</dd>
      <dt>Join</dt>
      <dd>Join PIN, confirmed by a member already on the mesh.</dd>
      <dt>Admin</dt>
      <dd>Separate Admin PIN. Rename, remove, reset.</dd>
      <dt>Secrets</dt>
      <dd>iOS Keychain. CryptoKit on the device.</dd>
      <dt>Publisher</dt>
      <dd>Benson Hunt Technologies (1912340 Alberta Inc.)</dd>
    </dl>
  </div>
</section>

<section class="block" aria-labelledby="states">
  <p class="idx" id="states">03</p>
  <h2>Room states</h2>
  <dl class="states">
    <dt><i class="chip chip-ready" aria-hidden="true"></i>Ready</dt>
    <dd>Plain tile. Nobody has been paged there.</dd>
    <dt>Paged</dt>
    <dd>Flashing, in the person's color, with a wait timer. Their circle flashes too.</dd>
    <dt>Occupied / Arrived</dt>
    <dd>Solid fill. Tapping Arrived ends the flashing page.</dd>
    <dt><i class="chip chip-amber" aria-hidden="true"></i>On, nobody in it</dt>
    <dd>Amber. The room is on and empty.</dd>
    <dt>Hold</dt>
    <dd>A hold state on the room. Separate from press-and-hold on Emergency.</dd>
    <dt>Room timer</dt>
    <dd>A countdown on the room. Separate from the wait timer on a page.</dd>
    <dt><i class="chip chip-emergency" aria-hidden="true"></i>Emergency</dt>
    <dd>Fixed red <code>#C8161D</code> and a fixed alarm, on every joined device.</dd>
  </dl>
</section>

<section class="block" aria-labelledby="emergency">
  <p class="idx" id="emergency">04</p>
  <h2>Emergency stays in the office</h2>
  <div class="split">
    <div>
      <p>Press and hold Emergency. The control reads hold to alert all staff. Every joined iPad and iPhone shows a fixed red screen and plays a fixed alarm. Silence and I'm Responding are on that screen.</p>
      <p>The alert does not call 911, a monitoring center, or anyone outside this mesh. NodePager is not a medical device.</p>
      <p>iPad is locked to one window: <code>UIApplicationSupportsMultipleScenes = false</code>. Portrait only. The red screen cannot hide behind a Split View pane, because there is no second scene.</p>
      <p>Colors on a normal page are the person's color, and the app checks luminance so the letter stays readable. Emergency red is not a staff color. It does not change.</p>
    </div>
    {emerg_fig}
  </div>
</section>

<section class="block" aria-labelledby="questions">
  <p class="idx" id="questions">05</p>
  <h2>Five questions</h2>
  <h3>What is NodePager?</h3>
  <p>A silent office paging app. Each device is a room. The rooms page each other directly. <a href="/faq/#what-is-nodepager">Full answer</a></p>
  <h3>Does it need the internet?</h3>
  <p>No. Bonjour on the LAN, or Bluetooth relay. The internet is not on the path. <a href="/faq/#does-nodepager-need-the-internet">Full answer</a></p>
  <h3>What about a power outage?</h3>
  <p>Bluetooth mesh runs on battery. Wi-Fi mode needs the router powered. <a href="/faq/#power-outage">Full answer</a></p>
  <h3>What does it cost?</h3>
  <p>Free on the App Store. No subscription, no per-device fee, no account. <a href="/faq/#how-much-does-it-cost">Full answer</a></p>
  <h3>What does Emergency call?</h3>
  <p>Nothing outside the office. It does not contact 911. <a href="/faq/#what-emergency-does">Full answer</a></p>
  <p><a href="/faq/">All questions</a></p>
</section>

<section class="block" aria-labelledby="offices">
  <p class="idx" id="offices">06</p>
  <h2>Offices with rooms</h2>
  <p>Dental, medical, eye care, vet, and any other office that has more than one room. The app does not change by trade. You page someone to a room.</p>
  <p>There is no chart, no image store, and no client file in the product. Those records do not belong here, and there is nowhere to put them.</p>
</section>

<section class="block" aria-labelledby="panels">
  <p class="idx" id="panels">07</p>
  <h2>Replacing a wall panel</h2>
  <p>If a hardware light panel has failed, two notes go into the specifics. NodePager does not repair old wiring or intercom hardware.</p>
  <ul>
    <li><a href="/replace-comlite-hardware/">Comlite dental light system panels (LCS4000, LAS4000, LCS4100, LAS4100), and why the 110V signal dies</a></li>
    <li><a href="/comlite-alternative/">Comlite alternative: Windows software beside NodePager</a></li>
  </ul>
</section>
"""


def how_it_works() -> str:
    trail = [("/", "Home"), ("/how-it-works/", "How it works")]
    return f"""
{crumbs_html(trail)}
<header class="page-head">
  <h1>How NodePager works without a server or the internet</h1>
  <p>NodePager is a silent office paging app. The iPads and iPhones in one office are equal peers. They find each other and carry pages themselves. There is no master node, no broker, no server, and no cloud relay.</p>
</header>

<section class="block" aria-labelledby="mesh">
  <h2 id="mesh">Full mesh, no main device</h2>
  <p>Any device already on the network can confirm a new member. Join is member-verified. There is no box you have to keep awake, and no PC that "is the system." If one iPad is powered off, the rest keep paging.</p>
  <pre tabindex="0"><code>full mesh, no master, no broker

+--------+    +--------+
| room A |----| room B |
+--------+    +--------+
    |             |
+--------+    +--------+
| room C |----| room D |
+--------+    +--------+

Wi-Fi      Bonjour _nodepager._tcp
Bluetooth  each device relays
cloud      none</code></pre>
  <p>Room names are short on purpose: 9 characters, so <code>OP 1</code> and <code>Lab</code> fit on the tile. Drag tiles to reorder. The order syncs to every peer. That sync does not ask for a PIN.</p>
</section>

<section class="block" aria-labelledby="wifi">
  <h2 id="wifi">Local Wi-Fi, Bonjour</h2>
  <p>Wi-Fi mode advertises DNS-SD service type <code>_nodepager._tcp</code>. Each device browses for that type, connects to the peers it finds, and exchanges pages on the LAN. Traffic does not go to a vendor network, because there isn't one.</p>
  <p>This mode needs the local Wi-Fi router powered. The internet uplink can be unplugged. The access point cannot. In a building power cut, Wi-Fi paging stops unless that router is on a UPS or another backup feed. Battery in the iPad does not replace the access point.</p>
  <p>During Wi-Fi setup, iOS asks for Location permission. That permission is used only to read the SSID. It is not a map fix, and it is not stored. Detail is on the <a href="/privacy/">privacy policy</a> and in the <a href="/faq/#why-location">FAQ</a>.</p>
  <p>Honest limit: other machines on the same Wi-Fi can see that NodePager is running, and can see the room names the service announces. They do not get page content unless they join the office with the Join PIN and a member confirms them. This is not an invisible protocol. It is a local one.</p>
</section>

<section class="block" aria-labelledby="bt">
  <h2 id="bt">Bluetooth mesh relay</h2>
  <p>Bluetooth mode does not use the access point. Each iPad or iPhone relays to peers in radio range, so a page can cross the office hop by hop. No Wi-Fi, no router, no Ethernet.</p>
  <p>That is the power-outage path. Building power can be out, the router can be dark, and the devices keep paging on their own batteries.</p>
  <p>People nearby can see the Bluetooth office name. Page content stays on joined devices. Bluetooth traffic is encrypted with the office key, which lives in the iOS Keychain with the PIN hashes. CryptoKit does that encryption on the device.</p>
</section>

<section class="block" aria-labelledby="outages">
  <h2 id="outages">Internet, Wi-Fi, and power</h2>
  <div class="table-scroll" tabindex="0" role="region" aria-label="Outage behavior">
    <table class="fit">
      <caption>What keeps paging. Wi-Fi mode and Bluetooth mode are different.</caption>
      <thead>
        <tr>
          <th scope="col">Condition</th>
          <th scope="col">Wi-Fi mode</th>
          <th scope="col">Bluetooth mode</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <th scope="row">Internet out</th>
          <td>Paging continues. Internet is not used.</td>
          <td>Paging continues. Internet is not used.</td>
        </tr>
        <tr>
          <th scope="row">Router off, or Wi-Fi dead</th>
          <td>Paging stops. There is no LAN to join.</td>
          <td>Paging continues. Bluetooth does not use the router.</td>
        </tr>
        <tr>
          <th scope="row">Building power out</th>
          <td>Stops, unless the router has its own power.</td>
          <td>Continues on device battery.</td>
        </tr>
        <tr>
          <th scope="row">One device off</th>
          <td>The rest of the mesh keeps going.</td>
          <td>The rest of the mesh keeps going.</td>
        </tr>
      </tbody>
    </table>
  </div>
</section>

<section class="block" aria-labelledby="pins">
  <h2 id="pins">Join PIN and Admin PIN</h2>
  <p>They are different secrets.</p>
  <dl class="spec">
    <dt>Join PIN</dt>
    <dd>Required to become a member. A device already in the office confirms the new one. Two offices do not share a Join PIN unless someone types the same one on purpose.</dd>
    <dt>Admin PIN</dt>
    <dd>Rename rooms, remove a device, reset a device. Paging does not ask for it. Reordering rooms does not ask for it.</dd>
    <dt>Storage</dt>
    <dd>PIN hashes and office secrets in the iOS Keychain. CryptoKit encrypts them locally. Benson Hunt never receives the PIN. There is no reset email, because there is no account.</dd>
  </dl>
  <p>Write both PINs down and keep them in the office. If the Admin PIN is lost, start with the <a href="/support/#forgot-admin-pin">Forgot Admin PIN</a> note. We cannot look it up.</p>
</section>

<section class="block" aria-labelledby="isolate">
  <h2 id="isolate">Two offices, one building</h2>
  <p>Each office creates its own network. A clinic and a lab on the same floor can sit on the same Wi-Fi SSID and still be two meshes, because the Join PIN is the boundary, not the SSID. They do not see each other's rooms or people.</p>
  <p>There is no multi-location sync. A second site is a second network, on its own devices, with its own PINs. NodePager will not bridge them through a cloud, because it has no cloud.</p>
</section>

<section class="block" aria-labelledby="page-path">
  <h2 id="page-path">What a page does</h2>
  <p>Tap someone's circle, then tap a room. Every peer shows that room flashing in their color, with a wait timer, until Arrived. Their circle flashes too. An edge pill points at a paged room that has scrolled off the screen. The room does not jump in the order. You set the order by dragging, and that is the order that syncs.</p>
  <p>Staff color is luminance-checked so the initial stays readable on the fill. Emergency ignores staff color: the screen is fixed <code>#C8161D</code>.</p>
  <p>The single-window lock (<code>UIApplicationSupportsMultipleScenes = false</code>) matters here. Portrait, one scene. An emergency screen is the screen, not a window parked behind Split View.</p>
</section>

<section class="block" aria-labelledby="not">
  <h2 id="not">What it will not do</h2>
  <ul>
    <li>No macOS, Windows, Android, or web client.</li>
    <li>No paging in from outside the office. No cloud relay.</li>
    <li>No free-text chat.</li>
    <li>No sync of several sites into one directory.</li>
    <li>No repair of wired light panels or intercoms.</li>
  </ul>
  <p>Security properties are on the <a href="/security/">security page</a>. Short answers are on the <a href="/faq/">FAQ</a>.</p>
</section>
"""


def security() -> str:
    trail = [("/", "Home"), ("/security/", "Security")]
    return f"""
{crumbs_html(trail)}
<header class="page-head">
  <h1>What stays in your office</h1>
  <p>All of it. NodePager is a silent office paging app with no server on the path. The mesh is the office's own iPads and iPhones. Nothing about a page is uploaded, because there is nowhere to upload it.</p>
</header>

<section class="block" aria-labelledby="arch">
  <h2 id="arch">Local only</h2>
  <pre tabindex="0"><code>device &lt;-&gt; device &lt;-&gt; device

Wi-Fi:     Bonjour _nodepager._tcp
Bluetooth: mesh relay, office key
cloud hop: none
account:   none
analytics: none</code></pre>
  <p>The marketing site you are reading is static hosting. It is not part of paging. The app does not send office data here.</p>
</section>

<section class="block" aria-labelledby="keys">
  <h2 id="keys">PINs, Keychain, CryptoKit</h2>
  <ul>
    <li>Join PIN and Admin PIN are different secrets. Members confirm a join. Admin is for rename, remove, and reset.</li>
    <li>PIN hashes and office secrets are stored in the iOS Keychain.</li>
    <li>CryptoKit encrypts that material on the device.</li>
    <li>Bluetooth traffic is encrypted with the office key.</li>
    <li>Benson Hunt does not receive the PIN, the hash, the rooms, or the pages. There is no account that could hold them.</li>
  </ul>
  <p>Drag-and-drop room order syncs with no PIN. That is deliberate. Order is not an admin action.</p>
</section>

<section class="block" aria-labelledby="observe">
  <h2 id="observe">What a neighbor can see</h2>
  <p>Do not describe this as invisible.</p>
  <ul>
    <li>On Wi-Fi, other machines on the LAN can see that the app is running and can see the room names announced over Bonjour (<code>_nodepager._tcp</code>).</li>
    <li>Nearby, a Bluetooth observer can see the office name.</li>
  </ul>
  <p>Page content and the names of people are not that announcement. They stay on devices that joined with the Join PIN and were confirmed by a member. Nothing in that set is sent to Benson Hunt.</p>
</section>

<section class="block" aria-labelledby="collect">
  <h2 id="collect">What is not collected</h2>
  <p>No account, no email signup inside the app, no analytics SDK, no advertising SDK, no tracking SDK. Alerts are made on the device. There is no push service in the path.</p>
  <p>No patient or client data is collected or sent anywhere. The app has no field for a chart, a file number, or a clinical note, and no server that could store one.</p>
  <p>NodePager is not HIPAA certified. It is not PHIPA compliant. Those are the wrong words for this product. It is also not a medical device. The accurate line is the one above: that data is not collected.</p>
</section>

<section class="block" aria-labelledby="readability">
  <h2 id="readability">Readable colors, one window</h2>
  <p>A person's color is luminance-checked so the initial on the circle stays readable against the fill. Emergency does not use a staff color. The screen is fixed <code>#C8161D</code>, and the alarm is fixed.</p>
  <p><code>UIApplicationSupportsMultipleScenes = false</code>. One scene, portrait only. Emergency cannot be covered by a second window, because iPad is not allowed to open one. Silence and I'm Responding are on the alert itself. The alert does not dial, text, or notify anyone outside the joined devices. It does not contact 911.</p>
</section>

<section class="block" aria-labelledby="isolate">
  <h2 id="isolate">Offices do not share a mesh by accident</h2>
  <p>Isolation is the Join PIN. Two suites in one building, even on one SSID, stay apart when the PINs differ. There is no directory of offices at Benson Hunt that could merge them.</p>
  <p>The full wording is the <a href="/privacy/">privacy policy</a>. Outage behavior is on <a href="/how-it-works/">how it works</a>.</p>
</section>
"""


def faq() -> str:
    trail = [("/", "Home"), ("/faq/", "FAQ")]
    return f"""
{crumbs_html(trail)}
<header class="page-head">
  <h1>NodePager questions, answered</h1>
  <p>Short answers for setup, price, devices, Wi-Fi and Bluetooth, outages, privacy, and hardware light panels. NodePager is a silent office paging app. Each iPad or iPhone is a room.</p>
</header>
<section class="block">
{faq_html(FAQ)}
</section>
"""


def privacy() -> str:
    trail = [("/", "Home"), ("/privacy/", "Privacy")]
    return f"""
{crumbs_html(trail)}
<header class="page-head">
  <h1>Privacy policy</h1>
  <p class="byline">Last updated <time datetime="2026-12-01">1 December 2026</time></p>
  <p>This policy covers the NodePager app and the website at nodepager.com. NodePager is a silent office paging app published by Benson Hunt Technologies (1912340 Alberta Inc.).</p>
</header>

<section class="block" aria-labelledby="who">
  <h2 id="who">Who we are</h2>
  <p>Benson Hunt Technologies, legal name 1912340 Alberta Inc. Support: <a href="mailto:support@bensonhunt.com">support@bensonhunt.com</a>. Company site: <a href="{BH}" rel="noopener noreferrer">bensonhunt.com</a>.</p>
</section>

<section class="block" aria-labelledby="short">
  <h2 id="short">The short version</h2>
  <p>The app has no server and no account. We do not collect office data. The app does not send office data to us. Pages move between the iPads and iPhones that joined your office, over local Wi-Fi or Bluetooth, and stop there.</p>
</section>

<section class="block" aria-labelledby="local">
  <h2 id="local">What stays on the devices</h2>
  <p>Room names, people's names, colors, room order, and page state live on the joined devices. You can delete them by leaving the network on those devices. We never receive a copy.</p>
  <ul>
    <li>Join PIN and Admin PIN are stored as hashes, with the office secrets, in the iOS Keychain.</li>
    <li>CryptoKit encrypts that material on the device.</li>
    <li>Bluetooth traffic is encrypted with the office key.</li>
    <li>Alerts are generated on the device. NodePager does not use a push notification service.</li>
  </ul>
  <p>A person in the app is a name and a color. The app does not ask for a job title, a payroll record, or anything of that kind.</p>
</section>

<section class="block" aria-labelledby="not">
  <h2 id="not">What the app does not collect</h2>
  <p>The app does not collect, and does not send to us:</p>
  <ul>
    <li>patient, client, or chart data (there is no field for it)</li>
    <li>pages, room names, or people's names</li>
    <li>PINs or PIN hashes</li>
    <li>a location</li>
    <li>analytics events, advertising identifiers, or data for a tracking SDK</li>
  </ul>
  <p>There is no analytics SDK and no third-party tracking SDK in the app.</p>
  <p>NodePager is not a medical device. Emergency is an on-screen alarm for the devices in the office. It does not contact 911. NodePager is not HIPAA certified and not PHIPA compliant. We do not claim those certifications. The privacy property is that patient and client data is not collected and not sent.</p>
</section>

<section class="block" aria-labelledby="location">
  <h2 id="location">Why iOS asks for Location</h2>
  <p>On Wi-Fi setup only, iOS asks for Location permission. NodePager uses it for one read: the name of the local Wi-Fi network, the SSID. Apple requires Location permission before an app can read that name.</p>
  <p>The app does not read GPS coordinates, does not store a location, and does not send a location anywhere. Bluetooth setup does not need this permission. If you deny it, Wi-Fi setup cannot show the SSID. Bluetooth mode does not ask.</p>
</section>

<section class="block" aria-labelledby="neighbors">
  <h2 id="neighbors">What other devices can already see</h2>
  <p>We do not claim the app is invisible on the local network.</p>
  <ul>
    <li>Devices on the same Wi-Fi can see that NodePager is running, and can see the room names it announces with Bonjour (<code>_nodepager._tcp</code>).</li>
    <li>People nearby can see a Bluetooth office's name.</li>
  </ul>
  <p>That is discovery, not a copy of your pages. Page content is not sent to Benson Hunt and not sent to a cloud. Joining the office still takes the Join PIN and a member confirm.</p>
</section>

<section class="block" aria-labelledby="site">
  <h2 id="site">This website</h2>
  <p>nodepager.com is a set of static files. The pages set no analytics cookie and load no third-party script. The host may keep ordinary connection logs, such as IP address, user agent, and the URL requested, in order to serve and protect the site. Those logs are not joined to anything from the app. The app does not send office data to this website.</p>
  <p>The old address <code>/home/privacy-policy</code> redirects here.</p>
</section>

<section class="block" aria-labelledby="contact">
  <h2 id="contact">Contact</h2>
  <p>Questions about this policy: <a href="mailto:support@bensonhunt.com">support@bensonhunt.com</a>. If the policy changes, the date at the top changes. Please do not send patient or client information. We do not want it, and the product has no place for it.</p>
</section>
"""


def support() -> str:
    trail = [("/", "Home"), ("/support/", "Support")]
    return f"""
{crumbs_html(trail)}
<header class="page-head">
  <h1>Support</h1>
  <p>Email <a href="mailto:support@bensonhunt.com">support@bensonhunt.com</a>. There is no remote login. NodePager is a silent office paging app with no account, so we cannot see your office, your rooms, or your PINs.</p>
</header>

<section class="block" aria-labelledby="start">
  <h2 id="start">Getting started</h2>
  <ol>
    <li><p>Install NodePager from the <a href="{APP}" rel="noopener noreferrer">App Store</a> on each iPad or iPhone. You need iOS 26.0 or later, or iPadOS 26.0 or later. Portrait only. It does not run on Mac, Windows, Android, or the web.</p></li>
    <li><p>On the first device, create the office and choose the mode: Local Wi-Fi (Bonjour, <code>_nodepager._tcp</code>) or Bluetooth mesh relay. The whole office uses that mode.</p></li>
    <li><p>Set a Join PIN and a different Admin PIN. Write both down and keep them in the office. We cannot look them up later.</p></li>
    <li><p>Name the device as a room or location, up to 9 characters. <code>OP 1</code> and <code>Lab</code> are the sort of names that fit.</p></li>
    <li><p>Add each person (the control is Add Staff). A person is a name and a color. The color is luminance-checked so the initial stays readable.</p></li>
    <li><p>On each other device, join with the Join PIN. A device that is already a member confirms the new one.</p></li>
    <li><p>To page: tap someone's circle, then tap a room. The tile flashes in their color on every device, with a wait timer, until they tap Arrived. An edge pill jumps to a paged room that is off the screen.</p></li>
    <li><p>Drag rooms to reorder. The order syncs to every device. No PIN.</p></li>
  </ol>
  <p>The Admin PIN is for renaming rooms, removing a device, or resetting a device. It is not part of a normal page.</p>
  <p>If Wi-Fi setup asks for Location, that read is the SSID only. See the <a href="/privacy/#location">privacy policy</a>.</p>
</section>

<section class="block" aria-labelledby="forgot-admin-pin">
  <h2 id="forgot-admin-pin">Forgot Admin PIN</h2>
  <p>There is no remote reset. The Admin PIN is not stored at Benson Hunt. The hash is in the iOS Keychain on the office devices. CryptoKit encrypted it there. We do not have a copy, and we cannot mint a new one from outside.</p>
  <ul>
    <li>Paging still works. The Admin PIN is not on the paging path.</li>
    <li>Renaming a room, removing a device, and resetting a device do need it.</li>
    <li>If someone in the office still knows the PIN, enter it on a joined device for those actions.</li>
    <li>If the PIN is gone, do not send it "just in case" and do not send patient or client names. Email <a href="mailto:support@bensonhunt.com">support@bensonhunt.com</a> and say the Admin PIN is lost. Tell us Wi-Fi or Bluetooth, and whether you still have a device that is joined. We will reply with the local options for that case. We cannot recover the old PIN.</li>
  </ul>
</section>

<section class="block" aria-labelledby="write">
  <h2 id="write">What to include in an email</h2>
  <ul>
    <li>Wi-Fi mode or Bluetooth mode.</li>
    <li>iOS or iPadOS version.</li>
    <li>What you expected, and what the screen shows.</li>
    <li>How many devices are joined.</li>
  </ul>
  <p>Leave out patient and client details. They are not useful for an app that does not store them.</p>
  <p>Related: <a href="/how-it-works/">how it works</a>, <a href="/security/">security</a>, <a href="/faq/">FAQ</a>.</p>
</section>
"""


def hardware(paged: tuple[int, int]) -> str:
    trail = [("/", "Home"), ("/replace-comlite-hardware/", "Comlite dental light panels")]
    pw, ph = paged
    fig = shot(
        "screen-paged",
        pw,
        ph,
        "NodePager on an iPad named OPA. Three iPads are connected. Ann is paged to OPC: the tile is her blue, the wait timer reads 0:01, and Arrived is on the tile.",
        "The room signal, on an iPad: OPC paged for Ann, timer running, Arrived on the tile.",
    )
    return f"""
{crumbs_html(trail)}
<article>
<header class="page-head">
  <h1>Replacing a failed Comlite dental light system panel</h1>
  <p class="byline">Benson Hunt, <time datetime="2026-12-01">1 December 2026</time></p>
  <p>Comlite stopped manufacturing dental light system wall panels in July 2011. If an LCS4000, LAS4000, LCS4100, or LAS4100 has failed, clinics usually end up with a used board or with Comlite's Windows software. NodePager is a third path: free room paging on iPads and iPhones, over local Wi-Fi or Bluetooth.</p>
  <p>NodePager is software on those devices. It does not repair Comlite wiring, panels, powerline couplers, or intercom hardware. Benson Hunt does not service those parts.</p>
  <div class="callout warn">
    <p>The full name matters. This page is about the Comlite dental light system, the room-light panels and the later Windows software. It is not about Comelit, which is a different company and a different product.</p>
  </div>
</header>

<section class="block" aria-labelledby="hardware">
  <h2 id="hardware">What the hardware was</h2>
  <p>The Comlite dental light system put a wall panel in each room. The panel was the indicator: a light that told someone which room needed them. Model numbers still on clinic walls include LCS4000, LAS4000, LCS4100, and LAS4100.</p>
  <p>Manufacturing of those panels stopped in July 2011. The manual tells the owner there are no user-serviceable parts. The repair path was a mail-in to the factory. That is not a way to get a working panel in a clinic this week.</p>
</section>

<section class="block" aria-labelledby="why">
  <h2 id="why">Why the 110V signal dies</h2>
  <p>These panels signal over the building's 110V powerline. The message rides the same copper as the power. That works when the electrical path is simple and quiet. A modern clinic is neither.</p>
  <ol>
    <li><p><strong>Surge-protector strips.</strong> A strip exists to filter spikes. The powerline signal is a spike the strip is happy to blunt. Panels plugged in downstream stop hearing the system, or the system stops hearing them. Staff then "fix" it by moving the plug to the wall, which is how you find out the strip was the network.</p></li>
    <li><p><strong>2-phase and 3-phase circuits.</strong> The signal has to be able to cross from the panel to the other panels. Split phases and three-phase distribution break that path. The documented workaround is an RF bridge between the phases: more hardware, usually in the electrical room, coupling phases the powerline carrier cannot cross on its own.</p></li>
    <li><p><strong>Line noise.</strong> Ultrasonic cleaners, copiers, and printers dump noise onto the branch. This is not an IP network with a retry counter you can read. Noise corrupts a clear on or off. Rooms light at the wrong time, or not at all, and the panel has no log that would tell you which load did it.</p></li>
  </ol>
  <p>None of this is a software bug in the panel. It is what 110V signaling does in a building full of switch-mode supplies. A replacement board from the same era inherits the same copper.</p>
  <pre tabindex="0"><code>COMLITE DENTAL LIGHT SYSTEM
110V powerline is the network

panel ==== panel ==== panel
surge strip breaks the path
2-phase / 3-phase: RF bridge
ultrasonic, copier, printer
no user-serviceable parts
manufacturing stopped July 2011

NODEPAGER
iPad -- Bonjour _nodepager._tcp
  or Bluetooth mesh relay
no powerline, no control box
no NIC license, no monthly fee</code></pre>
</section>

<section class="block" aria-labelledby="now">
  <h2 id="now">What clinics do now</h2>
  <p><strong>Used panels.</strong> The boards that still exist, LCS4000 and LAS4000 included, circulate as used parts. eBay is where they show up. You are buying a used assembly for a system that has not been manufactured since July 2011, with no user-serviceable parts, and you still have the powerline, the surge strips, and the phase problem.</p>
  <p><strong>Comlite's Windows software.</strong> The current product runs on Windows PCs and Windows tablets. Public pricing, checked November 2026: $34.99 per month up to 6 devices, $44.99 for 7 to 15, and $59.99 for 16 or more, per office. A 30-day trial is listed. A one-time license is listed as contact them. The license is locked to each PC's network card. Replace the NIC, or replace the PC, and that seat is a licensing problem. There is no iPad app in that product.</p>
  <p>Confirm those Windows terms on Comlite's own site before you buy. A vendor can change a price. The November 2026 check is the one this page uses.</p>
</section>

<section class="block" aria-labelledby="cousins">
  <h2 id="cousins">Same age of wiring, other names</h2>
  <p>Theta Col-R-Lite is the same class of problem: a wired room-light system aging out of its parts. Simplified Systems' The Communicator is in that class too, with 24V and 28V bulbs that are now hard to find. NodePager does not repair those either. Benson Hunt does not stock the bulbs and does not pull the cable. The software shape is the same only in the sense that a device in the room, on Wi-Fi or Bluetooth, is no longer using that wire.</p>
</section>

<section class="block" aria-labelledby="instead">
  <h2 id="instead">What NodePager uses instead</h2>
  <div class="split">
    <div>
      <p>A wall-mounted iPad, or an iPhone, is the room. NodePager is free on the <a href="{APP}" rel="noopener noreferrer">App Store</a>. No subscription, no per-device fee, no account. Portrait only. iOS 26.0 or later, iPadOS 26.0 or later.</p>
      <p>The network is a peer-to-peer full mesh. No master node, no broker, no control box. Local Wi-Fi uses Bonjour, service <code>_nodepager._tcp</code>. Bluetooth mesh relay is device to device and keeps running on battery when the router or the building power is out. Wi-Fi mode still needs the router powered. Internet is not used in either mode.</p>
      <p>There is no rewire, and no connection to the old panel. The panel can stay on the wall, dark, or it can come down. NodePager does not talk to it.</p>
      <p>Paging is the same as any other office: tap someone's circle, tap a room, the tile flashes in their color with a wait timer until Arrived. Emergency is a fixed red screen (<code>#C8161D</code>) and a fixed alarm on every joined device. It is internal. It does not call 911. NodePager is not a medical device. One window only (<code>UIApplicationSupportsMultipleScenes = false</code>), so the alert is the screen.</p>
    </div>
    {fig}
  </div>
</section>

<section class="block" aria-labelledby="cost">
  <h2 id="cost">Cost, on one table</h2>
  <div class="table-scroll" tabindex="0" role="region" aria-label="Cost comparison">
    <table class="cost">
      <colgroup><col class="c-label"><col><col><col></colgroup>
      <caption>Failed Comlite dental light system panel, Comlite Windows software (checked November 2026), and NodePager.</caption>
      <thead>
        <tr>
          <th scope="col"></th>
          <th scope="col">Used panel</th>
          <th scope="col">Comlite Windows software</th>
          <th scope="col">NodePager</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <th scope="row">Ongoing fee</th>
          <td>Whatever a used board costs, when you can find one</td>
          <td>$34.99 to $59.99 per month</td>
          <td>$0</td>
        </tr>
        <tr>
          <th scope="row">Network</th>
          <td>The existing 110V powerline</td>
          <td>LAN to each Windows PC</td>
          <td>Existing Wi-Fi, or Bluetooth with no router</td>
        </tr>
        <tr>
          <th scope="row">Locked to</th>
          <td>That panel model</td>
          <td>Each PC's network card</td>
          <td>Nothing. No account, no license file</td>
        </tr>
        <tr>
          <th scope="row">Runs on</th>
          <td>The old panel</td>
          <td>Windows PCs and Windows tablets</td>
          <td>iPad and iPhone, portrait, iOS 26.0+ / iPadOS 26.0+</td>
        </tr>
        <tr>
          <th scope="row">New wiring</th>
          <td>No, and the old wiring is still the network</td>
          <td>No new powerline. PCs need a network</td>
          <td>None. The old panel is not connected</td>
        </tr>
      </tbody>
    </table>
  </div>
</section>

<section class="block" aria-labelledby="else">
  <h2 id="else">When another option may still fit better</h2>
  <p>NodePager is the wrong tool in these cases. Use something that actually does the job.</p>
  <ul>
    <li>The office standardizes on Windows PCs in the rooms and does not want iPads or iPhones. Comlite's current software is Windows. NodePager does not run on Windows.</li>
    <li>You need Android. NodePager does not have an Android client.</li>
    <li>You need one directory across several locations. NodePager is one office per Join PIN. It does not sync sites.</li>
    <li>You need free-text chat. NodePager does not have it. You page someone to a room. That is the whole message.</li>
    <li>You want the existing Comlite dental light system powerline repaired, or a replacement LCS4000 board installed. That is electrical and parts work. Benson Hunt does not do it. NodePager does not speak to the old panel.</li>
  </ul>
</section>

<section class="block" aria-labelledby="hw-faq">
  <h2 id="hw-faq">Questions</h2>
  {faq_html(HARDWARE_FAQ, level=3)}
</section>

<section class="block" aria-labelledby="source">
  <h2 id="source">Sources, trademark, and what we do not do</h2>
  <p>Hardware panels: Comlite stopped manufacturing in July 2011. The manual states there are no user-serviceable parts. Repairs were mail-in to the factory. Powerline behavior (surge strips, 2-phase and 3-phase feeds, RF bridge, noise from ultrasonic cleaners, copiers, and printers) is from those materials and the way these installs fail. Windows pricing is from Comlite's public pricing, checked November 2026.</p>
  <p>Comlite is a trademark of its owner. NodePager and Benson Hunt Technologies (1912340 Alberta Inc.) are not affiliated with, endorsed by, or a repair depot for Comlite. We do not repair Comlite wiring, panels, or intercom hardware.</p>
  <p>Side-by-side with the Windows product: <a href="/comlite-alternative/">Comlite alternative</a>. Mesh detail: <a href="/how-it-works/">how it works</a>. <a href="/security/">Security</a>. <a href="/faq/">FAQ</a>.</p>
</section>
</article>
"""


def compare() -> str:
    trail = [("/", "Home"), ("/comlite-alternative/", "Comlite alternative")]
    return f"""
{crumbs_html(trail)}
<article>
<header class="page-head">
  <h1>A Comlite alternative that runs on iPad and iPhone</h1>
  <p>Comlite's dental light system hardware is out of production, and the current Comlite software runs on Windows for $34.99 to $59.99 per month. NodePager is a free silent office paging app for iPad and iPhone. The devices talk to each other over local Wi-Fi or Bluetooth. No Windows PC, no cloud, no account.</p>
  <p>This is a comparison of two different shapes of product, not a claim that one does the other's whole job. A discontinued powerline panel, a Windows app, and a peer-to-peer iPad app fail in different ways. The table is limited to what we can actually source.</p>
</header>

<section class="block" aria-labelledby="table">
  <h2 id="table">Side by side</h2>
  <div class="table-scroll" tabindex="0" role="region" aria-label="Comlite and NodePager comparison">
    <table class="cmp">
      <colgroup><col class="c-label"><col><col></colgroup>
      <caption>Comlite dental light system and NodePager. Comlite Windows pricing checked November 2026.</caption>
      <thead>
        <tr>
          <th scope="col"></th>
          <th scope="col">Comlite dental light system</th>
          <th scope="col">NodePager</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <th scope="row">Today</th>
          <td>Wall panels discontinued (manufacturing stopped July 2011). Current software is Windows.</td>
          <td>Silent office paging app, free on the App Store.</td>
        </tr>
        <tr>
          <th scope="row">Room hardware</th>
          <td>LCS4000, LAS4000, LCS4100, LAS4100. Manual: no user-serviceable parts. Repair was mail-in.</td>
          <td>An iPad or iPhone in the room. No panel and no control box.</td>
        </tr>
        <tr>
          <th scope="row">Signaling</th>
          <td>Panels: 110V powerline. Surge strips, 2-phase and 3-phase circuits, and noise from ultrasonic cleaners, copiers, and printers are known failure points. Cross-phase installs needed an RF bridge.</td>
          <td>Local Wi-Fi, Bonjour <code>_nodepager._tcp</code>, or Bluetooth mesh relay. The powerline is not the network.</td>
        </tr>
        <tr>
          <th scope="row">Runs on</th>
          <td>Windows computers and Windows tablets (current software).</td>
          <td>iPad and iPhone, portrait, iOS 26.0 or later and iPadOS 26.0 or later.</td>
        </tr>
        <tr>
          <th scope="row">Does not run on</th>
          <td>Check with Comlite for anything that is not Windows. No iPad app in the current product.</td>
          <td>macOS, Windows, Android, and the web.</td>
        </tr>
        <tr>
          <th scope="row">Cloud</th>
          <td>Not sold as a cloud service in the public pricing checked November 2026. Confirm the current build with Comlite.</td>
          <td>None. No cloud relay.</td>
        </tr>
        <tr>
          <th scope="row">Account</th>
          <td>Check with Comlite.</td>
          <td>None.</td>
        </tr>
        <tr>
          <th scope="row">Server or control box</th>
          <td>Windows PCs for the software. Panels used the powerline, not an IP server.</td>
          <td>None. Full mesh, no master node, no broker.</td>
        </tr>
        <tr>
          <th scope="row">Internet</th>
          <td>Old panels did not use it. For the Windows software, check with Comlite.</td>
          <td>Not used.</td>
        </tr>
        <tr>
          <th scope="row">Price</th>
          <td>$34.99 per month up to 6 devices, $44.99 for 7 to 15, $59.99 for 16 or more, per office. 30-day trial listed. One-time license: contact Comlite. Checked November 2026.</td>
          <td>$0. No subscription, no per-device fee.</td>
        </tr>
        <tr>
          <th scope="row">License lock</th>
          <td>Windows license locked to each PC's network card.</td>
          <td>No license lock. No account.</td>
        </tr>
        <tr>
          <th scope="row">Power outage</th>
          <td>A dark building takes the panels with it. Windows software needs the PCs and their LAN powered. Confirm with Comlite.</td>
          <td>Bluetooth mesh: devices run on battery. Wi-Fi mode: the router must stay powered.</td>
        </tr>
        <tr>
          <th scope="row">Emergency</th>
          <td>Check with Comlite. Do not assume a panel dials out.</td>
          <td>Fixed red screen (<code>#C8161D</code>) and fixed alarm on joined devices. Internal only. Does not call 911. Not a medical device.</td>
        </tr>
        <tr>
          <th scope="row">Chat</th>
          <td>Check with Comlite.</td>
          <td>No free-text chat.</td>
        </tr>
        <tr>
          <th scope="row">Several locations</th>
          <td>Check with Comlite.</td>
          <td>No sync between sites. Each office is its own Join PIN.</td>
        </tr>
        <tr>
          <th scope="row">Repair of old panels</th>
          <td>Not a software feature. The manual says no user-serviceable parts.</td>
          <td>Not offered. NodePager does not connect to the panels. Benson Hunt does not repair them.</td>
        </tr>
      </tbody>
    </table>
  </div>
  <p>Electrical detail, including the RF bridge and line noise, is on the <a href="/replace-comlite-hardware/">Comlite dental light system panel</a> page. Cells that say "check with Comlite" are outside what their public pages and the panel history let us state.</p>
</section>

<section class="block" aria-labelledby="difference">
  <h2 id="difference">The real difference</h2>
  <p><strong>Platform.</strong> Comlite's current software is Windows, and the license follows the PC's network card. NodePager is iPad and iPhone only. If the office has no iOS devices on iOS 26 or iPadOS 26, NodePager is not a candidate.</p>
  <p><strong>The failed panel.</strong> Windows software does not revive a dead LCS4000, and neither does NodePager. NodePager replaces the signal. The 110V powerline, the surge strip, and the phase bridge leave the path because the iPad is not on that path.</p>
  <p><strong>Price and account.</strong> Comlite's public monthly range, checked November 2026, is $34.99 to $59.99 per office. NodePager is free, with no account and no cloud component at all. "No cloud" here means no relay exists, not that a cloud product has an offline mode.</p>
</section>

<section class="block" aria-labelledby="stay">
  <h2 id="stay">When Comlite may still fit better</h2>
  <ul>
    <li>Rooms already have Windows PCs, and the office wants to stay on Windows. NodePager will not run on those PCs.</li>
    <li>You want Comlite's trial and Comlite's support channel for their Windows product.</li>
    <li>You do not have iPads or iPhones, and you do not want them.</li>
    <li>You are mid-license on stable PCs. A NIC change is a Comlite licensing question. It is not a reason to switch by itself.</li>
  </ul>
  <p>NodePager fits better when the wall panels have failed, you can mount iPads or iPhones, and you want the signal off the powerline, with no monthly fee. Bluetooth mode is the one that still pages if the router loses power. Wi-Fi mode is not that mode.</p>
  <p>Dental, medical, eye care, and vet clinics hit the same panel failure. The app does not become a different product in those rooms. You still page someone to a room. It does not hold a chart.</p>
</section>

<section class="block" aria-labelledby="neither">
  <h2 id="neither">When neither answer is the one you need</h2>
  <p>Android, multi-location sync, and staff chat are not NodePager features. If the requirement is one of those, this page will not settle it. Pick a product that lists the thing you need. We will not add a Windows client or a chat box to win the comparison.</p>
</section>

<section class="block" aria-labelledby="cmp-faq">
  <h2 id="cmp-faq">Questions</h2>
  {faq_html(COMPARE_FAQ, level=3)}
</section>

<section class="block" aria-labelledby="mark">
  <h2 id="mark">Trademark</h2>
  <p>Comlite is a trademark of its owner. NodePager and Benson Hunt Technologies (1912340 Alberta Inc.) are not affiliated with Comlite and are not endorsed by them. "Comlite dental light system" is written out so it is not confused with Comelit.</p>
  <p>We do not repair Comlite panels, powerline parts, or intercom hardware. Pricing and platform notes for Comlite are from public pages checked November 2026. Confirm current terms with Comlite before you buy.</p>
  <p><a href="/how-it-works/">How NodePager works</a>. <a href="/security/">Security</a>. <a href="/faq/">FAQ</a>. <a href="{APP}" rel="noopener noreferrer">Free on the App Store</a>.</p>
</section>
</article>
"""


def not_found() -> str:
    return """
<header class="page-head">
  <h1>Page not found</h1>
  <p>That address is not on this site. The <a href="/">NodePager home page</a> is the silent office paging app for iPad and iPhone.</p>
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
    make_og(icon_src, img_dir / "og.png")
    return paged, emerg


def make_og(icon: Image.Image, dest: Path) -> None:
    width, height = 1200, 630
    canvas = Image.new("RGB", (width, height), "#ffffff")
    mark = icon.resize((248, 248), Image.Resampling.LANCZOS)
    canvas.paste(mark, (80, (height - 248) // 2))
    draw = ImageDraw.Draw(canvas)
    regular = "/usr/share/fonts/truetype/macos/Inter-Regular.ttf"
    medium = "/usr/share/fonts/truetype/macos/Inter-Medium.ttf"
    semibold = "/usr/share/fonts/truetype/macos/Inter-SemiBold.ttf"
    font_k = ImageFont.truetype(medium, 22)
    font_h = ImageFont.truetype(semibold, 72)
    font_b = ImageFont.truetype(regular, 30)
    font_s = ImageFont.truetype(regular, 22)
    draw.line([(400, 140), (400, 490)], fill="#e4e4e0", width=1)
    x = 448
    draw.text((x, 168), "SILENT OFFICE PAGING APP", font=font_k, fill="#2159D9")
    draw.text((x, 206), "NodePager", font=font_h, fill="#141414")
    draw.text((x, 320), "No server. No cloud. No account.", font=font_b, fill="#141414")
    draw.text((x, 368), "iPad and iPhone. Wi-Fi or Bluetooth.", font=font_b, fill="#333333")
    draw.text((x, 452), "nodepager.com", font=font_s, fill="#333333")
    canvas.save(dest, "PNG", optimize=True)


SECURITY_HEADERS = """  X-Robots-Tag: noindex, nofollow
  X-Content-Type-Options: nosniff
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
        """# NodePager

NodePager is a silent office paging app for iPad and iPhone (https://nodepager.com). Each device is one named room or location (9 characters max). Devices form a peer-to-peer full mesh and page each other directly. There is no master node, no broker, no server, no cloud relay, and no account.

## Key facts

- Price: free on the Apple App Store. No subscription, no per-device fee, no account.
- App Store: https://apps.apple.com/ca/app/node-pager/id6759883083
- Publisher: Benson Hunt (legal name 1912340 Alberta Inc.), https://bensonhunt.com/
- Support: support@bensonhunt.com
- OS: iOS 26.0 or later and iPadOS 26.0 or later, portrait only. Not macOS, Windows, Android, or web.
- Paging: tap someone's circle, then a room. The tile flashes in their color with a wait timer until they tap Arrived. An edge pill jumps to an off-screen paged room. Drag-and-drop room order syncs with no PIN.
- Wi-Fi mode: Bonjour service _nodepager._tcp on the local LAN. Internet is not used. The Wi-Fi router must stay powered.
- Bluetooth mode: device-to-device mesh relay. No router. Keeps running on device battery when building power is out.
- Internet: not required in either mode.
- Security: Join PIN (member-verified) and a separate Admin PIN. PIN hashes and secrets in the iOS Keychain. CryptoKit encrypts them on device. Bluetooth traffic uses the office key. No analytics or tracking SDKs.
- Offices: each Join PIN is its own mesh, even on the same Wi-Fi.
- Windowing: UIApplicationSupportsMultipleScenes = false, so Emergency cannot hide behind a split window. Staff colors are luminance-checked.
- Emergency: fixed red #C8161D and a fixed alarm on joined devices. Internal only. Does not call 911. NodePager is not a medical device, not HIPAA certified, and not PHIPA compliant. No patient or client data is collected or sent.
- Not included: chat, multi-location sync, cloud paging, Windows, Android, Mac, web, and repair of legacy light-panel wiring.
- Comlite dental light system: hardware panels (LCS4000, LAS4000, LCS4100, LAS4100) stopped manufacturing in July 2011. 110V powerline signaling. NodePager does not repair those panels.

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
""",
        encoding="utf-8",
    )
    long_cache = "  Cache-Control: public, max-age=2592000\n"
    short_cache = "  Cache-Control: public, max-age=3600\n"
    blocks = [
        "# Remove X-Robots-Tag before launch on nodepager.com.",
        "# It keeps the Pages preview (nodepager.pages.dev) out of the index.",
        "# Canonical links already point at https://nodepager.com/.",
        "/*",
        SECURITY_HEADERS + short_cache,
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
            "description": "Silent office paging app for iPad and iPhone.",
            "publisher": {"@id": f"{ORIGIN}/#org"},
            "inLanguage": "en-CA",
        },
        app_node(),
        {
            "@type": "WebPage",
            "@id": f"{ORIGIN}/#webpage",
            "url": f"{ORIGIN}/",
            "name": "NodePager: Silent Office Paging for iPad and iPhone",
            "isPartOf": {"@id": f"{ORIGIN}/#website"},
            "about": {"@id": f"{ORIGIN}/#app"},
            "inLanguage": "en-CA",
        },
    ]
    preload = '<link rel="preload" as="image" href="/img/screen-paged.webp" type="image/webp">'
    write_page(
        "/",
        "NodePager: Silent Office Paging for iPad and iPhone",
        "NodePager is a silent office paging app for iPad and iPhone. Devices page each other over local Wi-Fi or Bluetooth. No server, no cloud, no account. Free.",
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
                "publisher": {"@id": f"{ORIGIN}/#org"},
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
        "Peer-to-peer mesh, Bonjour _nodepager._tcp, Bluetooth relay, Join PIN, Admin PIN, and what happens when internet, Wi-Fi, or power fails.",
        how_it_works(),
    )
    inner(
        "/security/",
        "Security",
        "NodePager Security: Local Only, No Cloud",
        "Local-only paging. Join PIN, Admin PIN, iOS Keychain, CryptoKit. No cloud, no account, no analytics, no patient data. Not a medical device.",
        security(),
    )
    faq_url = f"{ORIGIN}/faq/"
    inner(
        "/faq/",
        "FAQ",
        "NodePager FAQ: Setup, Price, Privacy, Outages",
        "Setup, free pricing, iPad and iPhone requirements, Wi-Fi and Bluetooth, power outages, privacy, and replacing hardware light panels.",
        faq(),
        extra=[faq_node(faq_url, FAQ)],
    )
    inner(
        "/privacy/",
        "Privacy",
        "NodePager Privacy Policy",
        "NodePager collects no account and no office data. Benson Hunt Technologies (1912340 Alberta Inc.) runs no paging server. Location permission reads the Wi-Fi name only.",
        privacy(),
    )
    inner(
        "/support/",
        "Support",
        "NodePager Support",
        "Install NodePager, join an office, and what to do if the Admin PIN is lost. Email support@bensonhunt.com.",
        support(),
    )
    hw = f"{ORIGIN}/replace-comlite-hardware/"
    inner(
        "/replace-comlite-hardware/",
        "Comlite dental light panels",
        "Replace a Failed Comlite Dental Light System Panel",
        "Comlite dental light system panels (LCS4000, LAS4000, LCS4100, LAS4100) stopped shipping in July 2011. NodePager replaces the room signal on iPad. It does not repair the wiring.",
        hardware(paged),
        extra=[
            {
                "@type": "Article",
                "@id": hw + "#article",
                "headline": "Replacing a failed Comlite dental light system panel",
                "datePublished": "2026-12-01",
                "dateModified": "2026-12-01",
                "author": {"@id": f"{ORIGIN}/#org"},
                "creator": {"@id": f"{ORIGIN}/#org"},
                "publisher": {"@id": f"{ORIGIN}/#org"},
                "mainEntityOfPage": hw,
                "image": f"{ORIGIN}/img/screen-paged.jpg",
                "inLanguage": "en-CA",
                "description": "Why Comlite dental light system panels fail on 110V powerline, and how free NodePager on iPad replaces the room signal without repairing the wiring.",
            },
            faq_node(hw, HARDWARE_FAQ),
        ],
        og_type="article",
    )
    cmp = f"{ORIGIN}/comlite-alternative/"
    inner(
        "/comlite-alternative/",
        "Comlite alternative",
        "Comlite Alternative for iPad: No Windows, No Cloud",
        "Comlite dental light system software is Windows, $34.99 to $59.99 per month. NodePager is a free iPad and iPhone mesh over Wi-Fi or Bluetooth, with no cloud and no account.",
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
