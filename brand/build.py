"""Builds every SVG of the Remote First Jobs GitHub images, with all text outlined to paths."""
import base64
import html
import pathlib

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

OUT = pathlib.Path(__file__).resolve().parent
FONTS = OUT / "fonts"
PROFILE = OUT.parent / "profile" / "assets"

# Brand tokens from the site's daisyUI dark theme and its logo.
RED = "#E9003E"
THEMES = {
    "dark": dict(bg="#0F1215", card="#181B1E", card2="#13171A", line="#2A3036", text="#ECF9FF",
                 muted="#9BA6AF", faint="#5F6A73", dot="#ECF9FF", dot_op=0.07, glow_op=0.30,
                 chip="#181B1E"),
    "light": dict(bg="#F6F8FA", card="#FFFFFF", card2="#F1F4F7", line="#D9DFE5", text="#181B1E",
                  muted="#57606A", faint="#8C959F", dot="#181B1E", dot_op=0.08, glow_op=0.16,
                  chip="#FFFFFF"),
}
# One accent per repo: daisyUI accent, warning and secondary tokens; text tints keep 4.5:1.
ACCENTS = {
    "api": dict(base="#135BF9", dark="#7DA2FF", light="#1048C8"),
    "rss": dict(base="#FF6700", dark="#FF9350", light="#B84A00"),
    "mcp": dict(base="#7F21FE", dark="#B58BFF", light="#6514D6"),
    "jobs": dict(base="#00D390", dark="#47DBA2", light="#007A55"),
}

LOGO_R = ("M103.211 212.218L102.894 179.153C102.894 156.06 103.529 138.653 104.801 126.932C106.072 115.211 106.708 109 106.708 108.3C109.038 102.177 113.488 99.1156 120.057 99.1156C121.54 99.1156 122.282 99.8153 122.282 101.215C122.282 101.39 122.07 102.789 121.646 105.414C117.832 129.906 115.925 162.271 115.925 202.509C115.925 207.407 116.773 218.604 118.468 236.098C120.163 253.593 120.904 263.74 120.693 266.539C120.481 269.513 118.786 271 115.607 271C108.827 270.475 101.304 266.102 93.0404 257.879C84.9885 249.656 77.4662 239.247 70.4738 226.651C63.4813 214.055 57.6541 199.36 52.9925 182.565C48.3308 165.77 46 149.325 46 133.23C46 117.135 50.026 100.34 58.078 82.8456C62.7396 73.0486 68.2489 64.1263 74.6057 56.0788C81.1744 48.0314 89.7561 41.3834 100.351 36.135C110.946 30.7117 122.6 28 135.313 28C158.834 28 177.904 36.4848 192.525 53.4547C207.357 70.2495 214.774 89.4061 214.774 110.924C214.774 136.117 204.921 155.099 185.214 167.869C174.619 174.867 161.8 179.066 146.756 180.465C145.272 180.816 144.531 181.515 144.531 182.565C144.531 186.064 148.45 192.449 156.291 201.721C164.342 210.818 175.044 219.916 188.393 229.013C201.954 237.935 214.774 242.833 226.852 243.708C234.691 243.708 238.807 242.902 244.5 238C246.619 235.901 249.45 235.725 250 236C252 237 254.5 239.843 254.5 242C254.5 243 255.351 244.758 250.054 249.482C244.756 254.03 239.671 257.791 234.798 260.766C223.567 267.589 210.853 271 196.657 271C182.672 271 170.594 267.501 160.423 260.503C150.464 253.506 142.835 244.321 137.538 232.949C127.155 210.731 121.964 187.288 121.964 162.621C121.964 159.997 123.129 158.685 125.46 158.685C126.308 158.859 127.791 159.647 129.91 161.046C136.054 165.07 143.259 167.432 151.523 168.132C161.059 168.132 168.263 164.808 173.136 158.16C178.222 151.337 180.765 142.415 180.765 131.393C180.765 120.197 178.327 108.825 173.454 97.2786C168.58 85.5573 160.634 75.3229 149.616 66.5756C138.597 57.8283 125.884 53.4547 111.475 53.4547C100.245 53.4547 88.9085 60.365 77.4663 74.1858C66.2358 88.0065 60.6207 104.539 60.6207 123.783C60.6207 138.478 64.1169 154.836 71.1094 172.855C78.1019 190.7 88.2728 206.707 101.622 220.878H101.94C102.576 220.878 102.894 220.178 102.894 218.779L103.211 212.218Z")


