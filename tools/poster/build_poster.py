"""Build the A0 Patna poster.  Usage:  py tools/poster/build_poster.py [--blank]

Draws from OpenStreetMap data (cached in tools/osm_cache) and writes
tools/poster/out/patna-a0.pdf plus a PNG preview, using Microsoft Edge to print.
"""
import html, json, math, pathlib, subprocess, sys, time, urllib.parse, urllib.request
from PIL import ImageFont
import pypdfium2

HERE = pathlib.Path(__file__).parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))
from places import GROUPS, PLACES, KEY_ROADS

BLANK = "--blank" in sys.argv
OUT = HERE / "out"
OUT.mkdir(exist_ok=True)
CACHE = ROOT / "tools" / "osm_cache" / "poster_base.json"
BB = "25.52,84.98,25.71,85.37"


def fetch():
    q = f'''[out:json][timeout:180];(
way["highway"~"^(motorway|trunk|primary|secondary|tertiary|unclassified|residential|motorway_link|trunk_link|primary_link)$"]({BB});
way["railway"~"^(rail|subway|light_rail)$"]({BB});
way["natural"="water"]({BB}); relation["natural"="water"]({BB});
way["waterway"~"^(river|canal)$"]({BB});
way["leisure"~"^(park|stadium|golf_course)$"]({BB}); way["aeroway"~"^(runway|aerodrome)$"]({BB});
);out tags geom;'''
    for url in ["https://overpass-api.de/api/interpreter", "https://overpass.kumi.systems/api/interpreter"] * 2:
        try:
            req = urllib.request.Request(url, urllib.parse.urlencode({"data": q}).encode(),
                                         {"User-Agent": "map-poster-script/1.0"})
            data = json.load(urllib.request.urlopen(req, timeout=200))
            if data["elements"]:
                return data
        except Exception as e:
            print(url, e)
        time.sleep(15)
    sys.exit("Could not download map data")


if not CACHE.exists():
    CACHE.parent.mkdir(exist_ok=True)
    CACHE.write_text(json.dumps(fetch(), ensure_ascii=False), encoding="utf-8")
ELEMENTS = json.loads(CACHE.read_text(encoding="utf-8"))["elements"]

# ---------- page layout, all in millimetres ----------
W, H = 1189, 841
MAP = (12, 40, 1165, 789)  # x, y, width, height
# (longitude, mm from left) and (latitude, mm from top) inside the map frame.
# The map is NOT to scale: the central city is stretched, the outskirts squeezed.
XS = [(85.018, 0), (85.040, 48), (85.075, 165), (85.095, 280), (85.110, 400), (85.125, 525),
      (85.140, 660), (85.152, 745), (85.170, 840), (85.190, 915), (85.210, 990), (85.235, 1060), (85.276, 1165)]
YS = [(25.672, 0), (25.650, 62), (25.635, 140), (25.625, 232), (25.615, 345), (25.605, 462),
      (25.595, 565), (25.583, 645), (25.575, 688), (25.553, 789)]
INDEX = (150, 741, 950, 85)

# The Ganga bridges are shown as dotted arrows, not to scale: line (lat, lng) from
# the Patna bank, and where the name box sits (lat, lng, side of that point).
BRIDGES = [
    ("JP SETU", "to Sonepur (Saran)", "सोनपुर",
     [(25.6510, 85.0925), (25.6600, 85.1005), (25.6705, 85.1100)], (25.6650, 85.1060, "right")),
    ("MG SETU (GANDHI SETU)", "to Hajipur (Vaishali)", "हाजीपुर",
     [(25.6060, 85.2000), (25.6280, 85.2105), (25.6450, 85.2215), (25.6705, 85.2325)], (25.6520, 85.2262, "right")),
    ("NITISH SETU", "to Bidupur (Vaishali)", "कच्ची दरगाह → बिदुपुर",
     [(25.5610, 85.2590), (25.5800, 85.2700), (25.6050, 85.2725), (25.6300, 85.2735)], (25.6220, 85.2728, "left")),
]  # the index box, over the thinly built south


