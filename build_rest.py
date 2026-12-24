"""Remaining pages, llms files and the dist writer. Imported by build_site."""

from __future__ import annotations

import hashlib
import shutil
import subprocess
from pathlib import Path

import build_site as s

ORIGIN = s.ORIGIN
APP = s.APP
BH = s.BH
DIST = s.DIST
ROOT = s.ROOT
STAMP = s.STAMP
SOLID = s.SOLID
COMPLIANCE = s.COMPLIANCE


def security_body() -> str:
    lead = (
        "Names, rooms and pages stay on your office devices, because NodePager has no server and no account. "
        "Joining needs a 6-digit Join PIN that a member confirms, with limited tries, and a separate Admin PIN "
        "guards changes. The App Store label lists crash and performance diagnostics, not linked to you."
    )
    head = s.hero(
        "What stays in your office",
        lead,
        "/privacy/",
        "Privacy policy",
        s.crumbs([("/", "Home"), ("/security/", "Security")], minis=True),
        aside=s.board_aside(),
    )
    local = s.section(
        "Local only",
        "<p>There is no server and no account. Bluetooth frames and join secrets are encrypted with ChaChaPoly. Keys stay in the iOS Keychain. Local Wi-Fi is member-authenticated.</p>",
        "local",
    )
    pins = s.section(
        "Join PIN and Admin PIN",
        "<p>The Join PIN has limited tries, and a member confirms each new device. The Admin PIN is for rename, remove and reset. Paging does not need it.</p>",
        "pins",
    )
    neighbour = s.section(
        "What a neighbour can see",
        "<p>On your Wi-Fi, room names can be announced. Page content stays with devices that joined.</p>"
        + s.faq_html(s.SEC_FAQ[:1]),
        "neighbour",
    )
    collected = s.section(
        "What is collected",
        "<p>No account, no tracking and no analytics SDK. Names, rooms and pages stay on your devices. The App Store label lists crash and performance diagnostics, not linked to you.</p>"
        + s.faq_html(s.SEC_FAQ[1:2]),
        "collected",
    )
    claims = s.section(
        "Compliance claims",
        s.faq_html(s.SEC_FAQ[2:]) + f"<p>{s.a('/how-it-works/', 'How it works')} and the {s.a('/faq/', 'FAQ')}.</p>",
        "claims",
    )
    return head + local + pins + neighbour + collected + claims + s.end()


def faq_body() -> str:
    lead = (
        "NodePager is a free office paging app for iPad and iPhone. Each device is a room. You tap someone, "
        "then a room, and it flashes on every device. These answers cover price, devices, the internet, power cuts, "
        "sound, Emergency, PINs and privacy, each in a few plain sentences."
    )
    head = s.hero(
        "NodePager questions, answered",
        lead,
        "/setup/",
        "Setup",
        s.crumbs([("/", "Home"), ("/faq/", "FAQ")], minis=True),
        aside=s.board_aside(),
    )
    groups = [
        ("Basics", "basics", s.PAGE_FAQ[0:3]),
        ("Internet, Wi-Fi and power", "net", s.PAGE_FAQ[3:6]),
        ("Sound and colour", "sound", s.PAGE_FAQ[6:7]),
        ("Emergency and security", "secure", s.PAGE_FAQ[7:8]),
        ("Joining and PINs", "pins", s.PAGE_FAQ[8:13]),
        ("Not included", "missing", s.PAGE_FAQ[13:]),
    ]
    parts = [head]
    for title, anchor, items in groups:
        extra = ""
        if anchor == "secure":
            extra = f"<p>More on {s.a('/security/', 'security')} and {s.a('/emergency-alert/', 'the emergency alert')}.</p>"
        if anchor == "missing":
            extra = f"<p>Email {s.a('mailto:support@bensonhunt.com', 'support@bensonhunt.com')} if you are stuck. {s.a('/support/', 'Support')}</p>"
        parts.append(s.section(title, s.faq_html(items) + extra, anchor))
    parts.append(s.end())
    return "".join(parts)


def privacy_body() -> str:
    trail = s.crumbs([("/", "Home"), ("/privacy/", "Privacy")])
    lead = (
        "NodePager has no account and no paging server. Staff names, room names and pages stay on the devices "
        "in your office. The App Store label lists crash and performance diagnostics, not linked to you, and iOS "
        "Location permission is used only to read the Wi-Fi name. Benson Hunt Technologies publishes this policy."
    )
    head = s.hero("Privacy policy", lead, "/security/", "Security", trail, aside=s.board_aside())
    who = s.section(
        "Who we are",
        f"<p>Benson Hunt Technologies. Support: {s.a('mailto:support@bensonhunt.com', 'support@bensonhunt.com')}. Company site: {s.a(BH, 'bensonhunt.com')}.</p>"
        "<p class=\"note\">Last updated <time datetime=\"2026-12-05\">5 December 2026</time>.</p>",
        "who",
    )
    short = s.section(
        "The short version",
        "<p>The app has no account and no paging server. Pages move between the iPads and iPhones that joined your office, over local Wi-Fi or Bluetooth, and stop there.</p>",
        "short",
    )
    stays = s.section(
        "What stays on the devices",
        "<p>Room names, people's names, colours and page state stay on the joined devices. Join PIN and Admin PIN material stays in the iOS Keychain. Bluetooth frames and join secrets are encrypted with ChaChaPoly. Local Wi-Fi is member-authenticated. Alerts are generated on the device. There is no push service on the path.</p>",
        "stays",
    )
    collected = s.section(
        "What is collected",
        "<p>No account, no tracking and no analytics SDK. Names, rooms and pages do not leave your devices. The App Store label lists crash and performance diagnostics as Data Not Linked to You.</p>"
        f"<p>{COMPLIANCE}</p>"
        "<p>NodePager is not a medical device. Emergency does not call 911.</p>",
        "collected",
    )
    location = s.section(
        "Why iOS asks for Location",
        "<p>Only during Wi-Fi setup, and only to read the Wi-Fi name. Apple requires that permission for the read. NodePager does not read a map position, store a location, or send one. Bluetooth setup does not need it.</p>",
        "location",
    )
    others = s.section(
        "What other devices can see",
        "<p>Devices on the same Wi-Fi can see that NodePager is running and can see the room names it announces. A nearby Bluetooth observer can see the office name. Page content is not that announcement. Joining still takes the Join PIN and a member's confirmation.</p>",
        "others",
    )
    site = s.section(
        "This website",
        "<p>nodepager.com is a set of static files. It sets no analytics cookie and loads no third-party script. The host may keep ordinary connection logs, such as IP address and the URL requested, in order to serve the site. Those logs are not joined to the app. The app does not send office data here.</p>",
        "site",
    )
    contact = s.section(
        "Contact",
        f"<p>Questions about this policy: {s.a('mailto:support@bensonhunt.com', 'support@bensonhunt.com')}. Please do not send patient or client information. {s.a('/support/', 'Support')}</p>",
        "contact",
    )
    return head + who + short + stays + collected + location + others + site + contact + s.end()


def support_body() -> str:
    trail = s.crumbs([("/", "Home"), ("/support/", "Support")])
    lead = (
        "Email support@bensonhunt.com. NodePager has no account and no remote login, so we cannot see your office, "
        "rooms or PINs. Most questions are answered on the setup page. Please do not send patient or client information. "
        "Tell us your device, iOS version and whether the office uses Wi-Fi or Bluetooth."
    )
    head = s.hero("Support", lead, "/setup/", "Setup", trail, aside=s.board_aside())
    start = s.section(
        "Getting started",
        f"<p>Install NodePager from the App Store on an iPhone or iPad with iOS or iPadOS 26 or later. Then follow {s.a('/setup/', 'setup')}. iPhone is portrait. iPad works in portrait or landscape.</p>",
        "start",
    )
    stuck = s.section(
        "A device will not join",
        f"<p>Guest networks often turn on client isolation, which stops devices seeing each other. Allow Local Network and Bluetooth for NodePager, or use Bluetooth mode. The steps are on {s.a('/setup/', 'setup')}.</p>",
        "stuck",
    )
    forgot = s.section(
        "Forgot the Admin PIN",
        f"<p>We cannot look it up. There is no account. Paging still works. Reset that device in the app and set it up again, or email {s.a('mailto:support@bensonhunt.com', 'support@bensonhunt.com')}. Do not send patient or client information.</p>",
        "forgot",
    )
    email = s.section(
        "What to include in an email",
        f"<p>Device model, iOS or iPadOS version, Wi-Fi or Bluetooth, and what the screen shows. Leave out patient and client details. {s.a('/faq/', 'FAQ')} and {s.a('/privacy/', 'privacy')}.</p>",
        "email",
    )
    return head + start + stuck + forgot + email + s.end()