class Face:
    def __init__(self, file, **axes):
        face = hb.Face(hb.Blob.from_file_path(str(FONTS / file)))
        self.upem = face.upem
        self.font = hb.Font(face)
        self.axes = axes

    def run(self, text, size, x, y, tracking=0.0, weight=None):
        """Outlined path data of one line and its advance width in px."""
        if self.axes or weight:
            v = dict(self.axes)
            if weight:
                v["wght"] = weight
            if "opsz" in v:
                v["opsz"] = max(9, min(40, size * 0.75))
            self.font.set_variations(v)
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(self.font, buf, {"kern": True, "liga": True})
        s = size / self.upem
        pen = SVGPathPen(None, ntos=lambda n: f"{n:.2f}".rstrip("0").rstrip("."))
        cx = 0.0
        track = tracking * size
        for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
            tp = TransformPen(pen, (s, 0, 0, -s, x + cx + pos.x_offset * s, y - pos.y_offset * s))
            self.font.draw_glyph_with_pen(info.codepoint, tp)
            cx += pos.x_advance * s + track
        return pen.getCommands(), cx - track


SANS = Face("DMSans-opsz-wght.ttf", wght=400, opsz=14)
MONO = Face("DMMono-Regular.ttf")
MONO_M = Face("DMMono-Medium.ttf")


def text(s, x, y, size, fill, weight=400, tracking=0.0, face=None, anchor="start", opacity=None):
    face = face or SANS
    w = face.run(s, size, 0, 0, tracking, weight if face is SANS else None)[1]
    if anchor == "middle":
        x -= w / 2
    elif anchor == "end":
        x -= w
    d, _ = face.run(s, size, x, y, tracking, weight if face is SANS else None)
    op = f' opacity="{opacity}"' if opacity is not None else ""
    return f'<path d="{d}" fill="{fill}"{op}/>', w


def width(s, size, weight=400, tracking=0.0, face=None):
    face = face or SANS
    return face.run(s, size, 0, 0, tracking, weight if face is SANS else None)[1]


def mono_line(parts, x, y, size, face=MONO):
    """parts: list of (text, colour). Returns svg and end x."""
    out = []
    for s, col in parts:
        if s:
            p, w = text(s, x, y, size, col, face=face)
            out.append(p)
            x += w
    return "".join(out), x


def mark(x, y, size):
    k = size / 300
    return (f'<g transform="translate({x} {y}) scale({k:.5f})"><rect width="300" height="300" rx="24" fill="{RED}"/>'
            f'<path d="{LOGO_R}" fill="#FFFFFF"/></g>')