def interp(v, pairs):
    pairs = sorted(pairs)
    i = next((k for k in range(1, len(pairs)) if v <= pairs[k][0]), len(pairs) - 1)
    (a, b), (c, d) = pairs[i - 1], pairs[i]
    return b + (v - a) * (d - b) / (c - a)


class View:
    def __init__(self, x, y, w, h):
        self.x, self.y, self.w, self.h = x, y, w, h

    def xy(self, lat, lng):
        return (self.x + interp(lng, XS), self.y + interp(lat, YS))

    def inside(self, p, m=0):
        return self.x + m <= p[0] <= self.x + self.w - m and self.y + m <= p[1] <= self.y + self.h - m


main = View(*MAP)

FONTS = {}


def width(text, size, bold=False):
    key = bold
    if key not in FONTS:
        FONTS[key] = ImageFont.truetype("C:/Windows/Fonts/" + ("arialbd.ttf" if bold else "arial.ttf"), 100)
    return FONTS[key].getlength(text) * size / 100


def esc(t):
    return html.escape(t, quote=True)


def text(x, y, t, size, fill="#111", bold=False, anchor="start", halo=True, extra=""):
    st = f'stroke="#fff" stroke-width="{size*0.22:.2f}" stroke-linejoin="round" paint-order="stroke"' if halo else ""
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" '
            f'{"font-weight=\"bold\"" if bold else ""} {st} {extra}>{esc(t)}</text>')


def path(view, geom):
    return "M" + "L".join("%.2f %.2f" % view.xy(p["lat"], p["lon"]) for p in geom)


def rings(members):
    """Join the pieces of a multipolygon into closed rings."""
    parts = [list(m["geometry"]) for m in members if m.get("type") == "way" and m.get("geometry")]
    out = []
    while parts:
        r = parts.pop()
        joined = True
        while joined and r[0] != r[-1]:
            joined = False
            for i, q in enumerate(parts):
                if q[0] == r[-1]:
                    r += q[1:]
                elif q[-1] == r[-1]:
                    r += q[::-1][1:]
                elif q[-1] == r[0]:
                    r = q[:-1] + r
                elif q[0] == r[0]:
                    r = q[::-1][:-1] + r
                else:
                    continue
                parts.pop(i)
                joined = True
                break
        out.append(r)
    return out


NEW_BYPASS = (85.10, 85.20, 25.575, 25.598)  # NH22 counts as the bypass only here


def key_index(tags, geom):
    for i, (_, names, ref, _) in enumerate(KEY_ROADS):
        if tags.get("name") in names and not (
                tags["name"].startswith("Birchand") and any(p["lon"] < 85.1243 for p in geom)):
            return i
        if (ref and tags.get("highway") == "trunk" and ref in tags.get("ref", "").split(";")
                and all(NEW_BYPASS[0] < p["lon"] < NEW_BYPASS[1] and NEW_BYPASS[2] < p["lat"] < NEW_BYPASS[3] for p in geom)):
            return i
    return None


def is_ganga_bridge(tags, geom):
    """The road ways of the three bridges across the Ganga."""
    if tags.get("name", "").startswith("Kacchi Dargah"):
        return True
    lat = sum(p["lat"] for p in geom) / len(geom)
    lng = sum(p["lon"] for p in geom) / len(geom)
    if "NH22" in tags.get("ref", "") and "NH31" in tags.get("ref", ""):  # MG Setu
        return 25.606 < lat < 25.69 and 85.195 < lng < 85.237
    return (bool(tags.get("bridge")) and tags.get("highway") == "primary"  # JP Setu
            and 25.648 < lat < 25.695 and 85.085 < lng < 85.125)


