"""Pass / wait / too-narrow audit of Seoul sidewalk segments.

usage: python3 -I model.py <segments.json> <results.json>
Standard library only. Seed fixed (20261227).
"""
import bisect, json, random, statistics, sys

SEED = 20261227
W_R, W_C, D = 0.8, 1.2, 0.5            # baseline: robot width, wheelchair width, obstacle deduction (m)
WR_GRID = [round(0.4 + 0.1 * i, 1) for i in range(9)]  # 0.4 .. 1.2
WC_SET = [0.915, 1.2, 1.5]
D_SET = [0.0, 0.25, 0.5, 0.75, 1.0]
BAY_SPACING, BAY_SIDE = 50.0, 1.5     # m, Korean accessibility rule (passing area every 50 m, 1.5 x 1.5 m)


def classify(w, wr, wc, d):
    e = w - d
    if e >= wr + wc:
        return "pass"
    if e >= max(wr, wc):
        return "wait"
    return "narrow"


def km_by_class(segs, wr, wc, d, weight="length"):
    out = {"pass": 0.0, "wait": 0.0, "narrow": 0.0}
    for s in segs:
        out[classify(s["width"], wr, wc, d)] += s["length"] if weight == "length" else 1
    if weight == "length":
        out = {k: v / 1000 for k, v in out.items()}
    return out


def share(segs, wr=W_R, wc=W_C, d=D, weight="length"):
    k = km_by_class(segs, wr, wc, d, weight)
    tot = sum(k.values()) or 1
    return {c: v / tot for c, v in k.items()}


def wquantile(segs, q):
    s = sorted(segs, key=lambda x: x["width"])
    tot = sum(x["length"] for x in s)
    acc = 0
    for x in s:
        acc += x["length"]
        if acc >= q * tot:
            return x["width"]
    return s[-1]["width"]


def boot_ci(segs, stat, reps=2000, rng=None):
    rng = rng or random.Random(SEED)
    n = len(segs)
    vals = sorted(stat([segs[rng.randrange(n)] for _ in range(n)]) for _ in range(reps))
    return vals[int(0.025 * reps)], vals[int(0.975 * reps) - 1]


def pass_share(segs):
    return share(segs)["pass"]


