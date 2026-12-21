"""Draws demo.svg, the README animation for Chakravyuh: a scammer message is
classified, stalled by a dynamic persona, and mined for payment details in a
background task.

uv run --no-project python docs/make_demo.py
"""

from html import escape
from pathlib import Path

TOTAL, END = 22.0, 21.2
css, out = [], []


def pct(t):
    return f"{100 * max(0, min(t, TOTAL)) / TOTAL:.3f}%"


def show(name, start, stop=END, rise=0, fade=0.25):
    """Fade an element in at `start` and out at `stop`."""
    move = f"transform:translateY({rise}px);" if rise else ""
    rest = "transform:none;" if rise else ""
    css.append(
        f"@keyframes {name}{{0%,{pct(start)}{{opacity:0;{move}}}"
        f"{pct(start + fade)},{pct(stop)}{{opacity:1;{rest}}}"
        f"{pct(min(stop + fade, TOTAL))},100%{{opacity:0;{rest}}}}}"
        f".{name}{{animation:{name} {TOTAL}s ease-out infinite}}"
    )
    return name


def typed(name, x, y, text, width, start, seconds, cls, stop=END):
    """Reveal text left-to-right one character at a time."""
    css.append(
        f"@keyframes {name}{{0%,{pct(start)}{{transform:scaleX(0);animation-timing-function:steps({len(text)})}}"
        f"{pct(start + seconds)},{pct(stop)}{{transform:scaleX(1);animation-timing-function:step-end}}"
        f"{pct(min(stop + 0.2, TOTAL))},100%{{transform:scaleX(0)}}}}"
        f".{name}{{transform-origin:{x}px 0;animation:{name} {TOTAL}s linear infinite}}"
    )
    out.append(
        f'<clipPath id="{name}"><rect class="{name}" x="{x}" y="{y - 18}" width="{width + 4}" height="26"/></clipPath>'
        f'<text x="{x}" y="{y}" class="{cls}" textLength="{width}" clip-path="url(#{name})" xml:space="preserve">{escape(text)}</text>'
    )


# Desktop backdrop (emerald-slate gradient matching Chakravyuh's card palette)
out.append(
    '<rect width="1000" height="600" rx="18" fill="url(#bg)"/>'
    '<path d="M0 445C200 355 340 490 540 415S860 315 1000 390V582a18 18 0 0 1-18 18H18a18 18 0 0 1-18-18z" fill="#0d5034" opacity=".5"/>'
    '<path d="M0 515C220 450 420 555 660 485S900 440 1000 475V582a18 18 0 0 1-18 18H18a18 18 0 0 1-18-18z" fill="#093824" opacity=".62"/>'
    '<path d="M18 0H982a18 18 0 0 1 18 18V32H0V18A18 18 0 0 1 18 0z" fill="#061d14" opacity=".82"/>'
    '<text x="24" y="21" class="menu b">Chakravyuh</text>'
    '<text x="114" y="21" class="menu">Honeypot</text>'
    '<text x="188" y="21" class="menu">Extractor</text>'
    '<text x="976" y="21" class="menu" text-anchor="end">Example session · made-up details</text>'
)

# Left window: Simulated scam chat
dots = "".join(
    f'<circle cx="{18 + 18 * i}" cy="16" r="5.5" fill="{c}"/>'
    for i, c in enumerate(("#ff5f57", "#febc2e", "#28c840"))
)
out.append(
    '<g transform="translate(26 52)">'
    '<rect width="430" height="430" rx="14" fill="#000" opacity=".24" transform="translate(0 7)"/>'
    '<rect width="430" height="430" rx="14" fill="#f4f7f5"/>'
    f'<path d="M0 36V14A14 14 0 0 1 14 0H416a14 14 0 0 1 14 14V36z" fill="#dde8e2"/>{dots}'
    '<text x="215" y="23" class="bar-dark" text-anchor="middle">SMS Honeypot · demo-1</text>'
    '<rect x="16" y="50" width="398" height="36" rx="10" fill="#e5f1ea"/>'
    '<circle cx="34" cy="68" r="9" fill="#d94f3d"/>'
    '<text x="50" y="73" class="tiny b" fill="#0f291c">Unknown sender</text>'
    '<text x="398" y="73" class="tiny" fill="#3f6150" text-anchor="end">POST /</text>'
    '</g>'
)