def base_layers(view, scale):
    water, green, minor, mid, big, rail, metro, keys = [], [], [], [], [], [], [], []
    bridges = []
    for e in ELEMENTS:
        t = e.get("tags", {})
        if e["type"] == "relation":
            if t.get("natural") == "water":
                d = "".join(path(view, r) + "Z" for r in rings(e.get("members", [])) if len(r) > 2)
                water.append(f'<path d="{d}" fill="#a9d3f0" fill-rule="evenodd"/>')
            continue
        g = e.get("geometry")
        if not g:
            continue
        d = path(view, g)
        if t.get("natural") == "water":
            water.append(f'<path d="{d}Z" fill="#a9d3f0"/>')
        elif "waterway" in t:
            water.append(f'<path d="{d}" fill="none" stroke="#a9d3f0" stroke-width="{0.8*scale}"/>')
        elif "leisure" in t:
            green.append(f'<path d="{d}Z" fill="#cdebc0"/>')
        elif t.get("aeroway") == "runway":
            green.append(f'<path d="{d}" fill="none" stroke="#b8b8c4" stroke-width="{2.2*scale}"/>')
        elif t.get("aeroway") == "aerodrome":
            green.append(f'<path d="{d}Z" fill="#e6e6ee"/>')
        elif t.get("railway") == "rail":
            if not t.get("service"):
                rail.append(d)
        elif t.get("railway") in ("subway", "light_rail"):
            metro.append(d)
        elif "highway" in t:
            h = t["highway"]
            k = key_index(t, g)
            if is_ganga_bridge(t, g):
                bridges.append(d)
            elif k is not None:
                keys.append(f'<path d="{d}" stroke="{KEY_ROADS[k][3]}" stroke-width="{1.9*scale}"/>')
            elif h in ("residential", "unclassified"):
                minor.append(d)
            elif h == "tertiary":
                mid.append(d)
            else:
                big.append(d)

    def lines(ds, colour, w, extra=""):
        return f'<path d="{"".join(ds)}" fill="none" stroke="{colour}" stroke-width="{w*scale:.2f}" {extra}/>'

    return "".join(green + water) + "".join([
        lines(minor, "#d9d6d0", 0.28),
        lines(mid, "#b4aea4", 0.7),
        lines(big, "#8d867b", 1.3),
        lines(rail, "#222", 0.9), lines(rail, "#fff", 0.45, f'stroke-dasharray="{2.4*scale} {2.4*scale}"'),
        lines(metro, "#0891b2", 1.1, f'stroke-dasharray="{3*scale} {1.2*scale}"'),
        '<g fill="none" stroke-linecap="round" stroke-linejoin="round">', "".join(keys), "</g>",
            ])


# ---------- labels that do not overlap ----------
class Board:
    def __init__(self, view):
        self.view, self.boxes = view, []

    def free(self, b):
        v = self.view
        if b[0] < v.x + 1 or b[1] < v.y + 1 or b[2] > v.x + v.w - 1 or b[3] > v.y + v.h - 1:
            return False
        return all(b[2] <= o[0] or b[0] >= o[2] or b[3] <= o[1] or b[1] >= o[3] for o in self.boxes)


