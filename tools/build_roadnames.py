"""Road names for the segments in roadnet.json (used by the Street View drive's junction cards).

Run from the repo root, after build_roadnet.py:   py tools/build_roadnames.py
Reads the same cached Overpass tiles; writes roadnames.json:
  {"names": ["", ...], "e": [name index per roadnet edge], "edges": number of edges it was built for}
"""
import glob, json, os, collections

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# names people use, where OpenStreetMap has only the formal one or several spellings
ALIAS = {
    "Jawaharlal Nehru Marg": "Bailey Road", "Jawahar Lal Nehru Marg": "Bailey Road", "Nehru Marg": "Bailey Road",
    "Jawaharlal Nehru Path": "Bailey Road", "Nehru Path": "Bailey Road",
}


def name_of(t):
    for k in ("name:en", "name", "alt_name", "official_name", "ref"):
        v = (t.get(k) or "").split(";")[0].strip()
        if v and v.isascii(): return ALIAS.get(v, v)
    return ""


def main():
    net = json.load(open(os.path.join(ROOT, "roadnet.json"), encoding="utf-8"))
    nodes, ways = {}, {}
    for fn in glob.glob(os.path.join(ROOT, "tools", "osm_cache", "25.*_85.*.json")):
        for el in json.load(open(fn, encoding="utf-8"))["elements"]:
            if el["type"] == "node": nodes[el["id"]] = (round(round(el["lat"], 7) * 1e5), round(round(el["lon"], 7) * 1e5))
            elif el["type"] == "way" and "highway" in el.get("tags", {}): ways[el["id"]] = el
    # every road way passing through a point, keyed by its rounded coordinates
    at = collections.defaultdict(set)
    for w in ways.values():
        for x in w["nodes"]:
            if x in nodes: at[nodes[x]].add(w["id"])
    names, idx, out, miss = [""], {"": 0}, [], 0
    n, E = net["n"], net["e"]
    for i, g in enumerate(net["g"]):
        a, b, c = E[4 * i], E[4 * i + 1], net["hw"][E[4 * i + 3] & 15]
        x, y = n[2 * a], n[2 * a + 1]; pts = [(x, y)]
        for k in range(0, len(g), 2): x += g[k]; y += g[k + 1]; pts.append((x, y))
        pts.append((n[2 * b], n[2 * b + 1]))
        common = set.intersection(*(at.get(p, set()) for p in pts))
        same = [w for w in common if ways[w]["tags"]["highway"].replace("_link", "") == c]
        if not same: miss += 1
        nm = next((v for v in (name_of(ways[w]["tags"]) for w in sorted(same)) if v), "")
        if nm not in idx: idx[nm] = len(names); names.append(nm)
        out.append(idx[nm])
    s = json.dumps({"names": names, "e": out, "edges": len(out)}, separators=(",", ":"))
    open(os.path.join(ROOT, "roadnames.json"), "w", encoding="utf-8").write(s)
    print(len(out), "edges,", sum(1 for v in out if v), "named,", miss, "not matched,", len(names) - 1, "names,", len(s) // 1000, "KB")
    print(collections.Counter(names[v] for v in out if v).most_common(60))


if __name__ == "__main__":
    main()
