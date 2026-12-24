#!/usr/bin/env python3
"""Report per-page word counts, dashes, banned phrasing, schema and links.

Main-content words are the visible text inside <main>, excluding nav-like
crumbs, the tap demo, and screenshot placeholder chrome (data-skip-words).
Table cell text counts. Nav and footer do not. The demo is excluded because
the page spec says it adds no words.
"""

from __future__ import annotations

import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DIST = ROOT / "dist"
LIMIT = 60 * 1024


def stylesheet() -> Path:
    """The content-hashed file pages actually link. site.css is an unlinked copy."""
    for page in DIST.rglob("*.html"):
        match = re.search(r'href="(/css/site\.[0-9a-f]+\.css)"', page.read_text(encoding="utf-8"))
        if match:
            return DIST / match.group(1).lstrip("/")
    hashed = sorted((DIST / "css").glob("site.*.css"))
    if hashed:
        return hashed[0]
    return DIST / "css" / "site.css"

BUDGETS = {
    "/": 300,
    "/how-it-works/": 450,
    "/features/": 380,
    "/scenarios/": 400,
    "/setup/": 400,
    "/emergency-alert/": 300,
    "/dental-office-paging/": 560,
    "/medical-office-paging/": 560,
    "/optometry-office-paging/": 450,
    "/veterinary-clinic-paging/": 450,
    "/security/": 300,
    "/faq/": 700,
    "/privacy/": 450,
    "/support/": 300,
    "/alternatives/": 520,
    "/replace-comlite-hardware/": 700,
    "/comlite-alternative/": 600,
    "/bluenote-alternative/": 500,
    "/vs-altosignal/": 500,
    "/venga-alternative/": 520,
    "/dental-signal-alternative/": 520,
    "/visicom-alternative/": 520,
    "/dental-office-paging-cost/": 780,
    "/exam-room-door-flags/": 520,
}