def svg_doc(w, h, body, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" aria-label="{html.escape(title)}"><title>{html.escape(title)}</title>{body}</svg>\n')


def background(w, h, t, theme, acc, uid, red_at=(0.12, 0.0), acc_at=(0.82, 0.55)):
    rx, ry = red_at
    ax, ay = acc_at
    return f'''<defs>
<pattern id="dots-{uid}" width="24" height="24" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.1" fill="{t['dot']}" opacity="{t['dot_op']}"/></pattern>
<radialGradient id="fade-{uid}" cx="0.7" cy="0.45" r="0.75"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>
<mask id="m-{uid}"><rect width="{w}" height="{h}" fill="url(#fade-{uid})"/></mask>
<radialGradient id="gr-{uid}" cx="{rx}" cy="{ry}" r="0.55"><stop offset="0" stop-color="{RED}" stop-opacity="{t['glow_op']}"/><stop offset="1" stop-color="{RED}" stop-opacity="0"/></radialGradient>
<radialGradient id="ga-{uid}" cx="{ax}" cy="{ay}" r="0.5"><stop offset="0" stop-color="{acc['base']}" stop-opacity="{t['glow_op'] * 1.1:.2f}"/><stop offset="1" stop-color="{acc['base']}" stop-opacity="0"/></radialGradient>
<linearGradient id="edge-{uid}" x1="0" x2="1"><stop offset="0" stop-color="{RED}"/><stop offset="0.5" stop-color="{acc['base']}"/><stop offset="1" stop-color="{acc['base']}" stop-opacity="0"/></linearGradient>
</defs>
<rect width="{w}" height="{h}" fill="{t['bg']}"/>
<rect width="{w}" height="{h}" fill="url(#gr-{uid})"/>
<rect width="{w}" height="{h}" fill="url(#ga-{uid})"/>
<rect width="{w}" height="{h}" fill="url(#dots-{uid})" mask="url(#m-{uid})"/>
<rect width="{w}" height="2" fill="url(#edge-{uid})"/>'''


def motif(repo, cx, cy, r, col, op):
    if repo == "api":
        sw = r * 0.16
        return (f'<g fill="none" stroke="{col}" stroke-width="{sw:.1f}" stroke-linecap="round" stroke-linejoin="round" opacity="{op}">'
                f'<path d="M{cx - r * 0.35} {cy - r} C{cx - r * 0.75} {cy - r} {cx - r * 0.7} {cy - r * 0.55} {cx - r * 0.7} {cy - r * 0.3} '
                f'S{cx - r * 0.75} {cy} {cx - r * 1.05} {cy} C{cx - r * 0.75} {cy} {cx - r * 0.7} {cy + r * 0.2} {cx - r * 0.7} {cy + r * 0.3} '
                f'S{cx - r * 0.75} {cy + r} {cx - r * 0.35} {cy + r}"/>'
                f'<path d="M{cx + r * 0.35} {cy - r} C{cx + r * 0.75} {cy - r} {cx + r * 0.7} {cy - r * 0.55} {cx + r * 0.7} {cy - r * 0.3} '
                f'S{cx + r * 0.75} {cy} {cx + r * 1.05} {cy} C{cx + r * 0.75} {cy} {cx + r * 0.7} {cy + r * 0.2} {cx + r * 0.7} {cy + r * 0.3} '
                f'S{cx + r * 0.75} {cy + r} {cx + r * 0.35} {cy + r}"/></g>')
    if repo == "rss":
        x0, y0 = cx - r * 0.75, cy + r * 0.75
        sw = r * 0.17
        arcs = "".join(
            f'<path d="M{x0} {y0 - rr} A{rr} {rr} 0 0 1 {x0 + rr} {y0}"/>' for rr in (r * 0.75, r * 1.25))
        return (f'<g fill="none" stroke="{col}" stroke-width="{sw:.1f}" stroke-linecap="round" opacity="{op}">{arcs}</g>'
                f'<circle cx="{x0 + r * 0.12}" cy="{y0 - r * 0.12}" r="{r * 0.16}" fill="{col}" opacity="{op}"/>')
    if repo == "jobs":
        sw = r * 0.16
        rows = "".join(
            f'<circle cx="{cx - r * 0.75}" cy="{cy + dy * r}" r="{r * 0.13}" fill="{col}"/>'
            f'<path d="M{cx - r * 0.4} {cy + dy * r} H{cx + r * 0.85}" stroke="{col}" stroke-width="{sw:.1f}" stroke-linecap="round"/>'
            for dy in (-0.6, 0, 0.6))
        return f'<g fill="none" opacity="{op}">{rows}</g>'
    # mcp: two linked nodes and a third, a small graph of connected tools
    sw = r * 0.12
    p = [(cx - r * 0.8, cy + r * 0.45), (cx, cy - r * 0.6), (cx + r * 0.8, cy + r * 0.45)]
    lines = (f'<path d="M{p[0][0]} {p[0][1]} L{p[1][0]} {p[1][1]} L{p[2][0]} {p[2][1]} Z" fill="none" '
             f'stroke="{col}" stroke-width="{sw:.1f}" stroke-linejoin="round" opacity="{op}"/>')
    nodes = "".join(f'<circle cx="{x}" cy="{y}" r="{r * 0.22}" fill="{col}" opacity="{op}"/>' for x, y in p)
    return lines + nodes


REPOS = {
    "api": dict(
        name="remote-jobs-api", title="Remote Jobs API",
        sub=["Free remote jobs as JSON.", "No key, no sign-up."],
        cmd=[("$ ", "acc"), ("curl ", "text"), ("remotefirstjobs.com/api/search-jobs", "muted")],
        site="remotefirstjobs.com/jobs-api", card_title="GET /api/search-jobs?query=golang",
        card_tag="JSON"),
    "rss": dict(
        name="remote-jobs-rss", title="Remote Jobs RSS",
        sub=["A feed for every job category", "and skill. Free and public."],
        cmd=[("rss ", "acc"), ("remotefirstjobs.com/rss/jobs/python.rss", "muted")],
        site="remotefirstjobs.com/rss", card_title="remotefirstjobs.com/rss/jobs/python.rss",
        card_tag="RSS"),
    "mcp": dict(
        name="remote-jobs-mcp", title="Remote Jobs MCP",
        sub=["Search remote jobs in Claude,", "Cursor or VS Code."],
        cmd=[("$ ", "acc"), ("npx -y ", "text"), ("@remotefirstjobs/mcp", "muted")],
        site="remotefirstjobs.com/mcp", card_title="Claude  ·  remote-first-jobs",
        card_tag="MCP"),
    "jobs": dict(
        name="remote-jobs", title="Remote Jobs",
        sub=["Explore roles by category, location", "and salary on Remote First Jobs."],
        cmd=[("open ", "acc"), ("remotefirstjobs.com", "text")],
        site="remotefirstjobs.com", card_title="remotefirstjobs.com",
        card_tag="EXPLORE"),
}


def card_body(repo, x, y, w, t, acc_txt, scale=1.0):
    """Inner content of the right-hand card, top-left at (x, y)."""
    fs = 15 * scale
    lh = (22.5 if repo == "api" else 25) * scale
    out = []
    if repo == "api":
        key, s, p = acc_txt, t["text"], t["muted"]
        rows = [
            [("{", p)],
            [("  \"page\"", key), (": ", p), ("0", s), (",", p)],
            [("  \"jobs\"", key), (": [{", p)],
            [("    \"title\"", key), (": ", p), ("\"Senior Go Engineer\"", s), (",", p)],
            [("    \"company_name\"", key), (": ", p), ("\"Acme\"", s), (",", p)],
            [("    \"category\"", key), (": ", p), ("\"software_development\"", s), (",", p)],
            [("    \"locations\"", key), (": [", p), ("\"Germany\"", s), (", ", p), ("\"Poland\"", s), ("],", p)],
            [("    \"url\"", key), (": ", p), ("\"https://remotefirstjobs.com/…\"", s)],
            [("  }, …]", p)],
            [("}", p)],
        ]
        for i, parts in enumerate(rows):
            out.append(mono_line(parts, x, y + lh * (i + 1), fs)[0])
        return "".join(out), lh * len(rows)
    if repo == "rss":
        items = [("Senior Python Engineer at Acme", "Build the data services behind our…"),
                 ("Data Engineer at Globex", "Own the pipelines behind our product…"),
                 ("Backend Developer at Initech", "Join a small team shipping Python APIs…"),
                 ("ML Engineer at Umbrella", "Train and ship models for search and…")]
        ih = 58 * scale
        for i, (ti, meta) in enumerate(items):
            yy = y + i * ih
            out.append(f'<circle cx="{x + 6 * scale}" cy="{yy + 22 * scale}" r="{4.5 * scale}" fill="{acc_txt}"/>')
            out.append(text(ti, x + 22 * scale, yy + 27 * scale, 17 * scale, t["text"], weight=600, tracking=-0.01)[0])
            out.append(text(meta, x + 22 * scale, yy + 48 * scale, 14 * scale, t["muted"])[0])
            if i < len(items) - 1:
                out.append(f'<rect x="{x}" y="{yy + ih - 1}" width="{w}" height="1" fill="{t["line"]}"/>')
        return "".join(out), ih * len(items)
    # mcp: a chat turn with one tool call
    q = "Find remote senior Go jobs."
    qw = width(q, 15 * scale, weight=500)
    bx = x + w - qw - 28 * scale
    out.append(f'<rect x="{bx}" y="{y + 6 * scale}" width="{qw + 28 * scale}" height="{38 * scale}" rx="{19 * scale}" fill="{t["card2"]}" stroke="{t["line"]}"/>')
    out.append(text(q, bx + 14 * scale, y + 30 * scale, 15 * scale, t["text"], weight=500)[0])
    ty = y + 62 * scale
    chip_w = w
    out.append(f'<rect x="{x}" y="{ty}" width="{chip_w}" height="{40 * scale}" rx="{8 * scale}" fill="{acc_txt}" fill-opacity="0.10" stroke="{acc_txt}" stroke-opacity="0.45"/>')
    out.append(mono_line([("search_jobs", acc_txt), ("  { query: \"go\", seniority: [\"senior\"] }", t["muted"])],
                         x + 14 * scale, ty + 26 * scale, 14 * scale, MONO_M)[0])
    ry = ty + 72 * scale
    rows = [("1", "Senior Go Engineer", "Acme · Germany"), ("2", "Senior Backend Engineer (Go)", "Globex · Spain"),
            ("3", "Senior Platform Engineer", "Initech · Poland")]
    for i, (n, ti, meta) in enumerate(rows):
        yy = ry + i * 34 * scale
        out.append(text(n + ".", x, yy, 15 * scale, t["faint"], face=MONO)[0])
        out.append(text(ti, x + 26 * scale, yy, 16 * scale, t["text"], weight=600, tracking=-0.01)[0])
        out.append(text(meta, x + w, yy, 13 * scale, t["muted"], face=MONO, anchor="end")[0])
    return "".join(out), ry + 2 * 34 * scale - y + 10 * scale


def categories(x, y, w, h, t, accent):
    """Show search categories without inventing vacancies or posting dates."""
    rows = [("Software Development", "Backend, frontend and mobile"),
            ("Design", "Product, visual and UX design"),
            ("Customer Support", "Support and customer success"),
            ("Data", "Analytics and data engineering")]
    repo = REPOS["jobs"]
    line = "#30373c" if t is THEMES["dark"] else t["line"]
    out = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="16" fill="{t["card"]}" stroke="{line}"/>',
           text(repo["card_title"], x + 30, y + 38, 16, t["muted"], face=MONO)[0],
           text(repo["card_tag"], x + w - 28, y + 38, 14, accent, face=MONO_M, anchor="end")[0]]
    step = (h - 69) // len(rows)
    for i, (name, desc) in enumerate(rows):
        top = y + 54 + i * step
        out.append(f'<path d="M{x+28} {top}h{w-56}" stroke="{line}"/><circle cx="{x+34}" cy="{top+25}" r="5" fill="{accent}"/>')
        out.append(text(name, x + 53, top + 30, 20, t["text"], weight=650, tracking=-0.01)[0])
        out.append(text(desc, x + 53, top + 52, 16, t["muted"])[0])
        out.append(text("→", x + w - 30, top + 41, 22, accent, anchor="end")[0])
    return "".join(out)