# Chat bubbles inside left window (offset by x=26, y=52)
# Bubble 1: Scammer initial message
cls1 = show("b1", 0.6, rise=10)
out.append(
    f'<g class="{cls1}">'
    '<rect x="44" y="152" width="318" height="66" rx="14" fill="#fff" stroke="#c8d8cf" stroke-width="1.5"/>'
    '<text x="58" y="176" class="label-bad">Scammer · Turn 1</text>'
    '<text x="58" y="196" class="chat">URGENT: KYC blocked. Pay Rs 10 to</text>'
    '<text x="58" y="212" class="chat">verify at example-kyc@okaxis</text>'
    '</g>'
)

# Typing indicator before Turn 1 reply
cls_t1 = show("typ1", 4.6, 5.9, fade=0.15)
out.append(
    f'<g class="hide {cls_t1}">'
    '<rect x="266" y="230" width="168" height="34" rx="14" fill="#d6f0e0"/>'
    '<text x="282" y="252" class="tiny" fill="#135c36">Persona typing...</text>'
    '</g>'
)

# Bubble 2: Honeypot reply (victim persona)
cls2 = show("b2", 5.8, rise=10)
out.append(
    f'<g class="{cls2}">'
    '<rect x="130" y="230" width="308" height="58" rx="14" fill="#14794a"/>'
    '<text x="146" y="252" class="label-light">Victim persona · llama-3.1-8b</text>'
    '<text x="146" y="274" class="chat-light">arre beta app nahi khul rha wait</text>'
    '</g>'
)

# Bubble 3: Scammer escalation with phone and account
cls3 = show("b3", 9.0, rise=10)
out.append(
    f'<g class="{cls3}">'
    '<rect x="44" y="302" width="322" height="66" rx="14" fill="#fff" stroke="#c8d8cf" stroke-width="1.5"/>'
    '<text x="58" y="325" class="label-bad">Scammer · Turn 2</text>'
    '<text x="58" y="345" class="chat">Call +91 90000 01234 fast or send</text>'
    '<text x="58" y="361" class="chat">to acct 000012345678 right now</text>'
    '</g>'
)

# Bubble 4: Honeypot stalls again
cls4 = show("b4", 12.2, rise=10)
out.append(
    f'<g class="{cls4}">'
    '<rect x="130" y="382" width="308" height="58" rx="14" fill="#14794a"/>'
    '<text x="146" y="404" class="label-light">Victim persona · llama-3.1-8b</text>'
    '<text x="146" y="426" class="chat-light">otp nahi aya sir ek minute ruko</text>'
    '</g>'
)

# Right window: Server + Async Extraction Terminal
out.append(
    '<g transform="translate(476 52)">'
    '<rect width="498" height="430" rx="14" fill="#000" opacity=".28" transform="translate(0 7)"/>'
    '<rect width="498" height="430" rx="14" fill="#0b1713"/>'
    f'<path d="M0 36V14A14 14 0 0 1 14 0H484a14 14 0 0 1 14 14V36z" fill="#182e26"/>{dots}'
    '<text x="249" y="23" class="bar-light" text-anchor="middle">FastAPI · api.py + background task</text>'
    '</g>'
)

typed("cmd", 494, 114, "$ uvicorn api:app --reload", 236, 0.2, 1.0, "mono cmd")

logs = [
    (1.4, "POST /  x-api-key: ok (hmac.compare_digest)", "ok"),
    (2.6, "classify: is_scam=True  type='KYC Fraud'", "warn"),
    (3.8, "persona:  confused citizen (SMS style)", ""),
    (5.5, "reply:    200 OK  (llama-3.1-8b-instant)", "ok"),
    (7.2, "bg_task:  extract_intelligence_async()", "cyan"),
    (10.0, "model:    llama-3.3-70b-versatile", ""),
    (11.6, "upi_id:   example-kyc@okaxis  [regex ok]", "gold"),
    (13.2, "phone:    +91 90000 01234", "gold"),
    (14.4, "account:  000012345678  urgency: 9/10", "gold"),
    (15.8, "report:   POST to GUVI callback", "ok"),
]
for i, (t, text, cls) in enumerate(logs):
    out.append(f'<text x="494" y="{145 + 24 * i}" class="mono {cls} {show(f"l{i}", t)}">{escape(text)}</text>')