def road_labels(board, full):
    out = []
    for i, (label, _, _, colour) in enumerate(KEY_ROADS):
        segs = []
        for e in ELEMENTS:
            if e["type"] == "way" and "highway" in e.get("tags", {}) and key_index(e["tags"], e["geometry"]) == i:
                pts = [board.view.xy(p["lat"], p["lon"]) for p in e["geometry"]]
                segs += [(a, b) for a, b in zip(pts, pts[1:])]
        if not segs:
            print("road not found:", label)
            continue
        t = "?" * 8 if BLANK else label
        placed = []
        for size in (full, full * 0.82, full * 0.66, full * 0.52):
            if placed:
                break
            tw = width(t, size, True)
            cand = []
            for a, b in segs:
                m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
                near = [p for s in segs for p in s if math.dist(p, m) <= tw / 2]
                if len(near) < 2 or not board.view.inside(m):
                    continue
                mx = sum(p[0] for p in near) / len(near)
                my = sum(p[1] for p in near) / len(near)
                sxx = sum((p[0] - mx) ** 2 for p in near)
                syy = sum((p[1] - my) ** 2 for p in near)
                sxy = sum((p[0] - mx) * (p[1] - my) for p in near)
                ang = 0.5 * math.atan2(2 * sxy, sxx - syy)
                span = max(math.dist(p, m) for p in near)
                off = sum(abs((p[0] - m[0]) * math.sin(ang) - (p[1] - m[1]) * math.cos(ang)) for p in near) / len(near)
                cand.append((off - span * 0.15, m, ang))
            for side, (_, m, ang) in [(s, c) for s in (1, -1) for c in sorted(cand, key=lambda c: c[0])]:
                nx, ny = math.sin(ang), -math.cos(ang)
                if ny > 0:
                    nx, ny = -nx, -ny
                c = (m[0] + side * nx * size * 0.75, m[1] + side * ny * size * 0.75)
                n = max(1, int(tw / size))
                boxes = []
                for k in range(n + 1):
                    d = -tw / 2 + tw * k / n
                    px, py = c[0] + d * math.cos(ang), c[1] + d * math.sin(ang)
                    boxes.append((px - size * 0.5, py - size * 0.55, px + size * 0.5, py + size * 0.55))
                if all(board.free(b) for b in boxes) and all(math.dist(c, p) > 420 for p in placed):
                    board.boxes += boxes
                    placed.append(c)
                    out.append(text(c[0], c[1] + size * 0.35, t, size, colour, True, "middle",
                                    extra=f'transform="rotate({math.degrees(ang):.1f} {c[0]:.1f} {c[1]:.1f})"'))
                    if len(placed) == 2 or tw > 60:
                        break
        if not placed:
            print("road not labelled:", label)
    return "".join(out)


LANDMARKS = {l["name"]: l for l in json.loads((ROOT / "tools/data/landmarks.json").read_text(encoding="utf-8"))}
COLOUR = {k: c for k, _, c in GROUPS}
ITEMS = []
for name, group, star, pos, hi in PLACES:
    lm = LANDMARKS.get(name)
    if pos is None:
        pos = (lm["lat"], lm["lng"])
    ITEMS.append(dict(name=name, group=group, star=bool(star), lat=pos[0], lng=pos[1],
                      hi=hi or (lm or {}).get("hi", "")))
SEED = json.loads((ROOT / "seed.json").read_text(encoding="utf-8"))["places"]
PINS = [("HOME", "घर", SEED["home"]), ("OFFICE (Visvesvaraya Bhawan)", "कार्यालय", SEED["office"]),
        ("IN-LAWS", "ससुराल", SEED["in-laws"])]


def marker(x, y, group, r):
    c = COLOUR[group]
    if group in ("ghosp", "phosp"):
        fill, cross = (c, "#fff") if group == "ghosp" else ("#fff", c)
        a, b = r * 1.25, r * 0.38
        return (f'<rect x="{x-a:.1f}" y="{y-a:.1f}" width="{2*a}" height="{2*a}" rx="{r*0.3}" fill="{fill}" stroke="{c}" stroke-width="{r*0.3}"/>'
                f'<path d="M{x-b:.2f} {y-a*0.75:.2f}h{2*b}v{a*0.75-b}h{a*0.75-b}v{2*b}h{-(a*0.75-b)}v{a*0.75-b}h{-2*b}v{-(a*0.75-b)}h{-(a*0.75-b)}v{-2*b}h{a*0.75-b}Z" fill="{cross}"/>')
    if group in ("transport", "metro"):
        return f'<rect x="{x-r:.1f}" y="{y-r:.1f}" width="{2*r}" height="{2*r}" fill="{c}" stroke="#fff" stroke-width="0.4"/>'
    if group == "govt":
        return f'<path d="M{x} {y-r*1.4}L{x+r*1.4} {y}L{x} {y+r*1.4}L{x-r*1.4} {y}Z" fill="{c}" stroke="#fff" stroke-width="0.4"/>'
    if group == "loc":
        return ""
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{c}" stroke="#fff" stroke-width="0.4"/>'