def card(repo, x, y, w, h, t, acc, acc_txt, scale=1.0):
    r = REPOS[repo]
    if repo == "jobs":
        return categories(x, y, w, h, t, acc_txt)
    hh = 44 * scale
    out = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{14 * scale}" fill="{t["card"]}" stroke="{t["line"]}"/>',
           f'<path d="M{x} {y + hh} H{x + w}" stroke="{t["line"]}"/>']
    for i in range(3):
        out.append(f'<circle cx="{x + (22 + i * 16) * scale}" cy="{y + hh / 2}" r="{5 * scale}" fill="{t["line"]}"/>')
    out.append(text(r["card_title"], x + 80 * scale, y + hh / 2 + 5 * scale, 13 * scale, t["muted"], face=MONO)[0])
    tag = r["card_tag"]
    tw = width(tag, 11 * scale, face=MONO_M) + 16 * scale
    out.append(f'<rect x="{x + w - tw - 16 * scale}" y="{y + hh / 2 - 11 * scale}" width="{tw}" height="{22 * scale}" rx="{11 * scale}" fill="{acc["base"]}" fill-opacity="0.16"/>')
    out.append(text(tag, x + w - 16 * scale - tw / 2, y + hh / 2 + 4 * scale, 11 * scale, acc_txt, face=MONO_M, anchor="middle")[0])
    body, _ = card_body(repo, x + 24 * scale, y + hh + 6 * scale, w - 48 * scale, t, acc_txt, scale)
    out.append(body)
    return "".join(out)


