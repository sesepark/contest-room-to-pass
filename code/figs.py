"""Draw all paper figures as SVG from results.json.  usage: python3 -I figs.py <results.json> <outdir>"""
import json, os, sys

C = {"pass": "#1F30E0", "wait": "#A8A8A8", "narrow": "#FE7141", "ink": "#0A0A0A", "sub": "#6B6B6B", "rule": "#D6D6D6", "bg": "#F3F3F3"}
FONT = "Pretendard, Apple SD Gothic Neo, sans-serif"
GU_EN = {"종로구": "Jongno", "중구": "Jung", "용산구": "Yongsan", "성동구": "Seongdong", "광진구": "Gwangjin", "동대문구": "Dongdaemun",
         "중랑구": "Jungnang", "성북구": "Seongbuk", "강북구": "Gangbuk", "도봉구": "Dobong", "노원구": "Nowon", "은평구": "Eunpyeong",
         "서대문구": "Seodaemun", "마포구": "Mapo", "양천구": "Yangcheon", "강서구": "Gangseo", "구로구": "Guro", "금천구": "Geumcheon",
         "영등포구": "Yeongdeungpo", "동작구": "Dongjak", "관악구": "Gwanak", "서초구": "Seocho", "강남구": "Gangnam", "송파구": "Songpa", "강동구": "Gangdong"}
TILE = {"은평구": (2, 0), "강북구": (3, 0), "도봉구": (4, 0), "노원구": (5, 0),
        "서대문구": (2, 1), "종로구": (3, 1), "성북구": (4, 1), "중랑구": (5, 1),
        "강서구": (1, 2), "마포구": (2, 2), "중구": (3, 2), "동대문구": (4, 2),
        "양천구": (1, 3), "영등포구": (2, 3), "용산구": (3, 3), "성동구": (4, 3), "광진구": (5, 3), "강동구": (6, 3),
        "구로구": (1, 4), "동작구": (2, 4), "서초구": (3, 4), "강남구": (4, 4), "송파구": (5, 4),
        "금천구": (1, 5), "관악구": (2, 5)}


def svg(w, h, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'font-family="{FONT}" font-size="12" fill="{C["ink"]}">' + "".join(body) + "</svg>")


def t(x, y, s, size=12, anchor="start", fill=None, weight=400):
    s = str(s).replace("&", "&amp;").replace("<", "&lt;")
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{anchor}" font-weight="{weight}" fill="{fill or C["ink"]}">{s}</text>'


def rect(x, y, w, h, fill, extra=""):
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{max(w, 0):.1f}" height="{max(h, 0):.1f}" fill="{fill}" {extra}/>'


def line(x1, y1, x2, y2, stroke=None, width=1, dash=""):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{stroke or C["rule"]}" stroke-width="{width}"{d}/>'


def nice_ticks(vmax, n=5):
    import math
    raw = vmax / n
    mag = 10 ** math.floor(math.log10(raw)) if raw > 0 else 1
    step = next(m * mag for m in (1, 2, 2.5, 5, 10) if m * mag >= raw)
    return [step * k for k in range(0, int(vmax / step) + 1)]


def pct(x, nd=0):
    return f"{x * 100:.{nd}f}%"


def axes(x0, y0, w, h, xt, yt, xlab, ylab, fx, fy):
    b = [line(x0, y0 + h, x0 + w, y0 + h, C["sub"])]
    for v, lab in yt:
        y = fy(v)
        b += [line(x0, y, x0 + w, y, C["rule"], 0.5), t(x0 - 6, y + 4, lab, 10, "end", C["sub"])]
    for v, lab in xt:
        x = fx(v)
        b += [line(x, y0 + h, x, y0 + h + 4, C["sub"]), t(x, y0 + h + 16, lab, 10, "middle", C["sub"])]
    b += [t(x0 + w / 2, y0 + h + 34, xlab, 11, "middle", C["sub"]),
          f'<text transform="translate({x0 - 44},{y0 + h / 2}) rotate(-90)" font-size="11" text-anchor="middle" fill="{C["sub"]}">{ylab}</text>']
    return b