def place_labels(view, big, small, hindi_size, items, pins_size, road_size, skip=None):
    board, marks, labels, leaders, lost, stars = Board(view), [], [], [], [], []
    board.boxes.append((INDEX[0] - 1, INDEX[1] - 1, INDEX[0] + INDEX[2] + 1, INDEX[1] + INDEX[3] + 1))
    todo = []
    for it in items:
        p = view.xy(it["lat"], it["lng"])
        if INDEX[0] < p[0] < INDEX[0] + INDEX[2] and INDEX[1] < p[1] < INDEX[1] + INDEX[3]:
            print("hidden under the index:", it["name"])
        if view.inside(p, 1):
            todo.append((it, p))
    pins = [(n, h, view.xy(v["lat"], v["lng"])) for n, h, v in PINS]
    pins = [p for p in pins if view.inside(p[2], 1)]
    for _, p in todo:
        board.boxes.append((p[0] - 1.6, p[1] - 1.6, p[0] + 1.6, p[1] + 1.6))
    for _, _, p in pins:
        r = pins_size * 0.8
        board.boxes.append((p[0] - r, p[1] - r, p[0] + r, p[1] + r))

    for name, dest, hi, line, (blat, blng, side) in BRIDGES:
        pts = [view.xy(*c) for c in line]
        d = "M" + "L".join("%.1f %.1f" % p for p in pts)
        marks.append(f'<path d="{d}" fill="none" stroke="#fff" stroke-width="6.5" stroke-linecap="round" stroke-linejoin="round"/>'
                     f'<path d="{d}" fill="none" stroke="#111827" stroke-width="3.8" stroke-linecap="round" stroke-dasharray="0.1 7"/>')
        (ax, ay), (bx, by) = pts[-2], pts[-1]
        a = math.atan2(by - ay, bx - ax)
        tip = [(bx + 4 * math.cos(a), by + 4 * math.sin(a))] + [
            (bx + 6 * math.cos(a + s), by + 6 * math.sin(a + s)) for s in (2.5, -2.5)]
        marks.append('<polygon points="%s" fill="#111827"/>' % " ".join("%.1f,%.1f" % p for p in tip))
        rows = [(name, 9.6, True), ("→ " + dest, 7.8, True), (hi, 7.4, False)]
        bw = max(width(t, s, b) for t, s, b in rows) + 6
        bh = sum(s * 1.15 for _, s, _ in rows) + 3
        px, py = view.xy(blat, blng)
        x = px + 6 if side == "right" else px - 6 - bw
        y = min(max(py - bh / 2, view.y + 3), view.y + view.h - bh - 3)
        board.boxes.append((x, y, x + bw, y + bh))
        stars.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{bw:.1f}" height="{bh:.1f}" rx="2.5" fill="#fff" stroke="#111827" stroke-width="0.9"/>')
        ty = y + 1.5
        for t, s, b in rows:
            stars.append(text(x + bw / 2, ty + s * 0.92, t, s, "#111827", b, "middle", False))
            ty += s * 1.15

    def place(p, lines, colour, bold, leader_colour):
        tw = max(width(t, s, bold) for t, s in lines)
        th = sum(s * 1.08 for _, s in lines)
        for gap in (2.6, 5, 8, 12, 17, 23, 30, 38, 48, 60, 74):
            dg = gap * 0.75
            spots = [(gap, -th / 2), (-gap - tw, -th / 2), (-tw / 2, -gap - th), (-tw / 2, gap),
                     (dg, -dg - th), (dg, dg), (-dg - tw, -dg - th), (-dg - tw, dg)]
            for dx, dy in spots:
                b = (p[0] + dx, p[1] + dy, p[0] + dx + tw, p[1] + dy + th)
                if board.free(b):
                    board.boxes.append(b)
                    if gap > 5:
                        ex = min(max(p[0], b[0]), b[2])
                        ey = min(max(p[1], b[1]), b[3])
                        leaders.append(f'<path d="M{p[0]:.1f} {p[1]:.1f}L{ex:.1f} {ey:.1f}" stroke="{leader_colour}" stroke-width="0.35" fill="none"/>')
                    y = b[1]
                    anchor, x = ("middle", (b[0] + b[2]) / 2) if dx == -tw / 2 else (
                        ("end", b[2]) if dx < 0 else ("start", b[0]))
                    for t, s in lines:
                        labels.append(text(x, y + s * 0.85, t, s, colour, bold, anchor))
                        y += s * 1.08
                    return True
        return False

    for name, hi, p in pins:
        r = pins_size * 0.8
        star = " ".join("%.2f,%.2f" % (p[0] + (r if i % 2 == 0 else r * 0.45) * math.sin(i * math.pi / 5),
                                       p[1] - (r if i % 2 == 0 else r * 0.45) * math.cos(i * math.pi / 5))
                        for i in range(10))
        stars.append(f'<polygon points="{star}" fill="#e11d48" stroke="#111" stroke-width="0.6"/>')
        if not place(p, [(name, pins_size), (hi, pins_size * 0.8)], "#be123c", True, "#be123c"):
            lost.append(name)
    # a few crowded places get their names in before the road names, to stay next to the dot
    early = lambda i: i["name"].startswith(("PMCH", "District Guest House", "School Examination"))
    order = sorted(todo, key=lambda t: (not early(t[0]), not t[0]["star"], t[0]["group"] == "loc"))
    roads = None
    for it, p in order:
        if it["name"].startswith(("MG Setu", "JP Setu", "Nitish Setu")):
            continue  # shown by its dotted arrow and name box
        if roads is None and not early(it):
            roads = road_labels(board, road_size)
        marks.append(marker(*p, it["group"], 2.4 if it["star"] else 1.8))
        size = big if it["star"] else small
        name = "........" if BLANK else it["name"]
        if it["group"] == "loc":
            name = name.upper()
        if skip and not it["star"] and skip(it):
            continue  # dot only here; named in the enlarged view
        lines = [(part, size) for part in name.split("\n")]
        if it["star"] and it["hi"] and not BLANK:
            lines.append((it["hi"], hindi_size))
        bold = it["star"] or it["group"] == "loc"
        colour = COLOUR[it["group"]]
        # try full size first, then slightly smaller where the city is crowded
        if not any(place(p, [(a, s * k) for a, s in lines], colour, bold, colour) for k in (1, 0.85, 0.72)):
            lost.append(it["name"])
    if roads is None:
        roads = road_labels(board, road_size)
    if lost:
        print("no room for:", lost)
    return roads + "".join(leaders + marks + stars + labels)