def brand_row(x, y, size, t):
    out = [mark(x, y, size)]
    out.append(text("Remote First Jobs", x + size + 12, y + size * 0.70, size * 0.5, t["text"], weight=700, tracking=-0.05)[0])
    return "".join(out)


def cmd_chip(parts, x, y, size, t, acc_txt):
    cols = {"acc": acc_txt, "text": t["text"], "muted": t["muted"]}
    wsum = sum(width(s, size, face=MONO) for s, _ in parts)
    h = size * 2.4
    out = [f'<rect x="{x}" y="{y}" width="{wsum + size * 2}" height="{h}" rx="{h / 2}" fill="{t["chip"]}" stroke="{t["line"]}"/>']
    out.append(mono_line([(s, cols[c]) for s, c in parts], x + size, y + h / 2 + size * 0.36, size)[0])
    return "".join(out)


def hero(repo, theme):
    """README hero, 1280x400: 64px margins, 12-col grid; text on cols 1-6, card on cols 7-12."""
    t, acc = THEMES[theme], ACCENTS[repo]
    at = acc[theme]
    r = REPOS[repo]
    W, H = 1280, 400
    uid = f"{repo}-{theme}-h"
    b = [background(W, H, t, theme, acc, uid)]
    b.append(motif(repo, 1150, 96, 120, acc["base"], 0.10 if theme == "dark" else 0.08))
    b.append(brand_row(64, 52, 36, t))
    b.append(text(r["name"], 64, 146, 15, at, face=MONO_M)[0])
    b.append(text(r["title"], 61, 214, 66, t["text"], weight=900, tracking=-0.05)[0])
    for i, line in enumerate(r["sub"]):
        b.append(text(line, 64, 262 + i * 30, 23, t["muted"], weight=400, tracking=-0.01)[0])
    b.append(cmd_chip(r["cmd"], 64, 312, 15, t, at))
    b.append(card(repo, 690, 52, 526, 296, t, acc, at))
    return svg_doc(W, H, "".join(b), f"{r['title']} by Remote First Jobs. {' '.join(r['sub'])}")