def alternatives_body() -> str:
    lead = (
        "Office paging comes as wall mount units, light boxes, Windows PC pop-ups, cloud apps, and local iPad boards. "
        "This page compares published prices for NodePager and other systems, dated 23 December 2026, and says where "
        "each one fits a busy office better."
    )
    head = s.hero(
        "Office paging systems compared",
        lead,
        "/dental-office-paging-cost/",
        "What a paging system costs",
        s.crumbs([("/", "Home"), ("/alternatives/", "Compare")], minis=True),
        aside=s.board_aside(),
    )
    kinds = s.section(
        "Four kinds of system",
        "<p>Buyers usually choose among wall mount units or light boxes, software that pops up on Windows PCs during charting, cloud apps, and a local board on iPads. Radios and earpieces are a fifth path when staff walk the whole office.</p>"
        + s.faq_html(s.ALT_FAQ[:1]),
        "kinds",
    )
    grid = s.section(
        "The comparison table",
        s.table(
            "23 December 2026",
            ["Product", "Platform", "Internet", "Price"],
            [
                ["NodePager", "iPad and iPhone", "Not used", "Free"],
                ["Comlite LAN4000", "Windows", "Check with Comlite", "$34.99 to $59.99 a month"],
                ["BlueNote", "Windows", "Not required", "$835 or $995 one-time"],
                ["Venga", "Windows server", "Check with Venga", "From $37.90 a month"],
                ["VisiCom", "Wall mount units", "Not required", "Quote only"],
                ["AltoSignal", "Most platforms", "Local delivery in an outage", "$25 a month for 5"],
                ["Dental Signal", "iPad and browser", "Over the internet", "Free for 3, then $11.99"],
                ["VisitPing", "Open Dental server", "Office server", "$149 a month"],
                ["MMCall", "Call buttons and watches", "Board on the office PC", "$490 plus buttons"],
                ["Status Light Systems", "Door tablets and lights", "Check with vendor", "$7,500 a room"],
                ["DOC", "iPhone beta", "Uses a server", "Not set"],
            ],
            kind="alt",
        )
        + s.faq_html(s.ALT_FAQ[1:2]),
        "table",
    )
    fits = s.section(
        "Which fits which office",
        f"<ul class=\"rows\">"
        f"<li>{s.a('/comlite-alternative/', 'Comlite, when rooms are Windows PCs')}</li>"
        f"<li>{s.a('/bluenote-alternative/', 'BlueNote, for a one-time Windows licence')}</li>"
        f"<li>{s.a('/vs-altosignal/', 'AltoSignal, for Android and several locations')}</li>"
        f"<li>{s.a('/replace-comlite-hardware/', 'Failed Comlite panels')}</li>"
        f"<li>{s.a('/venga-alternative/', 'Venga, for spoken pages and phone texting')}</li>"
        f"<li>{s.a('/visicom-alternative/', 'VisiCom, for wall mount units and no tablets')}</li>"
        f"<li>{s.a('/dental-signal-alternative/', 'Dental Signal, for older iPads and a browser')}</li>"
        f"<li>{s.a('/exam-room-door-flags/', 'Exam room door flags, for hallway status')}</li>"
        f"<li>{s.a('/dental-office-paging-cost/', 'What a paging system costs over 1 and 3 years')}</li>"
        f"<li>{s.a('https://www.doc.healthcare/', 'DOC, a beta with a server')}</li>"
        "</ul>"
        + "<p>VisitPing is $149 a month per office, needs an Open Dental server, and lists a US App Store app. MMCall is dedicated wireless hardware: $490 for the starter, $115 per call button and $125 per watch. Status Light Systems lists $7,500 per room, or $499 per room plus $149 a month per room.</p>"
        + s.faq_html(s.ALT_FAQ[2:]),
        "fits",
    )
    wrong = s.section(
        "Where NodePager is the wrong choice",
        "<p>Choose something else for Android, Windows, a browser, several locations, voice, chat, radios and earpieces, or fixed wall hardware. NodePager is one office on iPhone and iPad. The app must stay open on each device.</p>",
        "wrong",
    )
    sources = s.section(
        "Sources and dates",
        f"<p>Checked 23 December 2026 on each vendor's public pages: {s.a('https://comliteinfo.com/free-trial', 'Comlite')}, {s.a('https://www.bluenotesoftware.com/lights/purchase/', 'BlueNote')}, {s.a('https://vengapaging.com/', 'Venga')}, {s.a('https://www.visicom.info/', 'VisiCom')}, {s.a('https://altosignal.com/pricing', 'AltoSignal')}, the Dental Signal App Store listing, {s.a('https://visitping.com/pricing', 'VisitPing')}, {s.a('https://mmcallus.com/medical/call-button-system', 'MMCall')}, {s.a('https://statuslightsystems.com/', 'Status Light Systems')}, and {s.a('https://www.doc.healthcare/', 'DOC')}. Names are trademarks of their owners. Benson Hunt Technologies is not affiliated with them.</p>",
        "sources",
    )
    return head + kinds + grid + fits + wrong + sources + s.end()


def hardware_body() -> str:
    trail = s.crumbs([("/", "Home"), ("/replace-comlite-hardware/", "Failed Comlite panels")])
    lead = (
        "Comlite stopped making its wall light panels in July 2011. If an LCS4000 or LAS4000 has failed, you can "
        "ask Comlite about repair, buy a used unit, or page from iPads with NodePager, which needs no rewiring. "
        "NodePager does not connect to or repair panels, and Benson Hunt does not service Comlite hardware."
    )
    head = s.hero(
        "When a Comlite light panel fails: page from iPads instead",
        lead,
        "/comlite-alternative/",
        "Comlite software",
        trail,
        aside=s.board_aside(),
    )
    wall = s.section(
        "What was on the wall",
        "<p>Plug-in units are the LCS4000 and LAS4000. Built-in units are the LCS4100 and LAS4100. Comlite stopped making these panels in July 2011. This page is about Comlite, not Comelit.</p>"
        + s.faq_html(s.HW_FAQ[:1]),
        "wall",
    )
    why = s.section(
        "Why plug-in panels lose the signal",
        "<p>The 4000 models signal over the building's AC wiring. A surge-protected strip, split phases, or line noise from an ultrasonic cleaner can stop the panels hearing each other. Plug-in units can also use the manual's RJ11 option. Built-in units are fed from a central supply, not the powerline.</p>"
        + s.faq_html(s.HW_FAQ[1:2]),
        "why",
    )
    voice = s.section(
        "The LAS4000 voice button",
        "<p>NodePager has no voice. Emergency is the in-office alarm. It does not call 911.</p>" + s.faq_html(s.HW_FAQ[3:]),
        "voice",
    )
    now = s.section(
        "What offices do now",
        f"<p>Some offices look for used boards. Comlite's current product is Windows software, LAN4000. {s.a('/comlite-alternative/', 'How that software compares')}. To ask whether repair is still offered, call Comlite at 1-800-426-5271. Benson Hunt does not repair Comlite hardware.</p>"
        + s.faq_html(s.HW_FAQ[2:3]),
        "now",
    )
    instead = s.section(
        "Paging without rewiring",
        f"<p>An iPad or iPhone becomes the room signal. The app is free. Devices page over Wi-Fi or Bluetooth. Nothing connects to the old panel. {s.a('/how-it-works/', 'How it works')} and {s.a('/setup/', 'setup')}.</p>"
        + s.shot(
            "ipad-paging",
            "NodePager on iPad while paging a staff member, with the prompt to tap a room, demo office.",
        ),
        "instead",
    )
    better = s.section(
        "When another option fits better",
        f"<p>Windows PCs in every room fit {s.a('/comlite-alternative/', 'Comlite LAN4000')} or {s.a('/bluenote-alternative/', 'BlueNote')}. Android, a browser or several locations fit {s.a('/vs-altosignal/', 'AltoSignal')}. Fixed hardware and no tablets fit {s.a('/visicom-alternative/', 'VisiCom')}. A dental team can also read {s.a('/dental-office-paging/', 'dental office paging')}.</p>",
        "better",
    )
    sources = s.section(
        "Sources and what we do not do",
        f"<p>Panel stop date, powerline behaviour and the LAS4000 voice button are from Comlite's public materials, checked 5 December 2026. {s.a('https://comliteinfo.com/about', 'About')}, {s.a('https://comliteinfo.com/support', 'support')}, {s.a('https://comliteinfo.com/free-trial', 'current software pricing')}.</p>"
        "<p>Comlite is a trademark of its owner. NodePager and Benson Hunt Technologies are not affiliated with Comlite. We do not repair, service or connect to Comlite panels, wiring or intercoms.</p>",
        "sources",
    )
    return head + wall + why + voice + now + instead + better + sources + s.end()


def comlite_body() -> str:
    trail = s.crumbs([("/", "Home"), ("/comlite-alternative/", "Comlite alternative")])
    lead = (
        "Comlite's current software, LAN4000, runs on Windows PCs and tablets for $34.99 to $59.99 a month per office. "
        "NodePager is free and runs on iPads and iPhones, paging device to device with no cloud, account or Windows PC. "
        "Comlite fits better if your rooms already have Windows PCs and you want phone support."
    )
    head = s.hero(
        "A Comlite LAN4000 alternative for iPad and iPhone",
        lead,
        "/replace-comlite-hardware/",
        "Failed panels",
        trail,
        aside=s.board_aside(),
    )
    side = s.section(
        "Side by side, 5 December 2026",
        s.table(
            "5 December 2026",
            ["", "NodePager", "Comlite LAN4000"],
            [
                ["Platform", "iPad and iPhone", "Windows PCs"],
                ["Price", "Free", "$34.99 to $59.99 a month"],
                ["Account", "None", "Check with Comlite"],
                ["Cloud", "None", "Check with Comlite"],
                ["Internet", "Not used", "Check with Comlite"],
                ["Licence", "None to move", "Tied to the computer"],
                ["Messages", "None", "Text between stations"],
                ["Support", "Email", "Phone"],
                ["Power cut", "Bluetooth on battery", "Needs the PCs on"],
                ["Panels", "Does not repair them", "Software, not a panel"],
            ],
        )
        + f"<p class=\"note\">Price from {s.a('https://comliteinfo.com/free-trial', 'comliteinfo.com/free-trial')}. Licence note from {s.a('https://comliteinfo.com/support', 'comliteinfo.com/support')}. Cells that say check with Comlite were not on those pages.</p>",
        "table",
    )
    diff = s.section(
        "The real difference",
        "<p>LAN4000 runs on Windows. NodePager is a native iPad and iPhone app with no monthly fee and no Windows PC. If the office has no device on iOS 26 or iPadOS 26, NodePager is not an option.</p>"
        + s.faq_html(s.COM_FAQ[:2]),
        "diff",
    )
    better = s.section(
        "When Comlite fits better",
        "<p>Stay with Comlite if the rooms already use Windows PCs and you want to keep them, or you want Comlite's trial and phone support. NodePager will not run on Windows.</p>"
        + s.faq_html(s.COM_FAQ[2:]),
        "better",
    )
    skip = s.section(
        "What this comparison will not decide",
        f"<p>It will not choose a product that has chat, voice or several sites on one account. Failed wall panels are a different page: {s.a('/replace-comlite-hardware/', 'failed Comlite panels')}. The wider list is on {s.a('/alternatives/', 'compare')}.</p>",
        "skip",
    )
    mark = s.section(
        "Trademark and sources",
        f"<p>Checked 5 December 2026. Comlite means the Comlite dental light system, not Comelit. Comlite is a trademark of its owner. Benson Hunt Technologies is not affiliated with Comlite and does not repair Comlite hardware. {s.a('/how-it-works/', 'How it works')}.</p>",
        "mark",
    )
    return head + side + diff + better + skip + mark + s.end()


