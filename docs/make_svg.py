"""Draws how-it-works.svg for Chakravyuh: sync fast-reply path vs async
extraction path, matching the card style of langgraph-mac-agent/docs/how-it-works.svg.

uv run --no-project python docs/make_svg.py
"""

from html import escape
from pathlib import Path

STEPS = [
    {"node": "api", "mood": "on", "edge": None,
     "say": "POST / checks x-api-key with hmac.compare_digest before reading JSON.",
     "log": "auth: ok (constant-time)", "panel": "auth"},
    {"node": "classify", "mood": "bad", "edge": "api>classify",
     "say": "Llama 3.1 8B classifies the message into a typed ScamClassification schema.",
     "log": "classify: is_scam=True (KYC)", "panel": "classify"},
    {"node": "persona", "mood": "on", "edge": "classify>persona",
     "say": "Loads or builds a victim PersonaProfile (style, typo rate, typing speed).",
     "log": "persona: cached / generated", "panel": "persona"},
    {"node": "reply", "mood": "good", "edge": "persona>reply",
     "say": "Generates a short reply, humanizes punctuation/typos, and returns 200 OK.",
     "log": "reply: 200 OK (sync path)", "panel": "reply"},
    {"node": "extract", "mood": "wait", "edge": "api>extract",
     "say": "BackgroundTask runs Llama 3.3 70B to extract UPI IDs, phones, and accounts.",
     "log": "bg: extract_intelligence_async", "panel": "extract"},
    {"node": "report", "mood": "good", "edge": "extract>report",
     "say": "Regex checks UPI format; if intel is found, POSTs payload to GUVI callback.",
     "log": "report: POST to GUVI callback", "panel": "report"},
]

AT = {
    "api": (86, 130),
    "classify": (254, 130),
    "persona": (422, 130),
    "reply": (422, 268),
    "extract": (254, 268),
    "report": (86, 268),
}
LABELS = {
    "api": "POST /",
    "classify": "classify",
    "persona": "persona",
    "reply": "reply",
    "extract": "extract (bg)",
    "report": "report",
}
EDGES = {
    "api>classify": "M144 130H196",
    "classify>persona": "M312 130H364",
    "persona>reply": "M422 153V245",
    "api>extract": "M108 153C135 205 170 238 206 245",
    "extract>report": "M196 268H144",
}

SECONDS, n = 2.6, len(STEPS)
total = SECONDS * n
frames, body = [], []


def shown(name, on):
    stops, last = [], None
    for i in range(n):
        now = int(i in on)
        if now != last:
            stops.append(f"{100 * i / n:.3f}%{{opacity:{now}}}")
        last = now
    stops.append(f"100%{{opacity:{last}}}")
    frames.append(f"@keyframes {name}{{{''.join(stops)}}}.{name}{{animation:{name} {total}s step-end infinite}}")


def when(name, on, markup, still=False):
    shown(name, on)
    body.append(f'<g class="{name}{"" if still else " hide"}">{markup}</g>')


body.append('<rect class="card" x="1" y="1" width="998" height="478" rx="18"/>')

# Left pipeline diagram
body.append('<g transform="translate(24 28)">')
body.append('<text x="16" y="34" class="lead-title">Chakravyuh request lifecycle</text>')
body.append('<text x="16" y="56" class="small">Top row: fast synchronous reply · Bottom row: async extraction task</text>')

for d in EDGES.values():
    body.append(f'<path class="edge" d="{d}" marker-end="url(#tip)"/>')
for key, d in EDGES.items():
    on = {i for i, s in enumerate(STEPS) if s["edge"] == key}
    if on:
        when("e-" + key.replace(">", "-"), on, f'<path class="edge-on" d="{d}"/>')

# Subtle group tags
body.append('<text x="254" y="88" class="tag" text-anchor="middle">SYNC · llama-3.1-8b-instant</text>')
body.append('<text x="170" y="322" class="tag" text-anchor="middle">ASYNC · llama-3.3-70b-versatile</text>')

for name, (x, y) in AT.items():
    box = f'x="{x - 58}" y="{y - 23}" width="116" height="46" rx="12"'
    body.append(f'<rect class="box" {box}/>')
    for mood in ("on", "good", "bad", "wait"):
        on = {i for i, s in enumerate(STEPS) if s["node"] == name and s["mood"] == mood}
        if on:
            when(f"n-{name}-{mood}", on, f'<rect class="{mood}" {box}/>')
    body.append(f'<text class="name" x="{x}" y="{y + 6}">{LABELS[name]}</text>')
body.append('</g>')

# Step caption & progress bar
for i, s in enumerate(STEPS):
    when(
        f"s{i}", {i},
        f'<text x="40" y="394" class="lead">{LABELS[s["node"]]}</text>'
        f'<text x="40" y="424" class="say">{escape(s["say"])}</text>',
        still=(i == n - 1),
    )
body.append('<rect class="track" x="40" y="446" width="530" height="4" rx="2"/>'
            '<rect class="bar" x="40" y="446" width="530" height="4" rx="2"/>')

# Right inspector card
body.append('<g transform="translate(600 28)">')
body.append('<rect class="web" width="374" height="236" rx="12"/>'
            '<path class="edge" d="M0 40H374"/>'
            '<text x="16" y="26" class="small">Guardrails &amp; output schema</text>')