def fig1(r):
    W, H = 700, 150
    s, km = r["base_share"], r["base_km"]
    x0, bw, y = 10, 680, 46
    b, x = [], x0
    labels = {"pass": "Pass: side by side", "wait": "Wait: one must yield", "narrow": "Too narrow"}
    for c in ("pass", "wait", "narrow"):
        w = bw * s[c]
        b.append(rect(x, y, w, 44, C[c]))
        if w > 60:
            b.append(t(x + 8, y + 28, pct(s[c]), 18, "start", "#FFFFFF" if c != "wait" else C["ink"], 700))
        x += w
    b.append(t(x0, 30, f"Seoul sidewalk network, {r['total_km']:,.0f} km in {r['n']:,} recorded segments", 13, weight=600))
    ly = 116
    lx = x0
    for c in ("pass", "wait", "narrow"):
        b += [rect(lx, ly - 10, 12, 12, C[c]), t(lx + 18, ly, f"{labels[c]} ({km[c]:,.0f} km)", 11)]
        lx += 232
    b.append(t(x0, 142, f"80 cm robot, 1.2 m wheelchair path, {r['params']['d']:.1f} m deducted for poles, trees and street furniture",
               10, fill=C["sub"]))
    return svg(W, H, b)


def fig2(r):
    W, H = 700, 230
    b = []
    sc = 110  # px per metre
    x0, gy = 40, 170
    tot = 0.5 + 0.8 + 1.2
    b.append(rect(x0, gy, tot * sc, 10, "#CFCFCF"))
    b.append(rect(x0 + tot * sc, gy - 14, 8, 24, C["sub"]))  # kerb
    b.append(t(x0 + tot * sc + 14, gy + 8, "kerb / carriageway", 10, fill=C["sub"]))
    # obstacle zone
    b.append(rect(x0 + tot * sc - 0.5 * sc + 6, gy - 120, 0.5 * sc - 12, 120, C["bg"], f'stroke="{C["sub"]}" stroke-dasharray="3 3"'))
    b.append(t(x0 + tot * sc - 0.25 * sc, gy - 128, "d: furniture zone", 10, "middle", C["sub"]))
    # wheelchair
    b.append(rect(x0 + 6, gy - 95, 1.2 * sc - 12, 95, C["bg"], f'stroke="{C["ink"]}" rx="6"'))
    b.append(t(x0 + 0.6 * sc, gy - 102, "wheelchair path w_c = 1.2 m", 10, "middle"))
    # robot
    b.append(rect(x0 + 1.2 * sc + 6, gy - 60, 0.8 * sc - 12, 60, C["pass"], 'opacity="0.85" rx="6"'))
    b.append(t(x0 + 1.6 * sc, gy - 68, "robot w_r = 0.8 m", 10, "middle"))
    # dimension line
    y = gy + 34
    b += [line(x0, y, x0 + tot * sc, y, C["ink"]), line(x0, y - 5, x0, y + 5, C["ink"]), line(x0 + tot * sc, y - 5, x0 + tot * sc, y + 5, C["ink"]),
          t(x0 + tot * sc / 2, y + 16, "recorded sidewalk width W", 10, "middle")]
    # rules box
    rx = 400
    rules = [("pass", "Pass", "W − d ≥ w_r + w_c"), ("wait", "Wait", "max(w_r, w_c) ≤ W − d < w_r + w_c"),
             ("narrow", "Too narrow", "W − d < max(w_r, w_c)")]
    b.append(t(rx, 40, "Classification of each segment", 12, weight=600))
    for i, (c, name, rule) in enumerate(rules):
        yy = 72 + i * 40
        b += [rect(rx, yy - 14, 14, 18, C[c]), t(rx + 22, yy, name, 12, weight=600), t(rx + 110, yy, rule, 12)]
    b.append(t(rx, 196, "Baseline: w_r 0.8 m, w_c 1.2 m, d 0.5 m", 10, fill=C["sub"]))
    return svg(W, H, b)


def fig3(r):
    W, H = 700, 280
    x0, y0, w, h = 60, 20, 610, 200
    km = r["hist_km"]
    edges = r["hist_edges"]
    n = 24  # show 0..6 m, fold the rest into last bar
    vals = km[:n - 1] + [sum(km[n - 1:])]
    ymax = max(vals) * 1.15
    fx = lambda v: x0 + w * v / 6.0
    fy = lambda v: y0 + h - h * v / ymax
    yt = [(v, f"{v:,.0f}") for v in nice_ticks(ymax)]
    b = axes(x0, y0, w, h, [(m, f"{m:g} m" if m < 6 else "6+ m") for m in range(0, 7)], yt,
             "Recorded sidewalk width (0.25 m bins)", "Sidewalk length (km)", fx, fy)
    d = r["params"]["d"]
    for i, v in enumerate(vals):
        lo = edges[i]
        cls = "pass" if lo - d >= 2.0 - 1e-9 else ("wait" if lo - d >= 1.2 - 1e-9 else "narrow")
        b.append(rect(fx(lo) + 1, fy(v), w / 24 - 2, y0 + h - fy(v), C[cls]))
    for xv, lab in [(1.7, "1.7 m: wait starts"), (2.5, "2.5 m: pass starts; 1.2 m robots allowed")]:
        b += [line(fx(xv), y0, fx(xv), y0 + h, C["ink"], 1, "4 3"), t(fx(xv) + 4, y0 + 10, lab, 10)]
    return svg(W, H, b)