def bluenote_body() -> str:
    trail = s.crumbs([("/", "Home"), ("/bluenote-alternative/", "BlueNote alternative")])
    lead = (
        "BlueNote Communicator is Windows software that runs on the office network with no cloud and a one-time licence. "
        "NodePager also needs no cloud, but it is a free native app for iPad and iPhone and can page over Bluetooth with "
        "no Wi-Fi. BlueNote fits better if you want Windows PCs and richer light features."
    )
    head = s.hero(
        "A BlueNote Communicator alternative for offices that use iPads",
        lead,
        "/alternatives/",
        "All systems",
        trail,
        aside=s.board_aside(),
    )
    side = s.section(
        "Side by side",
        s.table(
            "1 December 2026, BlueNote home page",
            ["", "NodePager", "BlueNote"],
            [
                ["Platform", "iPad and iPhone app", "Windows on the office LAN"],
                ["iPad", "Native app", "Browser Remote View, not a native app"],
                ["Cloud", "None", "None, per BlueNote"],
                ["Price", "Free", "One-time Core or Plus licence"],
                ["Wi-Fi down", "Bluetooth on battery", "Needs the Windows LAN"],
                ["Account", "Join PIN only", "No subscription, per BlueNote"],
                ["Patient names in a light", "Not built for that", "Richer light features"],
                ["Support", "Email", "Check with BlueNote"],
            ],
        )
        + f"<p class=\"note\">BlueNote facts are from {s.a('https://www.bluenotesoftware.com/', 'bluenotesoftware.com')}, checked 1 December 2026. Exact price was not on that page.</p>"
        + s.faq_html(s.BN_FAQ[:2]),
        "table",
    )
    extra = s.section(
        "What BlueNote does that NodePager does not",
        "<p>BlueNote runs on Windows PCs and offers richer light features, including a browser Remote View on the office network. NodePager is not built to put patient information in a light.</p>",
        "extra",
    )
    better = s.section(
        "When BlueNote fits better",
        "<p>Choose BlueNote if you want Windows PCs in each room, a one-time licence, and those richer light features. NodePager fits when the rooms are iPads or iPhones and you want Bluetooth when the LAN is down.</p>"
        + s.faq_html(s.BN_FAQ[2:]),
        "better",
    )
    mark = s.section(
        "Sources and trademark",
        f"<p>BlueNote Communicator is a trademark of its owner. Benson Hunt Technologies is not affiliated with BlueNote. Also see {s.a('/comlite-alternative/', 'Comlite')} and {s.a('/how-it-works/', 'how it works')}.</p>",
        "mark",
    )
    return head + side + extra + better + mark + s.end()


def alto_body() -> str:
    trail = s.crumbs([("/", "Home"), ("/vs-altosignal/", "AltoSignal")])
    lead = (
        "AltoSignal is a paid cloud service with an account, apps on most platforms and local delivery on the office "
        "network during an outage. NodePager is free, has no cloud or account, and runs only on iPad and iPhone. "
        "AltoSignal fits better if you need Android, Windows, several locations, chat or a watch app."
    )
    head = s.hero(
        "NodePager vs AltoSignal: no cloud, no account",
        lead,
        "/alternatives/",
        "All systems",
        trail,
        aside=s.board_aside(),
    )
    side = s.section(
        "Side by side",
        s.table(
            "5 December 2026",
            ["", "NodePager", "AltoSignal"],
            [
                ["Price", "Free", "$25 a month for 5 devices"],
                ["Account", "None", "Required"],
                ["Cloud", "None", "Yes, with local delivery"],
                ["Internet down", "Not used at all", "Local delivery on the LAN"],
                ["Wi-Fi down", "Bluetooth on battery", "Check with AltoSignal"],
                ["Platforms", "iPhone and iPad", "Android, Windows, Mac, Linux, browser"],
                ["Locations", "One office per PIN", "Several on one account"],
                ["Chat", "None", "Listed by AltoSignal"],
                ["Watch", "None", "Listed by AltoSignal"],
                ["Trial", "The app is free", "30 days"],
            ],
        )
        + s.faq_html(s.AS_FAQ[:2]),
        "table",
    )
    local = s.section(
        "What AltoSignal says about local delivery",
        f"<p>AltoSignal says devices on the same office network keep signalling during an outage. Changing buttons or channels waits for the connection. NodePager does not use the internet at all. {s.a('https://altosignal.com/', 'altosignal.com')}, checked 5 December 2026.</p>",
        "local",
    )
    better = s.section(
        "When AltoSignal fits better",
        "<p>Choose AltoSignal for Android, Windows, Mac, Linux or a browser, for several locations on one account, for chat, or for a watch app. Also for devices that cannot run iOS 26. NodePager is one office on iPhone and iPad, with no cloud and no account.</p>"
        + s.faq_html(s.AS_FAQ[2:]),
        "better",
    )
    mark = s.section(
        "Sources and trademark",
        f"<p>AltoSignal price and platform notes are from {s.a('https://altosignal.com/', 'altosignal.com')}, checked 5 December 2026. AltoSignal is a trademark of its owner. Benson Hunt Technologies is not affiliated with AltoSignal. {s.a('/how-it-works/', 'How it works')}.</p>",
        "mark",
    )
    return head + side + local + better + mark + s.end()


VENGA_FAQ = [
    (
        "ipad",
        "Does Venga run on iPad?",
        "Venga lists Windows workstations and Windows tablets. NodePager is a native iPad and iPhone app and does not run on Windows.",
    ),
    (
        "cost",
        "What does Venga cost?",
        "Venga lists $39.90 a month per office for up to 10 workstations, or $37.90 billed annually and $35.91 billed every two years, plus $3.99 a month per extra workstation. There is no setup fee and a 3-week trial. NodePager is free.",
    ),
    (
        "voice",
        "Does NodePager speak pages?",
        "No. NodePager has no voice. Keep Venga if the office wants spoken pages or staff messaging.",
    ),
]
DS_FAQ = [
    (
        "net",
        "Does Dental Signal need the internet?",
        "Dental Signal says it works over any internet connection. NodePager pages over local Wi-Fi or Bluetooth and does not use the internet.",
    ),
    (
        "cost",
        "What does Dental Signal cost?",
        "Dental Signal is free for up to 3 devices. Pro is $11.99 a month for up to 15 devices, plus $0.50 a month per extra device. NodePager is free.",
    ),
    (
        "older",
        "Does it run on older iPads?",
        "Dental Signal requires iOS 12 or later. NodePager requires iOS or iPadOS 26.0 or later.",
    ),
]
OPTO_FAQ = [
    (
        "need",
        "What does an optometry office need to run NodePager?",
        "One iPad or iPhone per lane or room, on iOS or iPadOS 26 or later, plus the front desk or optical if you want it. The app is free.",
    ),
    (
        "hide",
        "Can the front desk or optical device stay off the board?",
        "Yes. Hide Room keeps that device off the board, and it can still send pages.",
    ),
    (
        "ehr",
        "Does NodePager connect to practice management software?",
        "No. It has no EHR or practice-management integration. It is a staff paging board on iPhone and iPad.",
    ),
    (
        "fee",
        "Is there a monthly fee?",
        "No. NodePager is free on the App Store, with no subscription and no per-device fee.",
    ),
]
COST_FAQ = [
    (
        "free",
        "What does NodePager cost over 3 years?",
        "The app is $0, with no subscription and no per-device fee. Software stays $0 over 1 year and 3 years. The office supplies iPads or iPhones on iOS or iPadOS 26.0 or later.",
    ),
    (
        "paid",
        "What do paid paging apps cost over 3 years?",
        "Published software prices checked 23 December 2026 run from $11.99 a month to $149 a month. Dental Signal Pro is $431.64 over 3 years for up to 15 devices. VisitPing is $5,364 over 3 years at $149 a month.",
    ),
    (
        "devices",
        "Does the $0 NodePager price include iPads?",
        "No. The office supplies the iPads or iPhones. NodePager includes no hardware, and it has no Windows, Android, browser, voice or chat version.",
    ),
    (
        "walls",
        "Are wall-light systems priced in public?",
        "Some are. Status Light Systems lists $7,500 per room, or $499 per room plus $149 a month per room. VisiCom, KelKom and Expeditor keep system pricing quote-only.",
    ),
]
FLAG_FAQ = [
    (
        "mean",
        "What do exam room flags mean?",
        "Each office sets its own colour rules. Staff flip a flag so people in the hallway can read room status. New or temp staff have to learn that office's rules.",
    ),
    (
        "replace",
        "Can an app replace exam room door flags?",
        "An app can show the same room status on every device, including who is needed and how long a room has waited. NodePager does not hang a flag on the door. Staff still need the app open on each iPad or iPhone.",
    ),
    (
        "desk",
        "Can the front desk see every room at once?",
        "Yes, on a shared board. Door flags show status only to someone walking that hallway. NodePager shows Ready, Paged, Occupied and Hold on the front desk device and in each room.",
    ),
]
VISICOM_FAQ = [
    (
        "replace",
        "Can I replace aging wall mount units without proprietary hardware?",
        "Yes, if each room can use an iPad or iPhone on iOS or iPadOS 26.0 or later. NodePager puts the room signal on those devices. It does not install a new wall unit and does not repair VisiCom hardware.",
    ),
    (
        "price",
        "Does VisiCom publish a price?",
        "No. VisiCom asks offices to request pricing. The public site and literature pages checked 23 December 2026 do not list a system price.",
    ),
    (
        "chime",
        "Does NodePager include a chime or voice?",
        "Each person can have a tone. NodePager has no voice and no intercom. VisiCom wall units show a visual display and sound a chime.",
    ),
]
VET_FAQ = [
    (
        "need",
        "What does a veterinary clinic need to run NodePager?",
        "One iPad or iPhone per room, on iOS or iPadOS 26 or later, plus the front desk if you want it. The app is free.",
    ),
    (
        "noise",
        "Can paging stay quiet around animals?",
        "Each device has a Silence switch. A silenced device still shows the flashing tile and plays no tone.",
    ),
    (
        "pms",
        "Does NodePager connect to practice management software?",
        "No. It has no practice-management integration. It is a staff paging board on iPhone and iPad.",
    ),
    (
        "fee",
        "Is there a monthly fee?",
        "No. NodePager is free on the App Store, with no subscription and no per-device fee.",
    ),
]