def social(repo, theme):
    """Repository social preview, 1280x640 (GitHub: 1280 by 640 for best display, under 1 MB)."""
    t, acc = THEMES[theme], ACCENTS[repo]
    at = acc[theme]
    r = REPOS[repo]
    W, H = 1280, 640
    uid = f"{repo}-{theme}-s"
    b = [background(W, H, t, theme, acc, uid, red_at=(0.1, 0.0), acc_at=(0.8, 0.6))]
    b.append(motif(repo, 1130, 120, 150, acc["base"], 0.10 if theme == "dark" else 0.08))
    b.append(brand_row(64, 64, 48, t))
    b.append(text(r["name"], 64, 216, 20, at, face=MONO_M)[0])
    b.append(text(r["title"], 60, 300, 76, t["text"], weight=900, tracking=-0.05)[0])
    for i, line in enumerate(r["sub"]):
        b.append(text(line, 64, 362 + i * 38, 29, t["muted"], weight=400, tracking=-0.01)[0])
    b.append(cmd_chip(r["cmd"], 64, 462, 17, t, at))
    y, height = (167, 333) if repo == "jobs" else (176, 324)
    b.append(card(repo, 700, y, 516, height, t, acc, at))
    b.append(f'<rect x="64" y="560" width="1152" height="1" fill="{t["line"]}"/>')
    b.append(text(f"github.com/remotefirstjobs/{r['name']}", 64, 600, 18, t["muted"], face=MONO)[0])
    b.append(text(r["site"], 1216, 600, 18, t["text"], face=MONO_M, anchor="end")[0])
    return svg_doc(W, H, "".join(b), f"{r['title']} by Remote First Jobs")


def org_social(theme):
    """The .github repository links to the three published products."""
    t, acc = THEMES[theme], ACCENTS["mcp"]
    accent = "#c7a6ff" if theme == "dark" else acc[theme]
    border = "#313840" if theme == "dark" else t["line"]
    b = [background(1280, 640, t, theme, acc, f"profile-{theme}", red_at=(0.1, 0), acc_at=(0.8, 0.6)),
         motif("mcp", 1116, 111, 148, acc["base"], 0.11), mark(64, 64, 68),
         text("remotefirstjobs", 64, 216, 20, accent, face=MONO_M)[0],
         text("Remote First Jobs", 60, 300, 72, t["text"], weight=900, tracking=-0.05)[0],
         text("Explore remote jobs from company", 64, 362, 29, t["muted"], tracking=-0.01)[0],
         text("career pages in the tools you use.", 64, 400, 29, t["muted"], tracking=-0.01)[0],
         cmd_chip([("https://", "muted"), ("remotefirstjobs.com", "text")], 64, 462, 17, t, accent)]
    rows = [("api", "Get job listings as JSON"), ("rss", "Subscribe by category or skill"),
            ("mcp", "Search jobs in your AI assistant")]
    for i, (repo, desc) in enumerate(rows):
        x, y = 722, 147 + i * 112
        color = ACCENTS[repo][theme]
        b.append(f'<rect x="{x}" y="{y}" width="494" height="94" rx="16" fill="{t["card"]}" stroke="{border}"/>')
        b.append(f'<rect x="{x+18}" y="{y+19}" width="56" height="56" rx="13" fill="{ACCENTS[repo]["base"]}" fill-opacity=".15"/>')
        b.append(motif(repo, x + 46, y + 47, 18, color, 1))
        b.append(text(REPOS[repo]["name"], x + 94, y + 38, 17, color, face=MONO_M)[0])
        b.append(text(desc, x + 94, y + 66, 19, t["text"], weight=600, tracking=-0.02)[0])
        b.append(text("→", x + 467, y + 55, 23, t["muted"], anchor="end")[0])
    b.append(f'<rect x="64" y="560" width="1152" height="1" fill="{t["line"]}"/>')
    b.append(text("github.com/remotefirstjobs/.github", 64, 600, 18, t["muted"], face=MONO)[0])
    b.append(text("remotefirstjobs.com", 1216, 600, 18, t["text"], face=MONO_M, anchor="end")[0])
    return svg_doc(1280, 640, "".join(b), "Remote First Jobs on GitHub")