def main(src, dst):
    data = json.load(open(src))
    rows = data["rows"]
    steps = [("Rows in source file", len(rows), sum((r["length"] or 0) for r in rows if r["length"] and r["length"] > 0) / 1000)]
    segs = [r for r in rows if r["width"] is not None and r["length"] is not None]
    steps.append(("Width and length both recorded", len(segs), sum(max(s["length"], 0) for s in segs) / 1000))
    segs = [s for s in segs if s["length"] > 0 and s["width"] > 0]
    steps.append(("Length > 0 and width > 0", len(segs), sum(s["length"] for s in segs) / 1000))
    segs = [s for s in segs if 0.3 <= s["width"] <= 15 and s["length"] <= 20000]
    steps.append(("Width 0.3-15 m, length <= 20 km", len(segs), sum(s["length"] for s in segs) / 1000))
    total_km = sum(s["length"] for s in segs) / 1000

    # area consistency (data quality): |length*width - area| / area <= 10 %
    area_ok = None
    with_area = [s for s in segs if s.get("area")]
    if with_area:
        ok = [s for s in with_area if abs(s["length"] * s["width"] - s["area"]) <= 0.10 * s["area"]]
        area_ok = {"n": len(with_area), "consistent": len(ok), "share": len(ok) / len(with_area)}

    base_km = km_by_class(segs, W_R, W_C, D)
    base_share = {k: v / total_km for k, v in base_km.items()}
    below_wc = sum(s["length"] for s in segs if s["width"] - D < W_C) / 1000

    # width distribution, length weighted, 0.25 m bins
    edges = [0.25 * i for i in range(0, 41)]  # 0..10 m, last bin = 10+
    hist = [0.0] * len(edges)
    for s in segs:
        i = min(int(s["width"] / 0.25), len(edges) - 1)
        hist[i] += s["length"] / 1000
    thresholds = {t: sum(s["length"] for s in segs if s["width"] >= t) / 1000 / total_km for t in (1.5, 2.0, 2.5, 3.0)}

    # scenario grid
    grid = []
    for wc in WC_SET:
        for d in D_SET:
            for wr in WR_GRID:
                k = km_by_class(segs, wr, wc, d)
                grid.append({"wc": wc, "d": d, "wr": wr, **{c: round(v, 3) for c, v in k.items()}})

    def g(wr, wc, d, c="pass"):
        return next(x[c] for x in grid if x["wr"] == wr and x["wc"] == wc and x["d"] == d)

    # width elasticity: km of pass-room per 10 cm of robot width around 0.8 m (0.7..0.9), baseline wc
    elastic = {str(d): (g(0.7, W_C, d) - g(0.9, W_C, d)) / 2 for d in D_SET}

    # Monte Carlo: d ~ U(0,1), wc in {0.915, 1.2}, wr = 0.8
    widths = sorted(s["width"] for s in segs)
    order = sorted(segs, key=lambda s: s["width"])
    suffix = [0.0] * (len(order) + 1)
    for i in range(len(order) - 1, -1, -1):
        suffix[i] = suffix[i + 1] + order[i]["length"]
    rng = random.Random(SEED)
    mc = []
    for _ in range(10000):
        d = rng.uniform(0, 1.0)
        wc = rng.choice([0.915, 1.2])
        i = bisect.bisect_left(widths, d + W_R + wc - 1e-9)
        mc.append(suffix[i] / 1000)
    mc.sort()
    mc_res = {"median_km": mc[5000], "p05_km": mc[500], "p95_km": mc[9500],
              "median_share": mc[5000] / total_km, "p05_share": mc[500] / total_km, "p95_share": mc[9500] / total_km}

    # the 2.5 m rule for 1.2 m robots
    wide = [s for s in segs if s["width"] >= 2.5]
    wide_km = sum(s["length"] for s in wide) / 1000
    resid_hist = [0.0] * 16  # residual width W - D - 1.2 in 0.25 m bins from 0 to 4 (last = 4+)
    for s in wide:
        r = s["width"] - D - 1.2
        resid_hist[max(0, min(int(r / 0.25), 15))] += s["length"] / 1000
    rule = {"wide_km": wide_km, "wide_share_of_all": wide_km / total_km,
            "resid_lt_wc": sum(s["length"] for s in wide if s["width"] - D - 1.2 < W_C) / 1000 / (wide_km or 1),
            "resid_lt_ada": sum(s["length"] for s in wide if s["width"] - D - 1.2 < 0.915) / 1000 / (wide_km or 1),
            "resid_lt_wc_d0": sum(s["length"] for s in wide if s["width"] - 1.2 < W_C) / 1000 / (wide_km or 1),
            "resid_hist": resid_hist}

    # districts
    by = {}
    for s in segs:
        m = str(s.get("manager", "")).strip() or "(blank)"
        by.setdefault(m, []).append(s)
    districts = []
    brng = random.Random(SEED)
    for m, ss in sorted(by.items()):
        km = sum(x["length"] for x in ss) / 1000
        rec = {"name": m, "n": len(ss), "km": km, "pass_share": pass_share(ss),
               "median_width": wquantile(ss, 0.5), "is_gu": m.endswith("구")}
        if len(ss) >= 30:
            rec["ci"] = boot_ci(ss, pass_share, 2000, brng)
        districts.append(rec)
    gus = [x for x in districts if x["is_gu"] and x["n"] >= 30]
    ratio = None
    if len(gus) >= 2:
        hi, lo = max(gus, key=lambda x: x["pass_share"]), min(gus, key=lambda x: x["pass_share"])
        ratio = {"hi": hi["name"], "hi_share": hi["pass_share"], "lo": lo["name"], "lo_share": lo["pass_share"],
                 "fold": hi["pass_share"] / lo["pass_share"] if lo["pass_share"] > 0 else None,
                 "gap_pp": (hi["pass_share"] - lo["pass_share"]) * 100}

    # construction year
    yrs = [s for s in segs if s.get("year")]
    bins = [("before 2000", 0, 1999), ("2000-2009", 2000, 2009), ("2010-2019", 2010, 2019), ("2020 or later", 2020, 2100)]
    years = []
    yrng = random.Random(SEED + 1)
    for lab, a, b in bins:
        ss = [s for s in yrs if a <= s["year"] <= b]
        if len(ss) < 30:
            years.append({"bin": lab, "n": len(ss)})
            continue
        years.append({"bin": lab, "n": len(ss), "km": sum(x["length"] for x in ss) / 1000,
                      "median_width": wquantile(ss, 0.5), "pass_share": pass_share(ss),
                      "ci": boot_ci(ss, pass_share, 2000, yrng),
                      "w_ci": boot_ci(ss, lambda z: wquantile(z, 0.5), 500, yrng)})

    # passing bays for the 'wait' class
    # policy scenario, not a legal requirement: one bay per started 50 m inside each wait-class segment
    import math
    nb = sum(math.ceil(s["length"] / BAY_SPACING) for s in segs if classify(s["width"], W_R, W_C, D) == "wait")
    nwait = sum(1 for s in segs if classify(s["width"], W_R, W_C, D) == "wait")
    bays = {"count": nb, "area_m2": nb * BAY_SIDE ** 2, "wait_segments": nwait}

    # robustness
    lo_w, hi_w = wquantile(segs, 0.01), wquantile(segs, 0.99)
    trimmed = [s for s in segs if lo_w <= s["width"] <= hi_w]
    robust = [
        {"check": "Baseline (length-weighted)", "pass": base_share["pass"]},
        {"check": "Segment count instead of length", "pass": share(segs, weight="count")["pass"]},
        {"check": "Drop top and bottom 1 % of widths", "pass": pass_share(trimmed)},
        {"check": "Drop segments shorter than 10 m", "pass": pass_share([s for s in segs if s["length"] >= 10])},
        {"check": "Wheelchair 0.915 m (US ADA) instead of 1.2 m", "pass": share(segs, wc=0.915)["pass"]},
        {"check": "No obstacle deduction (d = 0)", "pass": share(segs, d=0.0)["pass"]},
    ]
    if any(x["is_gu"] for x in districts):
        only_gu = [s for s in segs if str(s.get("manager", "")).strip().endswith("구")]
        robust.append({"check": "District-managed segments only", "pass": pass_share(only_gu)})

    res = {
        "meta": data["meta"], "seed": SEED,
        "params": {"wr": W_R, "wc": W_C, "d": D},
        "clean_steps": steps, "n": len(segs), "total_km": total_km,
        "median_width": wquantile(segs, 0.5), "p10_width": wquantile(segs, 0.1), "p90_width": wquantile(segs, 0.9),
        "area_check": area_ok,
        "base_km": base_km, "base_share": base_share, "below_wc_share": below_wc / total_km,
        "hist_edges": edges, "hist_km": hist, "share_at_least": thresholds,
        "half_metre_share": sum(s["length"] for s in segs if round(s["width"] * 100) % 50 == 0) / sum(s["length"] for s in segs),
        "at_25_share": sum(s["length"] for s in segs if abs(s["width"] - 2.5) < 1e-9) / sum(s["length"] for s in segs),
        "grid": grid, "elastic_km_per_10cm": elastic, "mc": mc_res,
        "rule25": rule, "districts": districts, "district_ratio": ratio,
        "years": years, "year_coverage": len(yrs) / len(segs), "bays": bays, "robust": robust,
    }
    json.dump(res, open(dst, "w"), ensure_ascii=False, indent=1)
    print(f"n={len(segs)} km={total_km:.1f} pass={base_share['pass']:.3f} wait={base_share['wait']:.3f} "
          f"narrow={base_share['narrow']:.3f} elastic(d=.5)={elastic['0.5']:.1f}km bays={bays['count']}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