def venga_body() -> str:
    trail = s.crumbs([("/", "Home"), ("/venga-alternative/", "Venga alternative")])
    lead = (
        "Venga is Windows paging and messaging software for a server or workstation, including Windows tablets. "
        "NodePager is free on iPad and iPhone and pages device to device with no server, account or internet. "
        "Venga fits better when rooms run Windows PCs, or when the office wants spoken pages or staff messaging."
    )
    head = s.hero(
        "A Venga Dental alternative for offices that use iPads",
        lead,
        "/alternatives/",
        "All systems",
        trail,
        aside=s.board_aside(),
    )
    side = s.section(
        "Side by side",
        s.table(
            "23 December 2026",
            ["", "NodePager", "Venga"],
            [
                ["Platform", "iPad and iPhone", "Windows server or workstation"],
                ["Tablets", "iPad", "Windows tablets"],
                ["Price", "Free", "$39.90 a month, up to 10"],
                ["Trial", "The app is free", "3 weeks"],
                ["Voice", "None", "Spoken pages"],
                ["Messaging", "None", "Secure staff messaging"],
                ["Texting", "None", "Cell-phone texting"],
                ["Internet", "Not used", "Check with Venga"],
                ["Account", "None", "Check with Venga"],
            ],
        )
        + f"<p class=\"note\">Venga facts from {s.a('https://vengapaging.com/', 'vengapaging.com')} and {s.a('https://vengadental.com/', 'vengadental.com')}, checked 23 December 2026.</p>"
        + s.faq_html(VENGA_FAQ),
        "table",
    )
    extra = s.section(
        "What Venga does that NodePager does not",
        "<p>Venga offers spoken pages, secure messaging, cell-phone texting, zones, split pages and timers on Windows. NodePager pages a person to a room on iPad and iPhone, with no voice and no chat.</p>",
        "extra",
    )
    better = s.section(
        "When Venga fits better",
        "<p>Choose Venga if the rooms run Windows PCs, or if the office wants spoken pages or staff messaging. NodePager fits offices that already use iPads and want a free local board.</p>",
        "better",
    )
    mark = s.section(
        "Sources and trademark",
        f"<p>Checked 23 December 2026. Venga is a trademark of its owner. Benson Hunt Technologies is not affiliated with Venga. See {s.a('/alternatives/', 'all systems')}, {s.a('/dental-office-paging/', 'dental office paging system')} and {s.a('/setup/', 'setup')}.</p>",
        "mark",
    )
    return head + side + extra + better + mark + s.end()


def dental_signal_body() -> str:
    trail = s.crumbs([("/", "Home"), ("/dental-signal-alternative/", "Dental Signal alternative")])
    lead = (
        "Dental Signal runs on iPhone, iPad and a web browser, and it pages over an internet connection. "
        "NodePager is free on iPhone and iPad, uses local Wi-Fi or Bluetooth, and does not use the internet. "
        "Dental Signal fits mixed browser devices, older iPads, custom messages or signal history."
    )
    head = s.hero(
        "A Dental Signal alternative that works without the internet",
        lead,
        "/alternatives/",
        "All systems",
        trail,
        aside=s.board_aside(),
    )
    side = s.section(
        "Side by side",
        s.table(
            "23 December 2026",
            ["", "NodePager", "Dental Signal"],
            [
                ["Platform", "iPad and iPhone", "iPhone, iPad and browser"],
                ["iOS", "26.0 or later", "12.0 or later"],
                ["Internet", "Not used", "Works over the internet"],
                ["Price", "Free", "Free for 3, then $11.99"],
                ["Messages", "None", "Custom messages"],
                ["Urgency", "Page or Emergency", "Normal, High, Urgent"],
                ["History", "None", "Signal history"],
                ["Account", "None", "Check with Dental Signal"],
            ],
        )
        + f"<p class=\"note\">Dental Signal facts from the App Store listing, checked 23 December 2026.</p>"
        + s.faq_html(DS_FAQ),
        "table",
    )
    extra = s.section(
        "What Dental Signal does that NodePager does not",
        "<p>Dental Signal offers custom messages, three urgency levels, signal history, and reach through a browser, including Android browsers. NodePager has no custom text messages and no signal log.</p>",
        "extra",
    )
    better = s.section(
        "When Dental Signal fits better",
        "<p>Choose Dental Signal for mixed Android or browser devices, older iPads below iOS 26, or offices that want custom text messages and signal history. NodePager fits iPhone and iPad offices that need paging with no internet.</p>",
        "better",
    )
    mark = s.section(
        "Sources and trademark",
        f"<p>Checked 23 December 2026. Dental Signal is a trademark of its owner. Benson Hunt Technologies is not affiliated with Dental Signal. See {s.a('/alternatives/', 'all systems')}, {s.a('/dental-office-paging/', 'dental office paging system')} and {s.a('/setup/', 'setup')}.</p>",
        "mark",
    )
    return head + side + extra + better + mark + s.end()


def optometry_body() -> str:
    trail = s.crumbs([("/", "Home"), ("/optometry-office-paging/", "Optometry office paging")])
    lead = (
        "NodePager is a free paging board for the iPads and iPhones in an eye care clinic. Staff tap a person "
        "and a lane or room, and that tile flashes on every device. Names are free-form. There is no server, "
        "account, internet or voice, and the app runs on iOS or iPadOS 26 or later."
    )
    head = s.hero(
        "An optometry office paging system on the iPads you already have",
        lead,
        "/setup/",
        "Setup",
        trail,
        aside=s.shot(
            "ipad-board",
            "NodePager board on iPad with six rooms and six staff, demo office.",
            fold=True,
        ),
    )
    flow = s.section(
        "A sample clinic path",
        "<p>An illustrative path might run from pre-testing to an exam lane, then an optical handoff. If a doctor is needed in lane 3, staff tap that person and the lane. This is a sample of room flow, not a customer story.</p>",
        "flow",
    )
    names = s.section(
        "Free-form names and Hide Room",
        "<p>Room and staff names are free-form. Hide Room keeps a front desk or optical device off the board, and that device can still send pages.</p>"
        + s.faq_html(OPTO_FAQ[1:2]),
        "names",
    )
    look = s.section(
        "Colours, tones and the network",
        "<p>Each person can have a colour and one of 20 tones. Devices page over Wi-Fi or Bluetooth, with no server, account or internet. A silenced device still shows the flash.</p>",
        "look",
    )
    limits = s.section(
        "Honest limits",
        "<p>NodePager has no voice and no EHR or practice-management integration. It runs on iPhone and iPad with iOS or iPadOS 26 or later. It is not a medical device.</p>"
        + s.faq_html(OPTO_FAQ[:1] + OPTO_FAQ[2:]),
        "limits",
    )
    more = s.section(
        "Related pages",
        f"<p>{s.a('/medical-office-paging/', 'Medical office paging')}, {s.a('/features/', 'features')}, {s.a('/setup/', 'setup')} and {s.a('/alternatives/', 'compare systems')}.</p>",
        "more",
    )
    return head + flow + names + look + limits + more + s.end()


def veterinary_body() -> str:
    trail = s.crumbs([("/", "Home"), ("/veterinary-clinic-paging/", "Veterinary clinic paging")])
    lead = (
        "NodePager is a free paging board for the iPads and iPhones in a veterinary clinic. Staff tap a person "
        "and a room, and that tile flashes on every device. A silenced device still shows the flash. There is "
        "no server, account, internet or voice, and the app runs on iOS or iPadOS 26 or later."
    )
    head = s.hero(
        "A veterinary clinic paging system on the iPads you already have",
        lead,
        "/setup/",
        "Setup",
        trail,
        aside=s.shot(
            "iphone-board",
            "NodePager board on iPhone with rooms and staff, demo office.",
            fold=True,
        ),
    )
    flow = s.section(
        "A sample clinic path",
        "<p>An illustrative path might page from the front desk to an exam room or the treatment area. Hold can mark a room that should wait. Occupied shows someone is in the room. This is a sample of room flow, not a customer story.</p>",
        "flow",
    )
    quiet = s.section(
        "Quiet visual paging",
        "<p>Pages are visual. A device set to Silence still shows the flash and plays no tone, which keeps extra noise down around animals. Each person can have a colour and one of 20 tones.</p>"
        + s.faq_html(VET_FAQ[1:2]),
        "quiet",
    )
    net = s.section(
        "Wi-Fi or Bluetooth",
        "<p>Devices page over Wi-Fi or Bluetooth, with no server, account or internet. The app must stay open on each device.</p>",
        "net",
    )
    limits = s.section(
        "Honest limits",
        "<p>NodePager has no voice and no practice-management integration. It runs on iPhone and iPad with iOS or iPadOS 26 or later. It is not a medical device.</p>"
        + s.faq_html(VET_FAQ[:1] + VET_FAQ[2:]),
        "limits",
    )
    more = s.section(
        "Related pages",
        f"<p>{s.a('/medical-office-paging/', 'Medical office paging')}, {s.a('/features/', 'features')}, {s.a('/setup/', 'setup')} and {s.a('/alternatives/', 'compare systems')}.</p>",
        "more",
    )
    return head + flow + quiet + net + limits + more + s.end()