def org_banner(theme):
    """Org profile hero, 1280x400: the brand left, the three repos as one family right."""
    t = THEMES[theme]
    W, H = 1280, 400
    uid = f"org-{theme}"
    b = [background(W, H, t, theme, ACCENTS["mcp"], uid, red_at=(0.15, 0.1), acc_at=(0.85, 0.5))]
    b.append(mark(64, 64, 72))
    b.append(text("Remote First Jobs", 61, 214, 66, t["text"], weight=900, tracking=-0.05)[0])
    b.append(text("Remote jobs from company career pages,", 64, 262, 23, t["muted"], tracking=-0.01)[0])
    b.append(text("free to build on: an API, RSS feeds and an MCP server.", 64, 292, 23, t["muted"], tracking=-0.01)[0])
    b.append(cmd_chip([("https://", "muted"), ("remotefirstjobs.com", "text")], 64, 322, 15, t, RED if theme == "dark" else "#C70035"))
    rows = [("api", "remote-jobs-api", "Remote jobs as JSON, no key"),
            ("rss", "remote-jobs-rss", "A feed per category and skill"),
            ("mcp", "remote-jobs-mcp", "Jobs inside your AI assistant")]
    y = 64
    for repo, name, desc in rows:
        acc = ACCENTS[repo]
        at = acc[theme]
        x, w, h = 754, 462, 80
        b.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="{t["card"]}" stroke="{t["line"]}"/>')
        b.append(f'<rect x="{x + 18}" y="{y + 16}" width="48" height="48" rx="10" fill="{acc["base"]}" fill-opacity="0.14"/>')
        b.append(motif(repo, x + 42, y + 40, 15, at, 1))
        b.append(text(name, x + 84, y + 36, 15, at, face=MONO_M)[0])
        b.append(text(desc, x + 84, y + 60, 19, t["text"], weight=600, tracking=-0.02)[0])
        b.append(text("→", x + w - 24, y + 48, 20, t["faint"], anchor="end")[0])
        y += h + 16
    return svg_doc(W, H, "".join(b), "Remote First Jobs: remote jobs from company career pages, free to build on")


DIAGRAMS = {
    "api": [("Career pages", ["Jobs come from company", "career pages, never", "from other job boards"], None),
            ("Remote First Jobs", ["Each job gets its", "own page on", "remotefirstjobs.com"], "brand"),
            ("GET /api/search-jobs", ["JSON, 100 jobs a page,", "up to 500 per query"], "acc"),
            ("Your app or site", ["Credit Remote First", "Jobs and link each", "job to its page"], None)],
    "rss": [("Career pages", ["Jobs come from company", "career pages, never", "from other job boards"], None),
            ("Remote First Jobs", ["Each job gets its", "own page on", "remotefirstjobs.com"], "brand"),
            ("/rss/jobs/<slug>.rss", ["Newest 100 jobs per", "feed, each at least", "6 hours old"], "acc"),
            ("Your RSS reader", ["Feedly, Inoreader or", "any app that reads", "RSS"], None)],
    "mcp": [("You ask", ["“Find remote senior", "Go jobs in Europe”"], None),
            ("Your AI app", ["Claude, Cursor or", "VS Code calls the", "server's tools"], None),
            ("@remotefirstjobs/mcp", ["search_jobs, get_job,", "list_categories, runs", "on your computer"], "acc"),
            ("Remote Jobs API", ["remotefirstjobs.com,", "free, no key"], "brand")],
}
DIAGRAM_NOTES = {
    "api": "Jobs reach the free API 24 hours after they go live on the site. Responses are cached for 10 minutes.",
    "rss": "Every jobs page on Remote First Jobs has a matching feed: swap the slug in the URL.",
    "mcp": "Only your search words, the category and a page number go to remotefirstjobs.com.",
}


