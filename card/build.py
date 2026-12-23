"""Draw the profile card.   python3 build.py

Reads profile.json (your words) and art.txt (your picture).
Writes dark_mode.svg and light_mode.svg next to the README.
Rows with an empty value are skipped, so fill in only what you want to show.
Options: --style still-water|plan|pipeline   --out FOLDER
"""
import argparse
import json
from html import escape
from pathlib import Path

HERE = Path(__file__).parent

# One job per colour. Change these values and the whole card follows.
THEMES = {
    "dark": dict(bg="#0b161b", edge="#21363d", text="#dbe7e6", mute="#7f979b", faint="#3a5259",
                 leaf="#f2b83b", wood="#a98a68", moss="#a3a04e", line="#4f8f91", water="#3f8788", add="#6cc7a1"),
    "light": dict(bg="#f7fbfa", edge="#c9dad8", text="#17302f", mute="#54706f", faint="#b3c8c6",
                  leaf="#a66c00", wood="#77593a", moss="#666420", line="#4f9896", water="#3b8583", add="#12714d"),
}
FONT = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"
CW = 0.602  # width of one monospace character, as a share of the font size


def text(x, y, s, fill, size=14, anchor="start", weight=400, fit=False, extra=""):
    # fit=True locks the width, so a different font on the viewer's machine can't break alignment
    lock = f' textLength="{len(s) * size * CW:.1f}" lengthAdjust="spacingAndGlyphs"' if fit and s else ""
    return (f'<text x="{x:.1f}" y="{y:.1f}" fill="{fill}" font-size="{size}" font-weight="{weight}" '
            f'text-anchor="{anchor}" xml:space="preserve"{lock}{extra}>{escape(s)}</text>')


def rule(x1, x2, y, color, dash=""):
    d = f' stroke-dasharray="{dash}" stroke-linecap="round" stroke-width="1.5"' if dash else ""
    return f'<line x1="{x1:.1f}" x2="{x2:.1f}" y1="{y}" y2="{y}" stroke="{color}"{d}/>'


def filled(sections):
    kept = [(s["title"], [r for r in s["rows"] if r[1].strip()]) for s in sections]
    return [(t, rows) for t, rows in kept if rows]


def still_water(p, c):
    w, h, left, right, out = 840, 470, 408, 808, []
    sections = filled(p["sections"])
    n = sum(len(r) for _, r in sections)
    row, gap, head = 25, 22, 28
    total = n * row + len(sections) * head + (len(sections) - 1) * gap
    h = max(h, total + 72)  # the card grows as you add rows

    art = (HERE / "art.txt").read_text().rstrip("\n").split("\n")
    size = min(13, 345 / CW / max(map(len, art)))  # always fits the left column
    lead = size * 1.12
    top = (h - lead * len(art)) / 2 + size
    for i, line in enumerate(art):
        ink = next((k for k, a, b in p["art_colors"] if a <= i + 1 <= b), "mute")
        pad = len(line) - len(line.lstrip())
        cls = f' class="w" style="animation-delay:-{i * 0.3:.2f}s"' if ink == "water" else ""
        out.append(text(28 + pad * size * CW, top + i * lead, line.strip(), c[ink], size, fit=True, extra=cls))

    y = (h - total) / 2 + 14
    for i, (title, rows) in enumerate(sections):
        fs = 20 if i == 0 else 14
        out.append(text(left, y, title, c["leaf"] if i == 0 else c["line"], fs, weight=700 if i == 0 else 600))
        out.append(rule(left + len(title) * fs * CW + 12, right, y - 5, c["edge"]))
        y += head
        for k, v in rows:
            out.append(text(left, y, k, c["mute"]))
            out.append(rule(left + len(k) * 14 * CW + 10, right - len(v) * 14 * CW - 10, y - 4, c["faint"], "0 7"))
            out.append(text(right, y, v, c["text"], anchor="end"))
            y += row
        y += gap
    css = ("@media (prefers-reduced-motion:no-preference){.w{animation:w 6s ease-in-out infinite}"
           "@keyframes w{0%,100%{transform:translateX(-2px)}50%{transform:translateX(2.5px)}}}")
    return w, h, out, css


def plan(p, c):
    rows = [r for _, rs in filled(p["sections"]) for r in rs]
    key = lambda k: k.lower().replace(" ", "_")
    wide = max(len(key(k)) for k, _ in rows)
    lines = [[("$ ", "mute"), ("terraform plan", "text")], [],
             [(f"  # engineer.{p['name']} will be created", "mute")],
             [("  + ", "add"), ("resource ", "text"), (f'"engineer" "{p["name"]}"', "leaf"), (" {", "text")]]
    for k, v in rows:
        items = v.split(", ")
        val = f'"{v}"' if len(items) == 1 else "[" + ", ".join(f'"{i}"' for i in items) + "]"
        lines.append([("      + ", "add"), (key(k).ljust(wide), "text"), (" = ", "mute"), (val, "leaf")])
    lines += [[("    }", "text")], [],
              [("Plan: ", "text"), ("1 to add", "add"), (", 0 to change, 0 to destroy.", "mute")]]
    size, lead, out = 16, 26, []
    for i, parts in enumerate(lines):
        x = 36
        for s, ink in parts:
            pad = len(s) - len(s.lstrip())
            out.append(text(x + pad * size * CW, 50 + i * lead, s.strip(), c[ink], size, fit=True))
            x += len(s) * size * CW
    return 840, 50 + (len(lines) - 1) * lead + 36, out, ""


def pipeline(p, c):
    w, h, out = 840, 250, []
    out.append(text(36, 74, p["name"], c["text"], 44, weight=700))
    focus = next((v for s in p["sections"] for k, v in s["rows"] if k == "Focus"), "")
    out.append(text(804, 70, focus, c["mute"], 16, anchor="end"))
    st = p["pipeline"]
    step = 700 / (len(st) - 1)
    out.append(rule(70, 770, 150, c["faint"]))
    for i, (stage, tool) in enumerate(st):
        x = 70 + i * step
        last = i == len(st) - 1
        out.append(f'<circle cx="{x:.1f}" cy="150" r="9" fill="{c["leaf"] if last else c["bg"]}" '
                   f'stroke="{c["leaf"] if last else c["line"]}" stroke-width="3"/>')
        out.append(text(x, 188, tool, c["text"], 15, anchor="middle", weight=600))
        out.append(text(x, 209, stage, c["mute"], 13, anchor="middle"))
    return w, h, out, ""


STYLES = {"still-water": still_water, "plan": plan, "pipeline": pipeline}

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--style", choices=STYLES)
    ap.add_argument("--out", type=Path, default=HERE.parent)
    a = ap.parse_args()
    profile = json.loads((HERE / "profile.json").read_text())
    for mode, c in THEMES.items():
        w, h, body, css = STYLES[a.style or profile["style"]](profile, c)
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
               f'font-family="{FONT}" role="img" aria-label="{escape(profile["alt"])}">\n'
               + (f"<style>{css}</style>\n" if css else "")
               + f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="12" fill="{c["bg"]}" stroke="{c["edge"]}"/>\n'
               + "\n".join(body) + "\n</svg>\n")
        a.out.mkdir(parents=True, exist_ok=True)
        (a.out / f"{mode}_mode.svg").write_text(svg)