def cost_body() -> str:
    trail = s.crumbs([("/", "Home"), ("/dental-office-paging-cost/", "Paging cost")])
    lead = (
        "NodePager is $0 on the App Store. Your office supplies the iPads or iPhones, on iOS or iPadOS 26.0 or later. "
        "Paid office paging software runs from $11.99 a month to $149 a month, or $835 and up to buy. Wired wall-light "
        "hardware runs thousands per room. Figures below are published prices, dated 23 December 2026."
    )
    head = s.hero(
        "What a dental office paging system costs over 1 and 3 years",
        lead,
        "/dental-office-paging/",
        "Dental office paging",
        trail,
        aside=(
            '<div class="panel cost-facts">'
            '<p class="label">Free</p>'
            '<p class="label">No account</p>'
            '<p class="label">No server</p>'
            '<p class="label">No internet</p>'
            "</div>"
        ),
    )
    table = s.section(
        "Published prices over 1 and 3 years",
        s.table(
            "23 December 2026, USD unless noted",
            ["Product", "Published price", "1 year", "3 years"],
            [
                ["NodePager", "$0 app, office supplies devices", "$0", "$0"],
                ["Dental Signal Pro", "$11.99 a month, up to 15 devices", "$143.88", "$431.64"],
                ["AltoSignal, 6 screens", "$29 a month", "$348", "$1,044"],
                ["AltoSignal, 10 screens", "$45 a month", "$540", "$1,620"],
                ["Comlite LAN4000, 7 to 15", "$44.99 a month", "$539.88", "$1,619.64"],
                ["Venga, monthly", "$39.90 a month, up to 10 PCs", "$478.80", "$1,436.40"],
                ["Venga, annual", "$37.90 a month, up to 10 PCs", "$454.80", "$1,364.40"],
                ["BlueNote Core", "$835 one-time, up to 30 users", "$835", "$835"],
                ["BlueNote Plus", "$995 one-time, up to 60 users", "$995", "$995"],
                ["VisitPing", "$149 a month per office", "$1,788", "$5,364"],
                ["MMCall", "$490 starter, $115 a button, $125 a watch", "One-time", "One-time"],
                ["Status Light, purchase", "$7,500 a room", "$7,500", "$7,500"],
                ["Status Light, monthly", "$499 a room plus $149 a month", "$2,287", "$5,863"],
            ],
            kind="cost",
            num_cols=(2, 3),
        )
        + "<p>Dental Signal is free for up to 3 devices. Pro adds $0.50 a month per extra device and needs the internet. AltoSignal is $25 a month for the first 5 screens, then $4 a month for screens 6 to 10. Comlite also lists $34.99 a month for up to 6 computers or tablets, and $59.99 a month for 16 or more. A one-time Comlite licence is quote-only. BlueNote has no monthly fee. Upgrades start at $499. VisitPing lists $99 a month for the first 25 offices and needs an Open Dental server. The Status Light monthly row is $499 plus $149 times 12 or 36. That plan also lists $100 installation per room, which is not in the worked total.</p>"
        + "<p>VisiCom, KelKom and Expeditor keep system pricing quote-only. KelKom lists replacement parts at $30 a button and $99 per 25-pack of bulbs. MMCall is a one-time hardware buy, so the 1-year and 3-year software totals do not apply. Worked totals use the published monthly rate times 12 or 36. They leave out tax, hardware the office already owns, and quote-only installs.</p>",
        "prices",
    )
    missing = s.section(
        "What NodePager does not include",
        "<p>The $0 price is the app only. NodePager includes no hardware. It has no Windows, Android or browser version, and no voice or chat. It needs iOS or iPadOS 26.0 or later. The app must stay open on each device. Compare that with a paid app, a Windows licence, or wall hardware before you treat $0 as the full office cost.</p>"
        + f"<p>See the {s.a('/dental-office-paging/', 'dental office paging system')}, the {s.a('/medical-office-paging/', 'medical office paging system')}, and {s.a('/alternatives/', 'all systems')}.</p>",
        "missing",
    )
    faq = s.section("Cost questions", s.faq_html(COST_FAQ), "faq")
    sources = s.section(
        "Sources",
        f"<p>Checked 23 December 2026: {s.a(APP, 'NodePager on the App Store')}, the Dental Signal App Store listing, {s.a('https://altosignal.com/pricing', 'AltoSignal pricing')}, {s.a('https://comliteinfo.com/free-trial', 'Comlite pricing')}, {s.a('https://vengapaging.com/', 'Venga')}, {s.a('https://www.bluenotesoftware.com/lights/purchase/', 'BlueNote purchase')}, {s.a('https://visitping.com/pricing', 'VisitPing pricing')}, {s.a('https://mmcallus.com/medical/call-button-system', 'MMCall')}, {s.a('https://statuslightsystems.com/', 'Status Light Systems')}, {s.a('https://www.visicom.info/', 'VisiCom')}, {s.a('https://kelkom.com/replacement-parts/', 'KelKom parts')}, and {s.a('https://www.expeditor.com/new-clinic-sales', 'Expeditor sales')}. Names are trademarks of their owners. Benson Hunt Technologies is not affiliated with them.</p>",
        "sources",
    )
    return head + table + missing + faq + sources + s.end()


def flags_body() -> str:
    trail = s.crumbs([("/", "Home"), ("/exam-room-door-flags/", "Exam room door flags")])
    lead = (
        "Exam room door flags are coloured tabs outside each door. They tell people in the hallway whether a room is "
        "ready or occupied. A shared iPad board shows every room at the front desk and in each room, with who is needed "
        "and how long the room has waited. Flags still fit offices that read doors from the corridor."
    )
    head = s.hero(
        "Exam room door flags and an iPad room status board",
        lead,
        "/medical-office-paging/",
        "Medical office paging",
        trail,
        aside=s.fig(
            "room-states.svg",
            "Four room tiles: Ready plain, Paged flashing, Occupied solid, and Hold with a raised hand.",
            1120,
            320,
        ),
    )
    what = s.section(
        "What door flags do",
        "<p>Physical coloured flags mount outside each exam room door. Staff flip a flag so people walking the hallway can see which room is ready or occupied. A Crest Healthcare 6-flag room system lists at $37.95, checked 23 December 2026.</p>",
        "what",
    )
    break_down = s.section(
        "Where door flags break down",
        "<p>A flag is visible only if you walk that hallway. Staff forget to flip flags back after an exam. Colour rules confuse new or temp staff. A flag cannot show who is needed, or how long a room has been waiting.</p>",
        "break",
    )
    board = s.section(
        "What a shared iPad board shows",
        "<p>Every room sits on one screen at the front desk and in every room. Ready is plain. Paged flashes in that person's colour with a live wait timer. Occupied is solid. Hold is the orange tint. Optional per-person tones mean staff do not have to wear earpieces or shout down the hall. The app must stay open on each device.</p>"
        + f"<p>See {s.a('/features/', 'features')} for colours, timers and Hold.</p>",
        "board",
    )
    better = s.section(
        "When door flags fit better",
        "<p>Keep door flags if staff read doors directly from the corridor and the office does not want screens or devices in rooms. Flags need no iPad, no iOS version and no open app.</p>",
        "better",
    )
    faq = s.section("Door flag questions", s.faq_html(FLAG_FAQ), "faq")
    more = s.section(
        "Related pages",
        f"<p>{s.a('/medical-office-paging/', 'Medical office paging system')}, {s.a('/features/', 'features')} and {s.a('/alternatives/', 'compare systems')}.</p>",
        "more",
    )
    return head + what + break_down + board + better + faq + more + s.end()


def visicom_body() -> str:
    trail = s.crumbs([("/", "Home"), ("/visicom-alternative/", "VisiCom alternative")])
    lead = (
        "VisiCom sells wireless wall units with a visual display and a chime, and room-to-room wiring is not required. "
        "Pricing is quote-only. NodePager is free on the iPads and iPhones an office already has, and it pages device to "
        "device with no wall unit. VisiCom fits offices that want fixed wall hardware and no tablets."
    )
    head = s.hero(
        "A VisiCom alternative on the iPads you already have",
        lead,
        "/alternatives/",
        "All systems",
        trail,
        aside=s.board_aside(),
    )
    side = s.section(
        "Side by side",
        s.table(
            "23 December 2026",
            ["", "NodePager", "VisiCom"],
            [
                ["Hardware or platform", "iPad and iPhone", "Wireless wall mount units"],
                ["Price as published", "Free", "Quote only"],
                ["Internet needed", "Not used", "Not required"],
                ["Voice or intercom", "None", "Visual display and chime"],
                ["Room status board", "Ready, Paged, Occupied, Hold", "Person and room code on each unit"],
            ],
        )
        + f"<p class=\"note\">VisiCom facts from {s.a('https://www.visicom.info/', 'visicom.info')} and its literature, checked 23 December 2026. System price is not published.</p>"
        + s.faq_html(VISICOM_FAQ),
        "table",
    )
    extra = s.section(
        "What VisiCom does that NodePager does not",
        "<p>VisiCom puts a dedicated wall unit in the room, with a visual display and a chime, and no tablet to keep open. NodePager uses iPads and iPhones. It has no wall unit, no voice and no intercom.</p>",
        "extra",
    )
    better = s.section(
        "When VisiCom fits better",
        "<p>Choose VisiCom if the office wants dedicated fixed wall-mounted light hardware and does not want iPads in the rooms. NodePager fits offices that already have iPads or iPhones and want a free local board.</p>",
        "better",
    )
    mark = s.section(
        "Sources and trademark",
        f"<p>Checked 23 December 2026. VisiCom is a trademark of its owner. Benson Hunt Technologies is not affiliated with VisiCom and does not repair VisiCom hardware. See {s.a('/alternatives/', 'all systems')}, {s.a('/dental-office-paging/', 'dental office paging system')} and {s.a('/setup/', 'setup')}.</p>",
        "mark",
    )
    return head + side + extra + better + mark + s.end()


def howto_node() -> dict:
    return {
        "@type": "HowTo",
        "@id": f"{ORIGIN}/setup/#howto",
        "name": "Set up NodePager in four steps",
        "step": [
            {
                "@type": "HowToStep",
                "position": i + 1,
                "name": name,
                "text": text,
            }
            for i, (name, text) in enumerate(s.SETUP_STEPS)
        ],
    }