def diagram(repo, theme):
    """How-it-works flow, 1280 wide on the hero grid; type sized to stay legible at README width (about 830 px)."""
    t, acc = THEMES[theme], ACCENTS[repo]
    at = acc[theme]
    W, H = 1280, 360 if repo == "mcp" else 310
    uid = f"{repo}-{theme}-d"
    b = [f'<defs><marker id="ar-{uid}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
         f'<path d="M0 0 L10 5 L0 10 z" fill="{t["faint"]}"/></marker></defs>',
         f'<rect width="{W}" height="{H}" rx="16" fill="{t["bg"]}"/>']
    n = DIAGRAMS[repo]
    x, gap, y, h = 64, 36, 48, 192
    w = (W - 2 * x - 3 * gap) / 4
    for i, (title, lines, kind) in enumerate(n):
        nx = x + i * (w + gap)
        stroke = at if kind == "acc" else (RED if kind == "brand" else t["line"])
        b.append(f'<rect x="{nx}" y="{y}" width="{w}" height="{h}" rx="14" fill="{t["card"]}" stroke="{stroke}" stroke-width="{2 if kind else 1}"/>')
        if kind == "brand":
            b.append(mark(nx + 20, y + 20, 34))
        elif kind == "acc":
            b.append(f'<rect x="{nx + 20}" y="{y + 20}" width="34" height="34" rx="8" fill="{acc["base"]}" fill-opacity="0.16"/>')
            b.append(motif(repo, nx + 37, y + 37, 11, at, 1))
        else:
            b.append(f'<rect x="{nx + 20}" y="{y + 20}" width="34" height="34" rx="8" fill="{t["card2"]}" stroke="{t["line"]}"/>')
            b.append(text(str(i + 1), nx + 37, y + 43, 17, t["muted"], face=MONO_M, anchor="middle")[0])
        tf = MONO_M if title.startswith(("GET", "/", "@")) else None
        b.append(text(title, nx + 20, y + 92, 18 if tf else 22, at if kind == "acc" else t["text"], weight=700, tracking=-0.02, face=tf)[0])
        for j, ln in enumerate(lines):
            b.append(text(ln, nx + 20, y + 124 + j * 24, 18, t["muted"])[0])
        if i < len(n) - 1:
            ax = nx + w + 5
            b.append(f'<path d="M{ax} {y + h / 2} H{ax + gap - 10}" stroke="{t["faint"]}" stroke-width="2" marker-end="url(#ar-{uid})"/>')
    note_y = y + h + 56
    if repo == "mcp":
        rx0, rx1 = x + w / 2, x + 3 * (w + gap) + w / 2
        b.append(f'<path d="M{rx1} {y + h + 4} V{y + h + 28} H{rx0} V{y + h + 8}" fill="none" stroke="{at}" stroke-width="2" stroke-dasharray="6 5" marker-end="url(#ar-{uid})"/>')
        b.append(text("jobs come back with their Remote First Jobs links", (rx0 + rx1) / 2, y + h + 54, 16, at, face=MONO, anchor="middle")[0])
        note_y = y + h + 100
    b.append(text(DIAGRAM_NOTES[repo], 64, note_y, 18, t["muted"])[0])
    return svg_doc(W, H, "".join(b), f"How {REPOS[repo]['title']} works")


def badge_logo():
    """The mark as a shields.io logo data URI (base64 SVG)."""
    s = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 300 300"><rect width="300" height="300" rx="48" fill="{RED}"/><path d="{LOGO_R}" fill="#fff"/></svg>'
    return "data:image/svg+xml;base64," + base64.b64encode(s.encode()).decode()


def main():
    for d in ("banners", "social", "diagrams", "badges"):
        (OUT / d).mkdir(exist_ok=True)
    PROFILE.mkdir(parents=True, exist_ok=True)
    for repo in REPOS:
        for theme in THEMES:
            (OUT / "banners" / f"{repo}-hero-{theme}.svg").write_text(hero(repo, theme))
            (OUT / "social" / f"{repo}-social-{theme}.svg").write_text(social(repo, theme))
            if repo in DIAGRAMS:
                (OUT / "diagrams" / f"{repo}-flow-{theme}.svg").write_text(diagram(repo, theme))
    for theme in THEMES:
        (OUT / "social" / f"org-social-{theme}.svg").write_text(org_social(theme))
        (PROFILE / f"org-hero-{theme}.svg").write_text(org_banner(theme))
    (OUT / "badges" / "logo-datauri.txt").write_text(badge_logo() + "\n")


if __name__ == "__main__":
    main()