# Extracted JSON card inside terminal bottom (per-turn extraction in api.py)
card_cls = show("jsoncard", 16.4, rise=12)
out.append(
    f'<g class="{card_cls}">'
    '<rect x="494" y="388" width="462" height="76" rx="10" fill="#132920" stroke="#2da44e" stroke-width="1.5"/>'
    '<text x="510" y="410" class="tiny b" fill="#7ee7a8">ScammerIntel · Turn 2 payload (per-turn extraction)</text>'
    '<text x="510" y="431" class="mono-sm" fill="#e6f5ec">phones: ["+91 90000 01234"] · urgency: 9</text>'
    '<text x="510" y="451" class="mono-sm" fill="#a8c9b5">acct: ["000012345678"]  (Turn 1 sent UPI separately)</text>'
    '</g>'
)

# Bottom caption track
caps = [
    (0.2, 4.4, "1. Scam message hits POST /", "Constant-time x-api-key check runs before the body is read."),
    (4.6, 9.0, "2. Fast reply keeps them talking", "Small 8B model classifies and replies in a realistic SMS style."),
    (9.2, 15.2, "3. Heavy model extracts in background", "70B model checks each turn async and validates UPI IDs."),
    (15.4, END, "4. Per-turn intel posted to callback", "Each turn with intel triggers a POST to the GUVI callback."),
]
for i, (a, b, head, sub) in enumerate(caps):
    out.append(
        f'<g class="{show(f"cap{i}", a, b)}{"" if i == 3 else " hide"}">'
        f'<text x="28" y="534" class="cap">{escape(head)}</text>'
        f'<text x="28" y="564" class="sub">{escape(sub)}</text>'
        '</g>'
    )

# Status pill bottom right
pill_cls = show("pill", 16.4, rise=0)
out.append(
    f'<g class="{pill_cls}">'
    '<rect x="794" y="520" width="180" height="44" rx="22" fill="#0f5b38" stroke="#7ee7a8" stroke-width="1.5"/>'
    '<path d="M816 542l5 5 11-12" fill="none" stroke="#9af0c0" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'
    '<text x="840" y="548" class="ok-pill">Intel captured</text>'
    '</g>'
)

# Progress track along bottom edge
css.append(f"@keyframes prog{{from{{transform:scaleX(0)}}to{{transform:scaleX(1)}}}}.prog{{transform-origin:28px 0;animation:prog {TOTAL}s linear infinite}}")
out.append('<rect x="28" y="582" width="944" height="4" rx="2" fill="#ffffff" opacity=".2"/>'
           '<rect class="prog" x="28" y="582" width="944" height="4" rx="2" fill="#7ee7a8"/>')

style = (
    "text{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif}"
    ".menu{font-size:13px;fill:#e6f5ec}.b{font-weight:700}"
    ".bar-dark{font-size:13px;font-weight:600;fill:#223f31}"
    ".bar-light{font-size:13px;font-weight:600;fill:#b9d4c5}"
    ".tiny{font-size:12px}.label-bad{font-size:11.5px;font-weight:700;fill:#b3372b}"
    ".label-light{font-size:11.5px;font-weight:700;fill:#bdf2d1}"
    ".chat{font-size:13.5px;fill:#13261d}.chat-light{font-size:13.5px;fill:#fff}"
    ".mono{font:13.5px ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;fill:#b8cfc2}"
    ".mono-sm{font:12.5px ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}"
    ".cmd{fill:#fff}.ok{fill:#7ee7a8}.warn{fill:#ff9d90}.cyan{fill:#7ad7f0}.gold{fill:#ffd45c}"
    ".cap{font-size:25px;font-weight:800;fill:#fff}.sub{font-size:16px;fill:#d9efe3}"
    ".ok-pill{font-size:15px;font-weight:700;fill:#d7fae5}"
    + "".join(css)
    + "\n@media (prefers-reduced-motion:reduce){*{animation:none!important}.hide{opacity:0}}"
)

svg = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 600" role="img" aria-labelledby="t">'
    '<title id="t">Chakravyuh receives a made-up scam SMS, classifies it as KYC fraud, stalls the scammer with a realistic SMS persona, and extracts fake example UPI, phone, and account details in the background.</title>'
    f'<style>{style}</style>'
    '<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">'
    '<stop stop-color="#177a52"/><stop offset="1" stop-color="#0b3b29"/>'
    '</linearGradient></defs>'
    + "".join(out)
    + '</svg>\n'
)

target = Path(__file__).with_name("demo.svg")
target.write_text(svg, encoding="utf-8")
print(f"Wrote {target} ({len(svg)} bytes)")