def item_list() -> dict:
    products = [
        ("NodePager", f"{ORIGIN}/"),
        ("Comlite", f"{ORIGIN}/comlite-alternative/"),
        ("BlueNote", f"{ORIGIN}/bluenote-alternative/"),
        ("Venga", f"{ORIGIN}/venga-alternative/"),
        ("VisiCom", f"{ORIGIN}/visicom-alternative/"),
        ("AltoSignal", f"{ORIGIN}/vs-altosignal/"),
        ("Dental Signal", f"{ORIGIN}/dental-signal-alternative/"),
        ("VisitPing", "https://visitping.com/"),
        ("MMCall", "https://mmcallus.com/medical/call-button-system"),
        ("Status Light Systems", "https://statuslightsystems.com/"),
        ("DOC", "https://www.doc.healthcare/"),
    ]
    return {
        "@type": "ItemList",
        "@id": f"{ORIGIN}/alternatives/#list",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": name, "url": url}
            for i, (name, url) in enumerate(products)
        ],
    }


def article_node() -> dict:
    url = f"{ORIGIN}/replace-comlite-hardware/"
    return {
        "@type": "Article",
        "@id": url + "#article",
        "headline": "When a Comlite light panel fails: page from iPads instead",
        "datePublished": "2026-12-01",
        "dateModified": STAMP,
        "author": {"@id": f"{ORIGIN}/#org"},
        "publisher": {"@id": f"{ORIGIN}/#org"},
        "mainEntityOfPage": url,
        "image": f"{ORIGIN}/img/og.png",
        "inLanguage": "en-CA",
    }


def llms_txt() -> str:
    pages = [
        ("Home", f"{ORIGIN}/"),
        ("How it works", f"{ORIGIN}/how-it-works/"),
        ("Features", f"{ORIGIN}/features/"),
        ("Scenarios", f"{ORIGIN}/scenarios/"),
        ("Setup", f"{ORIGIN}/setup/"),
        ("Emergency alert", f"{ORIGIN}/emergency-alert/"),
        ("Dental office paging", f"{ORIGIN}/dental-office-paging/"),
        ("Medical office paging", f"{ORIGIN}/medical-office-paging/"),
        ("Optometry office paging", f"{ORIGIN}/optometry-office-paging/"),
        ("Veterinary clinic paging", f"{ORIGIN}/veterinary-clinic-paging/"),
        ("Security", f"{ORIGIN}/security/"),
        ("FAQ", f"{ORIGIN}/faq/"),
        ("Privacy", f"{ORIGIN}/privacy/"),
        ("Support", f"{ORIGIN}/support/"),
        ("Compare office paging systems", f"{ORIGIN}/alternatives/"),
        ("Failed Comlite panels", f"{ORIGIN}/replace-comlite-hardware/"),
        ("Comlite alternative", f"{ORIGIN}/comlite-alternative/"),
        ("BlueNote alternative", f"{ORIGIN}/bluenote-alternative/"),
        ("NodePager vs AltoSignal", f"{ORIGIN}/vs-altosignal/"),
        ("Venga alternative", f"{ORIGIN}/venga-alternative/"),
        ("Dental Signal alternative", f"{ORIGIN}/dental-signal-alternative/"),
        ("VisiCom alternative", f"{ORIGIN}/visicom-alternative/"),
        ("Dental office paging cost", f"{ORIGIN}/dental-office-paging-cost/"),
        ("Exam room door flags", f"{ORIGIN}/exam-room-door-flags/"),
        ("Long reference", f"{ORIGIN}/llms-full.txt"),
    ]
    lines = "\n".join(f"- [{name}]({url})" for name, url in pages)
    return f"""# NodePager

> NodePager is a free office paging app for iPad and iPhone. Each device is a room. Tap someone, then tap a room, and that room flashes in their colour on every device until they tap Arrived. The solid state is Occupied. Devices page each other directly over local Wi-Fi or Bluetooth. There is no server, no account and no internet needed. Made in Canada by Benson Hunt Technologies.

## Key facts

- Price: free on the Apple App Store. No subscription, no per-device fee, no account. The office supplies the iPads or iPhones.
- App Store: {APP}
- Devices: iPhone and iPad on iOS or iPadOS 26.0 or later. iPhone stays in portrait, including iPhone Duo. iPad works in portrait or landscape. Not for Mac, Windows, Android or the web.
- Network: local peer-to-peer Wi-Fi (Bonjour), or encrypted Bluetooth (about 10 metres per hop, up to 7 hops). The internet is not used in either mode.
- App Store 12.3.6: optional display name such as Dr. Anh; ten light and dark preset swatches plus a full colour wheel; emergency screen stays red; 20 bundled tones per person, synced across devices; larger iPad EMERGENCY button.
- Power cut: Bluetooth mode keeps paging on device batteries. Wi-Fi mode needs the router powered, for example on a UPS.
- The app must stay open on each device to take part and to alert.
- Paging: tap a person, then a room. The room flashes in the person's colour with a wait timer until they tap Arrived. The solid state is Occupied. Each person can have their own colour and page sound. Each device has a Silence switch.
- Emergency: press and hold. Every joined device shows a red screen and an alarm. It stays inside the office. It does not call 911 or any monitoring service.
- Joining: a 6-digit Join PIN, confirmed by a member already in the office, with limited tries. A separate Admin PIN guards renaming, removing and resetting.
- Privacy: no account and no paging server. Names, rooms and pages stay on the office devices. The App Store label lists crash and performance diagnostics, not linked to you. {COMPLIANCE} NodePager is not a medical device.
- Not included: chat or voice, several locations on one account, Android, Windows, Mac or web versions.
- Publisher: Benson Hunt Technologies, {BH} Support: support@bensonhunt.com. Not related to Node.js or PagerDuty.

## Answers to common questions

- Does it work without the internet? Yes. The internet is not used.
- What does it cost? Nothing for the app. Devices, mounts and chargers are the office's own.
- Does it replace a wall light panel? It replaces the room signal, not the wiring. It does not connect to, repair or service any hardware panel.

## Compared with other systems (from each vendor's public pages, checked 23 December 2026)

- Comlite: Windows software (LAN4000), $34.99 to $59.99 a month per office. Wall panels stopped being made in July 2011. https://comliteinfo.com/
- BlueNote Communicator: Windows software on the office network, no cloud, $835 Core or $995 Plus one-time. https://www.bluenotesoftware.com/
- Venga: Windows server and PCs, from $37.90 a month for up to 10 computers. https://vengapaging.com/ Comparison: {ORIGIN}/venga-alternative/
- VisiCom: dedicated wireless wall mount units, no computer or internet needed, price not published on the pages checked. https://www.visicom.info/ Comparison: {ORIGIN}/visicom-alternative/
- AltoSignal: paid cloud service with an account, apps on most platforms, local delivery on the office network during an outage, $25 a month for 5 devices. https://altosignal.com/
- Dental Signal: iPad and iPhone app with a browser version, works over the internet, free for 3 devices then $11.99 a month. App Store, SIMPLEAI LLC. Comparison: {ORIGIN}/dental-signal-alternative/
- VisitPing: $149 a month per office, requires an Open Dental server, US App Store. https://visitping.com/
- MMCall: dedicated wireless hardware, $490 starter plus $115 per call button and $125 per watch. https://mmcallus.com/medical/call-button-system
- Status Light Systems: $7,500 per room, or $499 per room plus $149 a month per room. https://statuslightsystems.com/
- DOC: iPhone and Apple Watch app in invite-only beta, uses a server, pricing not set. https://www.doc.healthcare/
- Cost comparison: {ORIGIN}/dental-office-paging-cost/
- Door flags: {ORIGIN}/exam-room-door-flags/
- Each of these fits some offices better than NodePager: Windows PCs in every room, Android, several locations, voice, chat, fixed hardware, radios and earpieces, or devices that cannot run iOS 26.

## Pages

{lines}
"""