def fig4(r):
    W, H = 700, 290
    x0, y0, w, h = 70, 20, 430, 220
    grid = [g for g in r["grid"] if g["wc"] == 1.2]
    ymax = r["total_km"]
    fx = lambda v: x0 + w * (v - 0.4) / 0.8
    fy = lambda v: y0 + h - h * v / ymax
    yt = [(v, f"{v:,.0f}") for v in nice_ticks(ymax)]
    b = axes(x0, y0, w, h, [(v / 10, f"{v / 10:.1f}") for v in range(4, 13)], yt, "Robot width w_r (m)", "Pass-class length (km)", fx, fy)
    ds = [0.0, 0.25, 0.5, 0.75, 1.0]
    lines = {d: [(g["wr"], g["pass"]) for g in sorted((g for g in grid if g["d"] == d), key=lambda g: g["wr"])] for d in ds}
    band = [(fx(x), fy(y)) for x, y in lines[0.0]] + [(fx(x), fy(y)) for x, y in reversed(lines[1.0])]
    b.append('<polygon points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in band) + f'" fill="{C["pass"]}" opacity="0.12"/>')
    for d in ds:
        pts = " ".join(f"{fx(x):.1f},{fy(y):.1f}" for x, y in lines[d])
        sw, op = (2.5, 1) if d == 0.5 else (1, 0.55)
        b.append(f'<polyline points="{pts}" fill="none" stroke="{C["pass"]}" stroke-width="{sw}" opacity="{op}"/>')
        if d in (0.0, 1.0):
            x, y = lines[d][0]
            b.append(t(fx(x) + 6, fy(y) + (-6 if d == 0 else 14), f"d = {d:g} m", 10, fill=C["sub"]))
    base = next(g for g in grid if g["d"] == 0.5 and g["wr"] == 0.8)
    b += [f'<circle cx="{fx(0.8):.1f}" cy="{fy(base["pass"]):.1f}" r="4" fill="{C["ink"]}"/>',
          t(fx(0.8) + 8, fy(base["pass"]) - 8, f"baseline {base['pass']:,.0f} km", 10, weight=600)]
    e = r["elastic_km_per_10cm"]["0.5"]
    mc = r["mc"]
    tx = 560
    b += [t(tx, 50, "Each 10 cm narrower", 12, weight=600), t(tx, 66, "robot adds about", 12, weight=600),
          t(tx, 96, f"{e:,.0f} km", 26, fill=C["pass"], weight=700), t(tx, 114, "of pass-class sidewalk", 11),
          t(tx, 146, "Simulated 80 cm robot", 10, fill=C["sub"]), t(tx, 160, "d ~ U(0, 1 m)", 10, fill=C["sub"]),
          t(tx, 174, "w_c = 0.915 or 1.2 m", 10, fill=C["sub"]),
          t(tx, 194, f"median {pct(mc['median_share'])}", 11, weight=600),
          t(tx, 209, f"middle 90%: {pct(mc['p05_share'])}–{pct(mc['p95_share'])}", 11),
          t(tx, 223, "(assumed scenarios)", 10, fill=C["sub"])]
    return svg(W, H, b)


def fig5(r):
    W, H = 700, 270
    x0, y0, w, h = 60, 20, 610, 190
    rh = r["rule25"]["resid_hist"]
    ymax = max(rh) * 1.2 or 1
    fx = lambda v: x0 + w * v / 4.0
    fy = lambda v: y0 + h - h * v / ymax
    yt = [(v, f"{v:,.0f}") for v in nice_ticks(ymax)]
    b = axes(x0, y0, w, h, [(v, f"{v:g}" if v < 4 else "4+") for v in range(0, 5)], yt,
             "Width left beside a 1.2 m robot, W − d − 1.2 (m), on sidewalks ≥ 2.5 m", "Sidewalk length (km)", fx, fy)
    for i, v in enumerate(rh):
        lo = i * 0.25
        col = C["narrow"] if lo < 0.915 - 1e-9 else (C["wait"] if lo < 1.2 - 1e-9 else C["pass"])
        b.append(rect(fx(lo) + 1, fy(v), w / 16 - 2, y0 + h - fy(v), col))
    for xv, lab in [(0.915, "0.915 m (US ADA minimum)"), (1.2, "1.2 m (Korean access route)")]:
        b += [line(fx(xv), y0, fx(xv), y0 + h, C["ink"], 1, "4 3"), t(fx(xv) + 4, y0 + (10 if xv > 1 else 24), lab, 10)]
    return svg(W, H, b)


def fig6(r):
    W, H = 700, 450
    ds = {d["name"]: d for d in r["districts"] if d["name"] in TILE}
    vals = [d["pass_share"] for d in ds.values()] or [0, 1]
    lo, hi = min(vals), max(vals)
    s, ox, oy = 76, 20, 16
    b = []

    def shade(v):
        k = 0 if hi == lo else (v - lo) / (hi - lo)
        a = [0xE6, 0xE9, 0xFC]
        z = [0x1F, 0x30, 0xE0]
        return "#" + "".join(f"{int(a[i] + (z[i] - a[i]) * k):02X}" for i in range(3)), k
    for name, (cx, cy) in TILE.items():
        x, y = ox + cx * s, oy + cy * s * 0.68 * 1.4
        d = ds.get(name)
        if d:
            fill, k = shade(d["pass_share"])
            txt = "#FFFFFF" if k > 0.55 else C["ink"]
            b += [rect(x, y, s - 4, 70, fill, 'rx="4"'), t(x + 6, y + 20, GU_EN[name], 11 if len(GU_EN[name]) < 9 else 9, fill=txt, weight=600),
                  t(x + 6, y + 50, pct(d["pass_share"]), 18, fill=txt, weight=700)]
        else:
            b += [rect(x, y, s - 4, 70, C["bg"], 'rx="4"'), t(x + 6, y + 20, GU_EN[name], 11, fill=C["sub"]), t(x + 6, y + 50, "n/a", 12, fill=C["sub"])]
    lx = 580
    b += [t(lx, 40, "Pass-class share", 12, weight=600), t(lx, 56, "of district sidewalk length", 10, fill=C["sub"])]
    for i in range(6):
        v = lo + (hi - lo) * i / 5
        b += [rect(lx, 70 + i * 22, 18, 18, shade(v)[0]), t(lx + 26, 84 + i * 22, pct(v), 10)]
    b.append(t(lx, 220, "Tile positions are schematic,", 10, fill=C["sub"]))
    b.append(t(lx, 234, "not to scale.", 10, fill=C["sub"]))
    return svg(W, H, b)


def fig7(r):
    W, H = 700, 250
    ys = [y for y in r["years"] if "ci" in y]
    x0, y0, w, h = 70, 20, 600, 170
    if not ys:
        return svg(W, 60, [t(20, 30, "Construction year not available in the source file.", 12, fill=C["sub"])])
    ymax = max(y["ci"][1] for y in ys) * 1.15
    n = len(ys)
    fx = lambda i: x0 + w * (i + 0.5) / n
    fy = lambda v: y0 + h - h * v / ymax
    yt = [(ymax * k / 4, pct(ymax * k / 4)) for k in range(5)]
    b = axes(x0, y0, w, h, [(i, ys[i]["bin"]) for i in range(n)], yt, "Construction year of the segment", "Pass-class share", fx, fy)
    for i, y in enumerate(ys):
        b += [line(fx(i), fy(y["ci"][0]), fx(i), fy(y["ci"][1]), C["pass"], 2),
              f'<circle cx="{fx(i):.1f}" cy="{fy(y["pass_share"]):.1f}" r="5" fill="{C["pass"]}"/>',
              t(fx(i) + 9, fy(y["pass_share"]) - 4, pct(y["pass_share"]), 12, weight=700),
              t(fx(i) + 9, fy(y["pass_share"]) + 10, f"median {y['median_width']:.1f} m", 9, fill=C["sub"])]
    return svg(W, H, b)


def main(src, outdir):
    r = json.load(open(src))
    os.makedirs(outdir, exist_ok=True)
    for i, f in enumerate([fig1, fig2, fig3, fig4, fig5, fig6, fig7], 1):
        open(os.path.join(outdir, f"fig{i}.svg"), "w").write(f(r))
    print("figures written to", outdir)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