H2S = {
    "/": [
        "How a page works",
        "When the internet or power fails",
        "Emergency stays in the office",
        "Loud or quiet",
        "Free, with nothing to sign up for",
        "Where to next",
        "Five questions",
    ],
    "/how-it-works/": [
        "The short version",
        "Wi-Fi or Bluetooth",
        "What keeps paging when something fails",
        "Joining and the two PINs",
        "Two offices in one building",
        "What it will not do",
        "Technical detail",
    ],
    "/features/": [
        "People, names and colours",
        "Rooms and what they show",
        "Sound, loud or quiet",
        "Timers and Hold",
        "Several people, one room",
        "Hide a room",
        "Emergency",
        "What is not included",
    ],
    "/scenarios/": [
        "A busy room needs Ann",
        "The internet goes down at 9:10",
        "The power goes out",
        "Someone holds Emergency",
        "A quiet consult room",
        "A new hire joins",
        "Try it in your office",
    ],
    "/setup/": [
        "Before you start",
        "Step 1: create the office",
        "Step 2: add people",
        "Step 3: join the other devices",
        "Step 4: send a test page",
        "Keep devices awake",
        "If a device will not join",
    ],
    "/emergency-alert/": [
        "What happens when someone holds Emergency",
        "Responding and silencing",
        "What it does not do",
        "Make it work on the day",
        "Where it fits in your emergency plan",
    ],
    "/dental-office-paging/": [
        "A day in the operatory",
        "Reception to operatory",
        "Replacing old wall light panels",
        "Dental office communication, intercom and light systems",
        "Colours and sounds for a team",
        "What a dental office needs",
        "Dental office paging FAQ",
        "Compare other systems",
    ],
    "/medical-office-paging/": [
        "Front desk to exam room",
        "Colours, rooms and wait timers",
        "Doctor office paging, call lights and exam room status",
        "Replacing an outdated medical office communication system",
        "When the internet or power fails",
        "What it is not",
        "Other kinds of office",
        "Compare other systems",
    ],
    "/optometry-office-paging/": [
        "A sample clinic path",
        "Free-form names and Hide Room",
        "Colours, tones and the network",
        "Honest limits",
        "Related pages",
    ],
    "/veterinary-clinic-paging/": [
        "A sample clinic path",
        "Quiet visual paging",
        "Wi-Fi or Bluetooth",
        "Honest limits",
        "Related pages",
    ],
    "/security/": [
        "Local only",
        "Join PIN and Admin PIN",
        "What a neighbour can see",
        "What is collected",
        "Compliance claims",
    ],
    "/faq/": [
        "Basics",
        "Internet, Wi-Fi and power",
        "Sound and colour",
        "Emergency and security",
        "Joining and PINs",
        "Not included",
    ],
    "/privacy/": [
        "Who we are",
        "The short version",
        "What stays on the devices",
        "What is collected",
        "Why iOS asks for Location",
        "What other devices can see",
        "This website",
        "Contact",
    ],
    "/support/": [
        "Getting started",
        "A device will not join",
        "Forgot the Admin PIN",
        "What to include in an email",
    ],
    "/alternatives/": [
        "Four kinds of system",
        "The comparison table",
        "Which fits which office",
        "Where NodePager is the wrong choice",
        "Sources and dates",
    ],
    "/replace-comlite-hardware/": [
        "What was on the wall",
        "Why plug-in panels lose the signal",
        "The LAS4000 voice button",
        "What offices do now",
        "Paging without rewiring",
        "When another option fits better",
        "Sources and what we do not do",
    ],
    "/comlite-alternative/": [
        "Side by side, 5 December 2026",
        "The real difference",
        "When Comlite fits better",
        "What this comparison will not decide",
        "Trademark and sources",
    ],
    "/bluenote-alternative/": [
        "Side by side",
        "What BlueNote does that NodePager does not",
        "When BlueNote fits better",
        "Sources and trademark",
    ],
    "/vs-altosignal/": [
        "Side by side",
        "What AltoSignal says about local delivery",
        "When AltoSignal fits better",
        "Sources and trademark",
    ],
    "/venga-alternative/": [
        "Side by side",
        "What Venga does that NodePager does not",
        "When Venga fits better",
        "Sources and trademark",
    ],
    "/dental-signal-alternative/": [
        "Side by side",
        "What Dental Signal does that NodePager does not",
        "When Dental Signal fits better",
        "Sources and trademark",
    ],
    "/visicom-alternative/": [
        "Side by side",
        "What VisiCom does that NodePager does not",
        "When VisiCom fits better",
        "Sources and trademark",
    ],
    "/dental-office-paging-cost/": [
        "Published prices over 1 and 3 years",
        "What NodePager does not include",
        "Cost questions",
        "Sources",
    ],
    "/exam-room-door-flags/": [
        "What door flags do",
        "Where door flags break down",
        "What a shared iPad board shows",
        "When door flags fit better",
        "Door flag questions",
        "Related pages",
    ],
}

BANNED = [
    "seamless",
    "elevate",
    "unlock",
    "robust",
    "cutting-edge",
    "cutting edge",
    "game-changer",
    "game changer",
    "empower",
    "leverage",
]

PHRASES = [
    "portrait only",
    "single window",
    "uiapplicationsupportsmultiplescenes",
    "zero collected",
    "collects nothing",
    "nothing collected",
    "collect nothing",
    "page history",
    "doctor queue",
    "end-to-end",
    "end to end",
]

DASHES = ("\u2014", "\u2013", "\u2012", "&mdash;", "&ndash;", "&#8212;", "&#8211;", "&#x2014;", "&#x2013;")
ACTS = ("HIPAA", "PHIPA", "HIA", "PIPEDA")
SKIP_TAGS = {"script", "style", "svg", "noscript"}
VOID_TAGS = {
    "area",
    "base",
    "br",
    "col",
    "embed",
    "hr",
    "img",
    "input",
    "link",
    "meta",
    "param",
    "source",
    "track",
    "wbr",
}