def map_panel(view, clip, scale, big, small, hi, pins_size, road_size, skip=None):
    ganga = []
    for lat, lng in ((25.6560, 85.1500), (25.6330, 85.1950)):
        p = view.xy(lat, lng)
        if view.inside(p, 20):
            ganga.append(text(*p, "G A N G A   गंगा", road_size * 1.6, "#1e6aa8", True, "middle"))
    return (f'<clipPath id="{clip}"><rect x="{view.x}" y="{view.y}" width="{view.w}" height="{view.h:.1f}"/></clipPath>'
            f'<g clip-path="url(#{clip})"><rect x="{view.x}" y="{view.y}" width="{view.w}" height="{view.h:.1f}" fill="#fbf9f4"/>'
            + base_layers(view, scale)
            + place_labels(view, big, small, hi, ITEMS, pins_size, road_size, skip)
            + "".join(ganga) + "</g>"
            f'<rect x="{view.x}" y="{view.y}" width="{view.w}" height="{view.h:.1f}" fill="none" stroke="#111" stroke-width="0.8"/>')


# ---------- page ----------
svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}mm" height="{H}mm" viewBox="0 0 {W} {H}" '
       'font-family="Arial, \'Nirmala UI\', sans-serif"><rect width="100%" height="100%" fill="#fff"/>']
svg.append(text(12, 29, "PATNA  पटना", 24, "#111", True, halo=False))
svg.append(text(180, 27, "Fill in the names from memory" if BLANK else "My map of the city: learn the coloured roads first, then the large names",
                9, "#444", halo=False))
svg.append(text(W - 12, 27, "NOT TO SCALE  ·  © OpenStreetMap contributors  ·  some positions checked on Google Maps", 5.5, "#555", anchor="end", halo=False))
svg.append(map_panel(main, "m", 1.35, 10.2, 7.8, 7.6, 13.0, 9.2))

