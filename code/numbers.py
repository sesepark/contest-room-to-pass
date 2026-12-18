"""Turn results.json into printable strings and data-driven phrases (n.json) for the Typst manuscript.
usage: python3 -I numbers.py <results.json> <n.json> [--fixture]"""
import json, sys
from figs import GU_EN


def P(x, nd=1):
    return f"{x * 100:.{nd}f}%"


def K(x):
    return f"{x:,.0f}"


def main(src, dst, fixture=False):
    r = json.load(open(src))
    s, km = r["base_share"], r["base_km"]
    n = {"fixture": fixture, "file": r["meta"]["file"], "sheet": r["meta"]["sheet"],
         "columns": ", ".join(f"{k} = “{v}”" for k, v in r["meta"]["columns"].items()),
         "n": K(r["n"]), "total_km": K(r["total_km"]), "median_w": f"{r['median_width']:.1f}",
         "p10_w": f"{r['p10_width']:.1f}", "p90_w": f"{r['p90_width']:.1f}",
         "pass": P(s["pass"]), "wait": P(s["wait"]), "narrow": P(s["narrow"]),
         "pass0": P(s["pass"], 0), "wait0": P(s["wait"], 0), "narrow0": P(s["narrow"], 0),
         "pass_km": K(km["pass"]), "wait_km": K(km["wait"]), "narrow_km": K(km["narrow"]),
         "below_wc": P(r["below_wc_share"], 0),
         "ge": {str(k): P(v, 0) for k, v in r["share_at_least"].items()},
         "elastic": K(r["elastic_km_per_10cm"]["0.5"]),
         "elastic_range": f"{min(r['elastic_km_per_10cm'].values()):,.0f}–{max(r['elastic_km_per_10cm'].values()):,.0f}",
         "mc_med": P(r["mc"]["median_share"], 0), "mc_lo": P(r["mc"]["p05_share"], 0), "mc_hi": P(r["mc"]["p95_share"], 0),
         "mc_med_km": K(r["mc"]["median_km"]),
         "sc_lo": P(min(g["pass"] for g in r["grid"] if g["wr"] == 0.8) / r["total_km"], 0),
         "sc_hi": P(max(g["pass"] for g in r["grid"] if g["wr"] == 0.8) / r["total_km"], 0),
         "wide_km": K(r["rule25"]["wide_km"]), "wide_share": P(r["rule25"]["wide_share_of_all"], 0),
         "rule_lt_wc": P(r["rule25"]["resid_lt_wc"], 0), "rule_lt_ada": P(r["rule25"]["resid_lt_ada"], 0),
         "rule_lt_wc_d0": P(r["rule25"]["resid_lt_wc_d0"], 0),
         "bays": K(r["bays"]["count"]), "bay_area": K(r["bays"]["area_m2"]),
         "clean": [[a, K(b), K(c)] for a, b, c in r["clean_steps"]],
         "robust": [[x["check"], P(x["pass"])] for x in r["robust"]],
         "robust_lo": P(min(x["pass"] for x in r["robust"]), 0), "robust_hi": P(max(x["pass"] for x in r["robust"]), 0),
         "year_cov": P(r["year_coverage"], 0)}
    base = r["robust"][0]["pass"]
    data_checks = [x for x in r["robust"][1:] if "ADA" not in x["check"] and "d = 0" not in x["check"]]
    std_checks = [x for x in r["robust"][1:] if x not in data_checks]
    dmax = max(abs(x["pass"] - base) for x in data_checks) * 100 if data_checks else 0
    smax = max(abs(x["pass"] - base) for x in std_checks) * 100 if std_checks else 0
    dtxt = "less than 1 percentage point" if dmax < 1 else f"at most {dmax:.0f} percentage points"
    n["robust_title"] = (f"Weighting and outlier choices move the pass share by {dtxt}; the wheelchair standard and furniture deduction move it by up to {smax:.0f}"
                         if smax > dmax else f"The pass share moves by at most {max(dmax, smax):.0f} points across all robustness checks")
    n["robust_data_txt"], n["robust_std_pp"] = dtxt, f"{smax:.0f}"
    n["short"] = P(s["wait"] + s["narrow"], 0)
    n["short_km"] = K(km["wait"] + km["narrow"])
    n["half_m"] = P(r.get("half_metre_share", 0), 0)
    n["at_25"] = P(r.get("at_25_share", 0), 0)
    ac = r.get("area_check")
    n["area_check"] = (f"For {P(ac['share'], 0)} of the {ac['n']:,} segments that also report an area, length × width matches the "
                       f"recorded area within 10%, which suggests the width column is the average paved width.") if ac else ""
    # grid table (appendix): wc 1.2, all d, selected wr
    n["grid"] = [[f"{g['wr']:.1f}", f"{g['d']:g}", P(g['pass'] / r['total_km'], 0), P(g['wait'] / r['total_km'], 0), P(g['narrow'] / r['total_km'], 0)]
                 for g in r["grid"] if g["wc"] == 1.2 and g["wr"] in (0.4, 0.6, 0.8, 1.0, 1.2)]
    n["grid_ada"] = [[f"{g['wr']:.1f}", f"{g['d']:g}", P(g['pass'] / r['total_km'], 0)]
                     for g in r["grid"] if g["wc"] == 0.915 and g["wr"] in (0.6, 0.8, 1.0) and g["d"] in (0, 0.5, 1.0)]
    # districts
    gus = sorted([d for d in r["districts"] if d["is_gu"] and d["n"] >= 30], key=lambda d: -d["pass_share"])
    fmt = lambda d: [GU_EN.get(d["name"], d["name"]), K(d["km"]), f"{d['median_width']:.1f}", P(d["pass_share"], 0),
                     (f"{P(d['ci'][0], 0)}–{P(d['ci'][1], 0)}" if "ci" in d else "")]
    n["gu_top"] = [fmt(d) for d in gus[:5]]
    n["gu_bottom"] = [fmt(d) for d in gus[-5:]]
    n["gu_count"] = len(gus)
    others = [d for d in r["districts"] if not d["is_gu"]]
    n["other_managers"] = ", ".join(f"{ {'서울시설공단': 'Seoul Facilities Corporation'}.get(d['name'], d['name'])} ({K(d['km'])} km)" for d in others[:4])
    dr = r.get("district_ratio")
    if dr:
        n["gu_hi"], n["gu_lo"] = GU_EN.get(dr["hi"], dr["hi"]), GU_EN.get(dr["lo"], dr["lo"])
        n["gu_hi_s"], n["gu_lo_s"] = P(dr["hi_share"], 0), P(dr["lo_share"], 0)
        n["gu_gap"] = f"{dr['gap_pp']:.0f}"
        n["gu_lo_short"], n["gu_hi_short"] = P(1 - dr["lo_share"], 0), P(1 - dr["hi_share"], 0)
        fold = dr["fold"]
        n["gu_title"] = (f"Passing room ranges from {n['gu_lo_s']} of sidewalk length in {n['gu_lo']} to {n['gu_hi_s']} in {n['gu_hi']}"
                         + (f", a {fold:.1f}-fold gap" if fold and fold >= 1.5 else ""))
    else:
        n["gu_title"] = "The source file does not separate districts reliably"
        n.update(gu_hi="—", gu_lo="—", gu_lo_short="—", gu_hi_short="—", gu_gap="—")
    # years
    ys = [y for y in r["years"] if "ci" in y]
    n["years"] = [[y["bin"], K(y["km"]), f"{y['median_width']:.1f}", P(y["pass_share"], 0), f"{P(y['ci'][0], 0)}–{P(y['ci'][1], 0)}"] for y in ys]
    if len(ys) >= 2:
        a, b = ys[0], ys[-1]
        if b["ci"][0] > a["ci"][1]:
            n["year_title"] = f"Sidewalks built {b['bin']} leave passing room more often than those built {a['bin']} ({P(b['pass_share'], 0)} vs {P(a['pass_share'], 0)})"
            n["year_dir"] = "newer"
        elif b["ci"][1] < a["ci"][0]:
            n["year_title"] = f"Sidewalks built {b['bin']} leave passing room less often than those built {a['bin']} ({P(b['pass_share'], 0)} vs {P(a['pass_share'], 0)})"
            n["year_dir"] = "older"
        else:
            n["year_title"] = f"Pass shares are similar for the newest and oldest segments: {P(b['pass_share'], 0)} ({b['bin']}) vs {P(a['pass_share'], 0)} ({a['bin']})"
            n["year_dir"] = "none"
    else:
        n["year_title"] = "Construction year is too sparse in the file to compare periods"
        n["year_dir"] = "na"
    # headline wording
    n["lead"] = "Only " if s["pass"] < 0.5 else ("About " if s["pass"] < 0.8 else "")
    json.dump(n, open(dst, "w"), ensure_ascii=False, indent=1)
    print(json.dumps({k: n[k] for k in ("total_km", "pass", "wait", "narrow", "elastic", "rule_lt_wc", "bays", "gu_title", "year_title")},
                     ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], "--fixture" in sys.argv)