PANELS = {
    "auth": [
        ("Auth check", "x-api-key verified first"),
        ("Fail closed", "Min 16-char secret on startup"),
        ("Input caps", "4,000 chars · 5,000 sessions"),
    ],
    "classify": [
        ("Schema", "ScamClassification (Pydantic)"),
        ("Fields", "is_scam, confidence, reason"),
        ("Example", "KYC Fraud · temp=0"),
    ],
    "persona": [
        ("Schema", "PersonaProfile (Pydantic)"),
        ("Controls", "style, typo_rate (delay=0.5s in API)"),
        ("Memory", "In-memory dict fallback (Redis cfg)"),
    ],
    "reply": [
        ("Humanize", "Lowercase SMS + optional typos"),
        ("Latency", "Fast 8B model reply first"),
        ("Logging", "api.py omits raw message bodies"),
    ],
    "extract": [
        ("Trigger", "FastAPI BackgroundTasks (per turn)"),
        ("Schema", "ScammerIntel (Pydantic)"),
        ("Targets", "UPI IDs, phones, bank accts"),
    ],
    "report": [
        ("Validator", "^[a-zA-Z0-9.\\-_]{2,256}@[a-zA-Z]{2,64}$"),
        ("Condition", "Sends when turn intel exists"),
        ("Target", "requests.post() -> GUVI callback"),
    ],
}
for i, s in enumerate(STEPS):
    rows = PANELS[s["panel"]]
    markup = []
    for k, (key, val) in enumerate(rows):
        y = 74 + 54 * k
        markup.append(
            f'<rect class="row-bg" x="14" y="{y - 20}" width="346" height="42" rx="8"/>'
            f'<text x="26" y="{y - 1}" class="row-k">{escape(key)}</text>'
            f'<text x="26" y="{y + 15}" class="row-v">{escape(val)}</text>'
        )
    when(f"p{i}", {i}, "".join(markup), still=(i == n - 1))
body.append('</g>')

# Monospace log below inspector
for i in range(n):
    lines = [s["log"] for s in STEPS[max(0, i - 4):i + 1]]
    when(
        f"l{i}", {i},
        "".join(
            f'<text x="604" y="{300 + 28 * k}" class="log{" now" if k == len(lines) - 1 else ""}">{escape(t)}</text>'
            for k, t in enumerate(lines)
        ),
        still=(i == n - 1),
    )

light = "--card:#fff;--panel:#f4f8f6;--ink:#0d251b;--soft:#456154;--line:#c6d9d0;--blue:#0a6ebd;--blue-bg:#dceefb;--good:#14794a;--good-bg:#d9f2e4;--bad:#b3372b;--bad-bg:#fbe3df;--wait:#8a5a00;--wait-bg:#fdeecb"
dark = "--card:#10211a;--panel:#172d24;--ink:#e5f4ec;--soft:#95b5a6;--line:#284539;--blue:#6bbcf5;--blue-bg:#123c59;--good:#6fd6a2;--good-bg:#123f2c;--bad:#ff9d90;--bad-bg:#4a211c;--wait:#f5c866;--wait-bg:#45340f"
css = (
    f"svg{{{light}}}@media (prefers-color-scheme:dark){{svg{{{dark}}}}}"
    'text{fill:var(--ink);font-family:system-ui,-apple-system,"Segoe UI",sans-serif}'
    ".card,.web,.box{fill:var(--card);stroke:var(--line);stroke-width:2}"
    ".row-bg{fill:var(--panel);stroke:var(--line);stroke-width:1}"
    ".edge{fill:none;stroke:var(--line);stroke-width:2}.edge-on{fill:none;stroke:var(--good);stroke-width:4}"
    ".on{fill:var(--blue-bg);stroke:var(--blue);stroke-width:2}"
    ".good{fill:var(--good-bg);stroke:var(--good);stroke-width:2}"
    ".bad{fill:var(--bad-bg);stroke:var(--bad);stroke-width:2}"
    ".wait{fill:var(--wait-bg);stroke:var(--wait);stroke-width:2}"
    ".lead-title{font-size:21px;font-weight:700}"
    ".name{font-size:15.5px;font-weight:600;text-anchor:middle}"
    ".tag{font-size:11.5px;font-weight:700;fill:var(--soft);letter-spacing:.03em}"
    ".lead{font-size:19px;font-weight:700;fill:var(--good)}"
    ".say{font-size:14.5px}.small{font-size:13px;fill:var(--soft)}"
    ".row-k{font-size:11.5px;font-weight:700;fill:var(--good)}"
    ".row-v{font-size:12.5px;fill:var(--ink)}"
    ".log{font:13.5px ui-monospace,SFMono-Regular,Menlo,monospace;fill:var(--soft)}"
    ".now{fill:var(--ink);font-weight:600}"
    f".track{{fill:var(--line)}}.bar{{fill:var(--good);transform-origin:40px 0;animation:bar {total}s linear infinite}}"
    "@keyframes bar{from{transform:scaleX(0)}to{transform:scaleX(1)}}"
    + "".join(frames)
    + "\n@media (prefers-reduced-motion:reduce){*{animation:none!important}.hide{opacity:0}}"
)

svg = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 480" role="img" aria-labelledby="t">'
    '<title id="t">Chakravyuh request lifecycle: POST / authenticates the key, classifies the message, creates a victim persona, returns a fast 8B reply, and asynchronously runs a 70B extraction and callback pipeline.</title>'
    f'<style>{css}</style>'
    '<defs><marker id="tip" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="8" markerHeight="8" markerUnits="userSpaceOnUse" orient="auto">'
    '<path d="M0 0L8 4L0 8z" fill="var(--soft)"/></marker></defs>'
    + "".join(body)
    + '</svg>\n'
)

target = Path(__file__).with_name("how-it-works.svg")
target.write_text(svg, encoding="utf-8")
print(f"Wrote {target} ({len(svg)} bytes)")