# grid letters and numbers
COLS, ROWS = 10, 5
for i in range(1, COLS):
    x = main.x + main.w * i / COLS
    svg.append(f'<path d="M{x:.1f} {main.y}v4M{x:.1f} {main.y+main.h:.1f}v-4" stroke="#111" stroke-width="0.6"/>')
for i in range(1, ROWS):
    y = main.y + main.h * i / ROWS
    svg.append(f'<path d="M{main.x} {y:.1f}h4M{main.x+main.w} {y:.1f}h-4" stroke="#111" stroke-width="0.6"/>')
for i in range(COLS):
    svg.append(text(main.x + main.w * (i + 0.5) / COLS, main.y - 2, "ABCDEFGHIJ"[i], 6, "#444", True, "middle", False))
for i in range(ROWS):
    svg.append(text(6, main.y + main.h * (i + 0.5) / ROWS, str(i + 1), 6, "#444", True, "middle", False))

# north arrow
nx, ny = main.x + main.w - 16, main.y + 24
svg.append(f'<path d="M{nx} {ny-14}l6 18l-6 -5l-6 5Z" fill="#111"/>' + text(nx, ny + 13, "N", 9, "#111", True, "middle"))

# index, grouped, with grid squares
def square(it):
    p = main.xy(it["lat"], it["lng"])
    col = min(COLS - 1, max(0, int((p[0] - main.x) / main.w * COLS)))
    row = min(ROWS - 1, max(0, int((p[1] - main.y) / main.h * ROWS)))
    return "ABCDEFGHIJ"[col] + str(row + 1)


rows = []
for key, head, colour in GROUPS:
    rows.append(("head", head, colour, ""))
    rows += [("item", it["name"], colour, square(it))
             for it in sorted((i for i in ITEMS if i["group"] == key), key=lambda i: i["name"])]
bx, by, bw, bh = INDEX
svg.append(f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="3" fill="#fff" stroke="#111" stroke-width="0.8"/>')
ix, iy0, iw = bx + 5, by + 1, bw - 8
NCOL = 13
per = math.ceil((len(rows) + 6) / NCOL)
step = (by + bh - 3 - iy0) / per
size = min(4.6, step * 0.82)
col = n = 0
for i, (kind, t, colour, sq) in enumerate(rows):
    if n >= per or (kind == "head" and n >= per - 2):
        col, n = col + 1, 0
    x, y = ix + col * iw / NCOL, iy0 + step * (n + 0.9)
    if kind == "head":
        svg.append(text(x, y, t, size * 1.12, colour, True, halo=False))
    else:
        shown = "................" if BLANK else t.replace("\n", " ")
        fit = min(size, size * (iw / NCOL - 13) / width(shown, size))
        svg.append(text(x, y, shown, round(fit, 2), "#222", halo=False))
        svg.append(text(x + iw / NCOL - 5, y, sq, size, "#666", anchor="end", halo=False))
    n += 1
if col >= NCOL:
    print("index overflowed")
svg.append("</svg>")

name = "patna-a0-v6-blank" if BLANK else "patna-a0-v6"
page = OUT / (name + ".html")
page.write_text('<!doctype html><meta charset="utf-8"><style>@page{size:1189mm 841mm;margin:0}'
                'body{margin:0}svg{display:block}</style>' + "".join(svg), encoding="utf-8")
edge = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
pdf = OUT / (name + ".pdf")
pdf.unlink(missing_ok=True)
subprocess.run([edge, "--headless", "--disable-gpu", "--no-pdf-header-footer",
                f"--user-data-dir={OUT / 'edge-profile'}", f"--print-to-pdf={pdf}", page.as_uri()],
               check=True, timeout=180, capture_output=True)
for _ in range(60):
    if pdf.exists():
        break
    time.sleep(1)
time.sleep(2)
doc = pypdfium2.PdfDocument(str(pdf))
print("pages:", len(doc), "size mm:", [round(v * 25.4 / 72) for v in doc[0].get_size()])
doc[0].render(scale=4000 / doc[0].get_size()[0]).to_pil().save(OUT / (name + "-preview.png"))
print("written", pdf)