class Extract(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.capture = 0
        self.skip = 0
        self.flags: list[bool] = []
        self.parts: list[str] = []
        self.h2: list[str] = []
        self._h2 = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag in VOID_TAGS:
            return
        ad = {k: v or "" for k, v in attrs}
        if tag == "main":
            self.capture += 1
        inc = self.capture > 0 and (tag in SKIP_TAGS or "data-skip-words" in ad)
        if inc:
            self.skip += 1
        self.flags.append(inc)
        if self.capture and self.skip == 0 and tag == "h2":
            self._h2 = True
            self.h2.append("")

    def handle_endtag(self, tag: str) -> None:
        if self.flags:
            if self.flags.pop():
                self.skip = max(0, self.skip - 1)
        if tag == "h2":
            self._h2 = False
        if tag == "main" and self.capture:
            self.capture -= 1

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        return

    def handle_data(self, data: str) -> None:
        if self.capture and self.skip == 0:
            self.parts.append(data)
            if self._h2 and self.h2:
                self.h2[-1] += data


def words(text: str) -> list[str]:
    text = re.sub(r"\s+", " ", text).strip()
    if not text:
        return []
    return text.split(" ")


def page_path(path: Path) -> str:
    if path.name == "404.html":
        return "/404.html"
    if path.parent == DIST:
        return "/"
    return "/" + path.parent.relative_to(DIST).as_posix() + "/"


def attr_text(html: str) -> str:
    bits = re.findall(r'<(?:meta|img|div|a|input|figure)\b[^>]*>', html, flags=re.I)
    found: list[str] = []
    for bit in bits:
        for name in ("content", "alt", "aria-label", "content"):
            m = re.search(rf'{name}="([^"]*)"', bit, flags=re.I)
            if m:
                found.append(m.group(1))
    title = re.search(r"<title>(.*?)</title>", html, flags=re.S)
    if title:
        found.append(title.group(1))
    desc = re.search(r'<meta name="description" content="([^"]*)"', html)
    if desc:
        found.append(desc.group(1))
    return "\n".join(found)


def lead_words(html: str) -> int | None:
    m = re.search(r'<p class="lead">(.*?)</p>', html, flags=re.S)
    if not m:
        return None
    text = re.sub(r"<[^>]+>", " ", m.group(1))
    return len(words(text))


def run() -> int:
    problems: list[str] = []
    css_path = stylesheet()
    css_size = css_path.stat().st_size if css_path.is_file() else 0
    print("NodePager copy check")
    print(f"CSS {css_path.name} {css_size} bytes")
    print(f"{'page':<32} {'words':>5} {'budget':>6} {'html':>7} {'html+css':>8}  notes")

    html_pages = sorted(DIST.rglob("*.html"))
    for path in html_pages:
        raw = path.read_text(encoding="utf-8")
        if 'href="/css/site.css"' in raw:
            problems.append(f"{page_path(path)} links unhashed /css/site.css")
        rel = page_path(path)
        parser = Extract()
        parser.feed(raw)
        count = len(words("".join(parser.parts)))
        budget = BUDGETS.get(rel)
        size = path.stat().st_size
        total = size + css_size
        notes: list[str] = []
        if budget is not None and count > budget:
            problems.append(f"{rel} is {count} words, budget {budget}")
            notes.append("OVER")
        if total > LIMIT and rel != "/404.html":
            problems.append(f"{rel} HTML+CSS is {total} bytes")
            notes.append("SIZE")
        lead = lead_words(raw)
        if budget is not None:
            if lead is None:
                problems.append(f"{rel} has no lead")
            elif not 40 <= lead <= 60:
                problems.append(f"{rel} lead is {lead} words")
                notes.append(f"lead {lead}")
        h2 = [re.sub(r"\s+", " ", item).replace("\u2011", "-").strip() for item in parser.h2]
        expect = H2S.get(rel)
        if expect is not None:
            expect = expect + ["Try it in your office today."]
        if expect is not None and h2 != expect:
            problems.append(f"{rel} H2s {h2} != {expect}")
            notes.append("H2")
        h1 = re.findall(r"<h1[\s>]", raw)
        if rel != "/404.html" and len(h1) != 1:
            problems.append(f"{rel} has {len(h1)} h1 tags")
        desc = re.search(r'<meta name="description" content="([^"]*)"', raw)
        if desc and len(desc.group(1)) > 155:
            problems.append(f"{rel} meta description is {len(desc.group(1))} characters")
            notes.append("META")
        title = re.search(r"<title>(.*?)</title>", raw, flags=re.S)
        if title and rel != "/404.html" and len(title.group(1)) > 60:
            problems.append(f"{rel} title is {len(title.group(1))} characters")
            notes.append("TITLE")
        blob = raw + "\n" + attr_text(raw)
        low = blob.lower()
        for phrase in PHRASES:
            if phrase in low:
                problems.append(f"{rel} contains {phrase!r}")
                notes.append(phrase)
        for word in BANNED:
            if re.search(rf"\b{re.escape(word)}\b", low):
                problems.append(f"{rel} banned word {word}")
                notes.append(word)
        if re.search(r"\bsilent(?:ly)?\b", low):
            problems.append(f"{rel} says silent")
            notes.append("silent")
        if re.search(r'"@type"\s*:\s*"Person"', raw):
            problems.append(f"{rel} has a Person node")
        for act in ACTS:
            if act in raw or act.lower() in low:
                notes.append(act)
        mark = " ".join(notes)
        budget_s = str(budget) if budget else "-"
        print(f"{rel:<32} {count:5d} {budget_s:>6} {size:7d} {total:8d}  {mark}")

        for block in re.findall(
            r'<script type="application/ld\+json">\s*(.*?)\s*</script>',
            raw,
            flags=re.S,
        ):
            try:
                json.loads(block)
            except json.JSONDecodeError as exc:
                problems.append(f"{rel} JSON-LD {exc}")

    text_files = [
        p
        for p in DIST.rglob("*")
        if p.is_file() and p.suffix.lower() not in {".png", ".jpg", ".jpeg", ".webp", ".ico", ".svg"}
    ]
    for path in text_files:
        data = path.read_text(encoding="utf-8")
        lowered = data.lower()
        if any(token in data or token in lowered for token in DASHES):
            problems.append(f"dash in {path.relative_to(DIST)}")
        if "1912340" in data:
            problems.append(f"1912340 in {path.relative_to(DIST)}")
        for phrase in ("portrait only", "single window"):
            if phrase in lowered:
                problems.append(f"{phrase!r} in {path.relative_to(DIST)}")

    hrefs: set[str] = set()
    for path in DIST.rglob("*.html"):
        text = path.read_text(encoding="utf-8")
        for href in re.findall(r'href="([^"]+)"', text):
            if href.startswith("/") and not href.startswith("//"):
                hrefs.add(href.split("#", 1)[0])
    for name in ("llms.txt", "llms-full.txt"):
        body = (DIST / name).read_text(encoding="utf-8")
        for url in re.findall(r"https://nodepager\.com(/[^\s)]*)", body):
            hrefs.add(url.split("#", 1)[0])
        wc = len(words(body))
        print(f"{name:<32} {wc:5d} words")
    missing = []
    for href in sorted(hrefs):
        if href in {"/", ""}:
            continue
        target = DIST / href.strip("/")
        if not (target.is_file() or (target / "index.html").is_file()):
            missing.append(href)
    if missing:
        problems.append("missing links: " + ", ".join(missing))

    future = [
        "/exam-room-status-lights/",
        "/cost/",
        "/vs-dental-signal/",
        "/vs-doc/",
        "/about/",
        "/changelog/",
        "/paging-vs-intercom/",
    ]
    blob = "\n".join(p.read_text(encoding="utf-8") for p in DIST.rglob("*") if p.suffix in {".html", ".txt", ".xml"})
    for slug in future:
        if slug in blob:
            problems.append(f"link to unbuilt page {slug}")

    print()
    if problems:
        print(f"{len(problems)} problem(s):")
        for item in problems:
            print(f"- {item}")
        return 1
    print("No problems.")
    return 0


if __name__ == "__main__":
    sys.exit(run())