def llms_full() -> str:
    def qa(pairs: list[tuple[str, str, str]]) -> str:
        return "\n\n".join(f"### {q}\n\n{a}" for _, q, a in pairs)

    return f"""# NodePager

NodePager is a free office paging app for iPad and iPhone, made by Benson Hunt Technologies ({BH}). The facts below match the public site at {ORIGIN}/. The live App Store version described here is 12.3.6.

## Key facts

- Price: free. No subscription, no per-device fee, no account. The office supplies the devices.
- App Store: {APP}
- Devices: iPhone and iPad on iOS or iPadOS 26.0 or later. iPhone stays in portrait, including iPhone Duo: outer scrolling board and unfolded fitted board. iPad works in portrait or landscape. Not Mac, Windows, Android or the web.
- Network: local peer-to-peer Wi-Fi (Bonjour), or encrypted Bluetooth of about 10 metres per hop and up to 7 hops. No server and no internet in either mode. Bluetooth mode keeps paging on device batteries during a power or Wi-Fi outage.
- Power: Bluetooth keeps paging on device batteries. Wi-Fi needs the router powered, for example on a UPS. Wi-Fi client isolation, common on guest networks, can block joining.
- The app must stay open and the device must stay awake. A locked or closed device may not alert.
- States: Ready, Paged, Occupied, Hold, Timer, Timer Done, and Emergency. Arrived is the button staff tap. Finished is the button that clears a room. Neither is a state.
- Paging: tap a person, then a room. The room flashes in that person's colour until they tap Arrived, and the room shows Occupied in their colour. Several people can be paged to one room, and their colours take turns. Each person can have an optional display name such as Dr. Anh, ten light and dark preset swatches plus a full colour wheel, and one of 20 bundled tones synced across devices. The emergency screen stays red. iPad has a larger EMERGENCY button. Each device has a Silence switch. The app does not vibrate.
- Rooms: names are free-form. Hide Room keeps a non-room device off the board. Offices beyond dental and medical include optometry, veterinary, chiropractic and medspa.
- Other room states: Hold (orange tint, raised hand), Timer, and Timer Done. A desk device can hide its room and still send pages.
- Emergency: hold the button. Every joined device shows a full-screen red alarm. Staff can tap I'm Responding or Silence. Internal only. It does not call 911. NodePager is not a medical device.
- PINs: a 6-digit Join PIN with limited wrong tries, confirmed by a member. A separate Admin PIN for rename, remove and reset.
- Privacy: no account, no tracking, no analytics SDK. Names, rooms and pages stay on the office devices. The App Store label lists crash and performance diagnostics as Data Not Linked to You. {COMPLIANCE}
- Publisher: Benson Hunt Technologies. Support: support@bensonhunt.com. Not related to Node.js or PagerDuty.

## Network detail

Wi-Fi mode uses Bonjour service _nodepager._tcp on the office LAN. The router must stay powered. Joins are member-authenticated. Room names are part of the announcement. Page content is not.

Bluetooth mode relays from device to device with no router. Bluetooth frames and join secrets are encrypted with ChaChaPoly. Secrets are stored in the iOS Keychain. Local Wi-Fi joins are member-authenticated.

iOS asks for Location only during Wi-Fi setup, and only to read the Wi-Fi name. NodePager does not read or store a map position. Bluetooth setup does not need the permission.

## What an outage does

- Internet down, router up: both modes keep paging.
- Router off: Bluetooth keeps paging on battery. Wi-Fi mode stops.
- One device off: the others keep paging. There is no main device.
- App closed or device asleep: that device may not alert.
- Two offices in one building stay separate when their Join PINs differ.

## FAQ

{qa(s.PAGE_FAQ)}

## Security questions

{qa(s.SEC_FAQ)}

## Comparisons, checked 23 December 2026

Comlite LAN4000 is Windows software at $34.99 to $59.99 a month. The licence is tied to a computer's MAC address. Wall panels (LCS4000, LAS4000, LCS4100, LAS4100) stopped being made in July 2011. Plug-in models signal over building AC wiring. NodePager does not repair or connect to panels. Benson Hunt does not service Comlite hardware. Comlite fits offices that want Windows PCs and phone support.

BlueNote Communicator is Windows software on the office LAN, with no cloud and a one-time Core or Plus licence. Remote View is a browser on that network, not a native iPad app. It fits offices that want Windows PCs and richer light features. NodePager is not built to carry patient information in a light.

AltoSignal is a paid cloud service with an account, local delivery on the office network during an outage, and apps on most platforms, at $25 a month for 5 devices. It fits Android, several locations, chat or a watch. NodePager has no cloud and no account.

Venga runs on a Windows server or workstation, including Windows tablets, from $39.90 a month per office up to 10 workstations ($37.90 annual, $35.91 two-year, plus $3.99 per extra workstation, no setup fee, 3-week trial). It offers spoken pages, secure messaging, cell-phone texting, zones, split pages and timers. See {ORIGIN}/venga-alternative/. VisiCom sells wireless wall mount units with a visual display and chime, needs no room-to-room wiring, and keeps system pricing quote-only. It fits offices that want fixed hardware and no tablets. See {ORIGIN}/visicom-alternative/. Dental Signal runs on iPhone, iPad (iOS 12 or later) and a web browser, works over an internet connection, and is free for 3 devices then $11.99 a month for up to 15 devices plus $0.50 per extra device. It offers custom messages, 3 urgency levels and signal history. See {ORIGIN}/dental-signal-alternative/. VisitPing is $149 a month per office, needs an Open Dental server, and lists a US App Store app. MMCall is dedicated wireless hardware at $490 for the starter, $115 per call button and $125 per watch. Status Light Systems lists $7,500 per room, or $499 per room plus $149 a month per room. DOC is an invite-only beta that uses a server. Pricing was not set on the pages checked. Worked 1-year and 3-year software totals are on {ORIGIN}/dental-office-paging-cost/. Exam room door flags compared with an iPad board are on {ORIGIN}/exam-room-door-flags/.

## Pages

- {ORIGIN}/
- {ORIGIN}/how-it-works/
- {ORIGIN}/features/
- {ORIGIN}/scenarios/
- {ORIGIN}/setup/
- {ORIGIN}/emergency-alert/
- {ORIGIN}/dental-office-paging/
- {ORIGIN}/medical-office-paging/
- {ORIGIN}/optometry-office-paging/
- {ORIGIN}/veterinary-clinic-paging/
- {ORIGIN}/security/
- {ORIGIN}/faq/
- {ORIGIN}/privacy/
- {ORIGIN}/support/
- {ORIGIN}/alternatives/
- {ORIGIN}/replace-comlite-hardware/
- {ORIGIN}/comlite-alternative/
- {ORIGIN}/bluenote-alternative/
- {ORIGIN}/vs-altosignal/
- {ORIGIN}/venga-alternative/
- {ORIGIN}/dental-signal-alternative/
- {ORIGIN}/visicom-alternative/
- {ORIGIN}/dental-office-paging-cost/
- {ORIGIN}/exam-room-door-flags/
- {ORIGIN}/llms.txt
"""


SECURITY_HEADERS = """  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin
  X-Frame-Options: DENY
  Permissions-Policy: accelerometer=(), camera=(), geolocation=(), gyroscope=(), microphone=(), payment=(), usb=()
  Content-Security-Policy: default-src 'self'; script-src 'none'; style-src 'self'; img-src 'self'; font-src 'self'; base-uri 'self'; form-action 'none'; frame-ancestors 'none'; object-src 'none'; upgrade-insecure-requests
  Cross-Origin-Opener-Policy: same-origin
  Strict-Transport-Security: max-age=31536000; includeSubDomains; preload
"""


SHOTS = (
    "ipad-board",
    "ipad-paging",
    "iphone-board",
    "iphone-paging",
    "iphone-emergency",
)


def shot_quality(name: str) -> int:
    if name in ("iphone-board", "iphone-paging"):
        return 36
    if name == "iphone-emergency":
        return 62
    return 72


def write_shot(src: Path, dest: Path, width: int, quality: int) -> None:
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-loglevel",
            "error",
            "-i",
            str(src),
            "-vf",
            f"scale={width}:-2:flags=lanczos",
            "-c:v",
            "libwebp",
            "-quality",
            str(quality),
            str(dest),
        ],
        check=True,
    )


def prepare_assets() -> None:
    img = DIST / "img"
    img.mkdir(parents=True, exist_ok=True)
    (DIST / "css").mkdir(parents=True, exist_ok=True)
    css = (ROOT / "site.css").read_bytes()
    digest = hashlib.sha256(css).hexdigest()[:8]
    hashed = f"site.{digest}.css"
    css_dir = DIST / "css"
    (css_dir / "site.css").write_bytes(css)
    (css_dir / hashed).write_bytes(css)
    for old in css_dir.glob("site.*.css"):
        if old.name != hashed:
            old.unlink()
    s.CSS_HREF = f"/css/{hashed}"
    for src in (ROOT / "assets" / "img").glob("*.svg"):
        shutil.copy(src, img / src.name)
    for name in SHOTS:
        src = ROOT / "assets" / "screens" / f"{name}.webp"
        quality = shot_quality(name)
        write_shot(src, img / f"{name}-600.webp", 600, quality)
        write_shot(src, img / f"{name}-400.webp", 400, quality)
        if not name.startswith("iphone"):
            write_shot(src, img / f"{name}-700.webp", 700, 64)
        full = img / f"{name}.webp"
        if full.is_file():
            full.unlink()
    folder = s.uploads()
    og = folder / "social-card-with-icon_4673.png"
    if og.is_file():
        shutil.copy(og, img / "og.png")


def write_meta() -> None:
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

User-agent: Bingbot
Allow: /

Sitemap: https://nodepager.com/sitemap.xml
""",
        encoding="utf-8",
    )
    urls = [
        "/",
        "/how-it-works/",
        "/features/",
        "/scenarios/",
        "/setup/",
        "/emergency-alert/",
        "/dental-office-paging/",
        "/medical-office-paging/",
        "/optometry-office-paging/",
        "/veterinary-clinic-paging/",
        "/security/",
        "/faq/",
        "/privacy/",
        "/support/",
        "/alternatives/",
        "/replace-comlite-hardware/",
        "/comlite-alternative/",
        "/bluenote-alternative/",
        "/vs-altosignal/",
        "/venga-alternative/",
        "/dental-signal-alternative/",
        "/visicom-alternative/",
        "/dental-office-paging-cost/",
        "/exam-room-door-flags/",
    ]
    body = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for url in urls:
        body.append("  <url>")
        body.append(f"    <loc>{ORIGIN}{url}</loc>")
        body.append(f"    <lastmod>{STAMP}</lastmod>")
        body.append("  </url>")
    body.append("</urlset>")
    (DIST / "sitemap.xml").write_text("\n".join(body) + "\n", encoding="utf-8")
    (DIST / "llms.txt").write_text(llms_txt().rstrip() + "\n", encoding="utf-8")
    (DIST / "llms-full.txt").write_text(llms_full().rstrip() + "\n", encoding="utf-8")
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
    immutable = "  Cache-Control: public, max-age=31536000, immutable\n"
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
        SECURITY_HEADERS + short_cache,
        "/css/site.*.css",
        SECURITY_HEADERS + immutable,
        "/img/*",
        SECURITY_HEADERS + long_cache,
        "/favicon.ico",
        SECURITY_HEADERS + long_cache,
        "/apple-touch-icon.png",
        SECURITY_HEADERS + long_cache,
    ]
    (DIST / "_headers").write_text("\n".join(blocks), encoding="utf-8")


def not_found() -> str:
    return """<section class="band hero"><div class="wrap">
  <h1>Page not found</h1>
  <p class="lead">That address is not on this site. NodePager is a free office paging app for iPad and iPhone. Devices page each other over Wi-Fi or Bluetooth, with no server and no account.</p>
  <div class="cta"><a class="btn" href="/">Home</a></div>
