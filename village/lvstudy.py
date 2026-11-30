"""Team LV study of the village: 22 MV/LV transformers (160 kVA) and the 533
subscribers they feed, with positions (EPSG:2154 + WGS84) and cable lengths.
Source: coordinates.txt in the shared folder (copied to data/lv_coordinates.txt)."""
import os

PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "lv_coordinates.txt")
_cache = {}


def load(path=PATH):
    if path in _cache:
        return _cache[path]
    trs, subs = [], []
    if os.path.exists(path):
        for line in open(path, encoding="utf-8"):
            if not line.strip() or line.startswith("#"):
                continue
            c = line.rstrip("\n").split("\t")
            if len(c) < 9:
                continue
            d = dict(type=c[0], id=c[1], kVA=float(c[2]), tr=c[3], cable_m=float(c[4]),
                     x=float(c[5]), y=float(c[6]), lon=float(c[7]), lat=float(c[8]))
            (trs if d["type"] == "Transformer" else subs).append(d)
    data = dict(trs=trs, subs=subs)
    _cache[path] = data
    return data


def summary(ks=0.35):
    """One row per transformer: subscribers, contracted kVA, diversified load, loading, longest cable."""
    d = load()
    rows = []
    for t in d["trs"]:
        s = [x for x in d["subs"] if x["tr"] == t["id"]]
        kva = sum(x["kVA"] for x in s)
        special = ", ".join(f"{x['type']} {x['kVA']:.0f}" for x in s if x["type"] != "Subscriber")
        S = kva * ks
        rows.append(dict(id=t["id"], Sn=t["kVA"], n=len(s), kva=kva, S=S, load=100 * S / t["kVA"],
                         cable=max((x["cable_m"] for x in s), default=0.0), special=special,
                         lat=t["lat"], lon=t["lon"]))
    return rows


def table(ks=0.35):
    rows = summary(ks)
    cols = ["transformer", "Sn kVA", "subscribers", "contracted kVA", f"x ks {ks:g} = kVA", "loading %",
            "longest cable m", "special loads", "lat", "lon"]
    out = [[r["id"], r["Sn"], r["n"], round(r["kva"]), round(r["S"], 1), round(r["load"], 1),
            round(r["cable"], 1), r["special"] or "-", r["lat"], r["lon"]] for r in rows]
    tot_n = sum(r["n"] for r in rows)
    tot_k = sum(r["kva"] for r in rows)
    out.append(["total", sum(r["Sn"] for r in rows), tot_n, round(tot_k), round(tot_k * ks, 1),
                "", round(max(r["cable"] for r in rows), 1), "", "", ""])
    return cols, out