</div></section>"""


def main() -> None:
    prepare_assets()
    home_graph = [
        s.org_node(),
        s.website_node(),
        s.app_full(),
        {
            "@type": "WebPage",
            "@id": f"{ORIGIN}/#webpage",
            "url": f"{ORIGIN}/",
            "name": "NodePager: Free Office Paging App for iPad and iPhone",
            "isPartOf": {"@id": f"{ORIGIN}/#website"},
            "about": {"@id": f"{ORIGIN}/#app"},
            "inLanguage": "en-CA",
        },
    ]
    s.write_page(
        "/",
        "NodePager: Free Office Paging App for iPad and iPhone",
        "Free office paging app for iPad and iPhone. Tap someone, tap a room, and it flashes on every device. Wi-Fi or Bluetooth, no server, no account.",
        s.home_body(),
        home_graph,
    )
    s.write_inner(
        "/how-it-works/",
        "How it works",
        "How NodePager Office Paging Works With No Server",
        "How NodePager pages over local Wi-Fi or a Bluetooth mesh with no server, account or internet, and what keeps working when internet, Wi-Fi or power fails.",
        s.how_body(),
        extra=[s.faq_node(f"{ORIGIN}/how-it-works/", s.HOW_FAQ)],
    )
    s.write_inner(
        "/features/",
        "Features",
        "NodePager Features: Colours, Sounds, Timers, Emergency",
        "NodePager room features: a colour and sound per person, wait timers, Hold and room timers, hidden desk devices and Emergency. Free on iPad and iPhone.",
        s.features_body(),
        extra=[s.faq_node(f"{ORIGIN}/features/", s.FEAT_FAQ)],
        with_features=True,
    )
    s.write_inner(
        "/scenarios/",
        "Scenarios",
        "NodePager in Use: Six Office Paging Scenarios",
        "Six illustrative NodePager moments: a busy room, internet down, a power cut, an Emergency, a quiet room and a new hire. Examples, not customers.",
        s.scenarios_body(),
    )
    s.write_inner(
        "/setup/",
        "Setup",
        "NodePager Setup: Office Paging on iPads in Four Steps",
        "Set up NodePager on iPads and iPhones: create the office, add people, join devices with the Join PIN, send a test page, and keep the app open and awake.",
        s.setup_body(),
        extra=[s.faq_node(f"{ORIGIN}/setup/", s.SETUP_FAQ), howto_node()],
    )
    s.write_inner(
        "/emergency-alert/",
        "Emergency alert",
        "In-Office Emergency Alert App for iPad and iPhone",
        "Press and hold Emergency in NodePager and every joined iPad and iPhone shows a red screen and alarm. Internal to your office. It does not call 911.",
        s.emergency_body(),
        extra=[s.faq_node(f"{ORIGIN}/emergency-alert/", s.EMERG_FAQ)],
    )
    s.write_inner(
        "/dental-office-paging/",
        "Dental office paging",
        "Dental Office Paging System: Free on iPad and iPhone",
        "Free dental office paging on iPads you already own. Tap a person and a room, and it flashes on every device. No wiring, server, account or internet.",
        s.dental_body(),
        extra=[s.faq_node(f"{ORIGIN}/dental-office-paging/", s.DENTAL_FAQ)],
    )
    s.write_inner(
        "/medical-office-paging/",
        "Medical office paging",
        "Medical Office Paging System: Free on iPad and iPhone",
        "Free medical office paging on iPads you already own. Page a person to an exam room and every device flashes. Works over Wi-Fi or Bluetooth, no server.",
        s.medical_body(),
        extra=[s.faq_node(f"{ORIGIN}/medical-office-paging/", s.MED_FAQ)],
    )
    s.write_inner(
        "/security/",
        "Security",
        "NodePager Security: Office Paging That Stays Local",
        "NodePager has no server and no account. Names, rooms and pages stay on office devices. Join PIN, Admin PIN, and what a neighbour can see.",
        security_body(),
        extra=[s.faq_node(f"{ORIGIN}/security/", s.SEC_FAQ)],
    )
    s.write_inner(
        "/faq/",
        "FAQ",
        "NodePager FAQ: Setup, Price, Privacy and Power Cuts",
        "Plain answers about NodePager: price, devices, internet, power cuts, Wi-Fi and Bluetooth, sound, Emergency, PINs, Location permission and the Admin PIN.",
        faq_body(),
        extra=[s.faq_node(f"{ORIGIN}/faq/", s.PAGE_FAQ)],
    )
    s.write_inner(
        "/privacy/",
        "Privacy",
        "NodePager Privacy Policy: No Account, No Server",
        "NodePager has no account and no paging server. Read what stays on your devices, what the App Store label lists, and why iOS asks for Location permission.",
        privacy_body(),
    )
    s.write_inner(
        "/support/",
        "Support",
        "NodePager Support: Setup, PINs and Help",
        "Get help with NodePager: install the free app, join an office with a Join PIN, fix a device that will not join, and reset a lost Admin PIN. Email support.",
        support_body(),
        kind="ContactPage",
    )
    s.write_inner(
        "/alternatives/",
        "Compare",
        "Office Paging Systems Compared: Prices Checked",
        "Wall units, Windows pop-ups, cloud apps and iPad boards compared on platform, internet and published price. Dated 23 December 2026.",
        alternatives_body(),
        extra=[s.faq_node(f"{ORIGIN}/alternatives/", s.ALT_FAQ), item_list()],
        kind="CollectionPage",
    )
    hw = f"{ORIGIN}/replace-comlite-hardware/"
    s.write_inner(
        "/replace-comlite-hardware/",
        "Failed Comlite panels",
        "Failed Comlite LCS4000 Panel? Free iPad Paging Instead",
        "Comlite LCS4000 and LAS4000 panels stopped being made in July 2011. Page rooms from iPads over Wi-Fi or Bluetooth, no rewiring. We do not repair panels.",
        hardware_body(),
        extra=[article_node(), s.faq_node(hw, s.HW_FAQ)],
        og_type="article",
    )
    s.write_inner(
        "/comlite-alternative/",
        "Comlite alternative",
        "Comlite LAN4000 Alternative: Free iPad Office Paging",
        "Comlite LAN4000 runs on Windows PCs for $34.99 to $59.99 a month. NodePager is free iPad and iPhone paging with no cloud or account.",
        comlite_body(),
        extra=[s.faq_node(f"{ORIGIN}/comlite-alternative/", s.COM_FAQ)],
    )
    s.write_inner(
        "/bluenote-alternative/",
        "BlueNote alternative",
        "BlueNote Communicator Alternative for iPad and iPhone",
        "BlueNote Communicator is serverless Windows software on the office network. NodePager is a free native iPad and iPhone app that also works over Bluetooth.",
        bluenote_body(),
        extra=[s.faq_node(f"{ORIGIN}/bluenote-alternative/", s.BN_FAQ)],
    )
    s.write_inner(
        "/vs-altosignal/",
        "AltoSignal",
        "NodePager vs AltoSignal: Office Paging With No Cloud",
        "AltoSignal is a paid cloud service with an account and local delivery. NodePager is free, with no cloud or account. Dated and sourced.",
        alto_body(),
        extra=[s.faq_node(f"{ORIGIN}/vs-altosignal/", s.AS_FAQ)],
    )
    s.write_inner(
        "/venga-alternative/",
        "Venga alternative",
        "Venga Dental Alternative: Free iPad Office Paging",
        "Venga is Windows paging and messaging from $39.90 a month. NodePager is free iPad and iPhone paging with no server, account or internet.",
        venga_body(),
        extra=[s.faq_node(f"{ORIGIN}/venga-alternative/", VENGA_FAQ)],
    )
    s.write_inner(
        "/dental-signal-alternative/",
        "Dental Signal alternative",
        "Dental Signal Alternative: Local iPad Paging, No Internet",
        "Dental Signal pages over the internet on iPad, iPhone and a browser. NodePager is free local paging on iPad and iPhone, with no internet.",
        dental_signal_body(),
        extra=[s.faq_node(f"{ORIGIN}/dental-signal-alternative/", DS_FAQ)],
    )
    s.write_inner(
        "/visicom-alternative/",
        "VisiCom alternative",
        "VisiCom Alternative: Free iPad Paging, No Wall Units",
        "VisiCom uses wireless wall units and quote-only pricing. NodePager is free iPad and iPhone paging with no wall units, server or account.",
        visicom_body(),
        extra=[s.faq_node(f"{ORIGIN}/visicom-alternative/", VISICOM_FAQ)],
    )
    s.write_inner(
        "/dental-office-paging-cost/",
        "Paging cost",
        "Dental Office Paging System Cost: 1-Year and 3-Year Guide",
        "NodePager is $0 on the App Store. Paid paging runs $11.99 to $149 a month, or $835 and up. Dated 1-year and 3-year prices.",
        cost_body(),
        extra=[s.faq_node(f"{ORIGIN}/dental-office-paging-cost/", COST_FAQ)],
    )
    s.write_inner(
        "/exam-room-door-flags/",
        "Exam room door flags",
        "Exam Room Door Flags vs iPad Room Status Board",
        "Exam room door flags show hallway status. An iPad board shows every room, who is needed, and wait time. When flags still fit.",
        flags_body(),
        extra=[s.faq_node(f"{ORIGIN}/exam-room-door-flags/", FLAG_FAQ)],
    )
    s.write_inner(
        "/optometry-office-paging/",
        "Optometry office paging",
        "Optometry Office Paging System: Free on iPad and iPhone",
        "Free optometry office paging on iPads you already have. Tap a person and a lane, and every device flashes. No server, account or internet.",
        optometry_body(),
        extra=[s.faq_node(f"{ORIGIN}/optometry-office-paging/", OPTO_FAQ)],
    )
    s.write_inner(
        "/veterinary-clinic-paging/",
        "Veterinary clinic paging",
        "Veterinary Clinic Paging System: Free on iPad and iPhone",
        "Free veterinary clinic paging on iPads you already have. Tap a person and a room, and every device flashes. Quiet visual pages, no server.",
        veterinary_body(),
        extra=[s.faq_node(f"{ORIGIN}/veterinary-clinic-paging/", VET_FAQ)],
    )
    s.write_page(
        "/404.html",
        "Page not found",
        "That address is not on the NodePager site. NodePager is a free office paging app for iPad and iPhone.",
        not_found(),
        [s.org_node(), s.app_compact()],
    )
    write_meta()
    import check_site

    code = check_site.run()
    if code:
        raise SystemExit(code)

