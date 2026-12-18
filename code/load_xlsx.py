"""Read Seoul 'sidewalk statistics' XLSX with the standard library only.

usage: python3 -I load_xlsx.py <file.xlsx> <out_segments.json>
Finds the sheet whose header row contains both a length (연장) and a width (폭)
column, maps columns by keyword, and writes one record per row.
"""
import json, re, sys, zipfile
import xml.etree.ElementTree as ET

NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main",
      "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships"}
REL = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"


def col_index(ref):
    letters = re.match(r"[A-Z]+", ref).group(0)
    n = 0
    for ch in letters:
        n = n * 26 + ord(ch) - 64
    return n - 1


def read_sheets(path):
    z = zipfile.ZipFile(path)
    shared = []
    if "xl/sharedStrings.xml" in z.namelist():
        root = ET.fromstring(z.read("xl/sharedStrings.xml"))
        for si in root.findall("m:si", NS):
            shared.append("".join(t.text or "" for t in si.iter("{%s}t" % NS["m"])))
    wb = ET.fromstring(z.read("xl/workbook.xml"))
    rels = ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))
    target = {r.get("Id"): r.get("Target") for r in rels}
    out = []
    for s in wb.find("m:sheets", NS):
        t = target[s.get(REL)].lstrip("/")
        t = t if t.startswith("xl/") else "xl/" + t
        root = ET.fromstring(z.read(t))
        rows = []
        for row in root.iter("{%s}row" % NS["m"]):
            vals = {}
            for c in row.findall("m:c", NS):
                v = c.find("m:v", NS)
                typ = c.get("t")
                if typ == "inlineStr":
                    txt = "".join(x.text or "" for x in c.iter("{%s}t" % NS["m"]))
                elif v is None:
                    continue
                elif typ == "s":
                    txt = shared[int(v.text)]
                else:
                    txt = v.text
                vals[col_index(c.get("r"))] = txt
            if vals:
                rows.append([vals.get(i, "") for i in range(max(vals) + 1)])
        out.append((s.get("name"), rows))
    return out


KEYS = {  # field -> keywords (first match wins, order matters)
    "width": ["보도폭", "유효폭", "폭(m)", "폭"],
    "length": ["연장", "길이"],
    "area": ["면적"],
    "manager": ["관리기관", "자치구", "관리청", "기관"],
    "route_no": ["노선번호", "노선 번호"],
    "route": ["노선명", "도로명", "노선"],
    "side": ["방향", "구분(좌/우)", "좌우"],
    "section": ["구간", "기점", "시점"],
    "block": ["블록", "포장"],
    "permeable": ["투수"],
    "year": ["시공", "년도", "연도"],
}


def map_header(cells):
    names = [re.sub(r"\s+", "", str(c)) for c in cells]
    found = {}
    for field, kws in KEYS.items():
        for kw in kws:
            hit = [i for i, n in enumerate(names) if kw in n and i not in found.values()]
            if field == "width":
                hit = [i for i in hit if "면적" not in names[i] and "차도" not in names[i]]
            if hit:
                found[field] = hit[0]
                break
    return found


def num(x):
    try:
        return float(str(x).replace(",", "").strip())
    except ValueError:
        return None


def main(path, out):
    best = None
    for name, rows in read_sheets(path):
        for hi, row in enumerate(rows[:15]):
            m = map_header(row)
            # merged two-row headers: join with next row
            if hi + 1 < len(rows) and not ("width" in m and "length" in m):
                joined = [f"{a}{b}" for a, b in zip(row + [""] * 50, rows[hi + 1] + [""] * 50)]
                m2 = map_header(joined)
                if "width" in m2 and "length" in m2:
                    m, hi = m2, hi + 1
            if "width" in m and "length" in m:
                body = rows[hi + 1:]
                if best is None or len(body) > len(best[2]):
                    best = (name, rows[hi] if hi < len(rows) else row, body, m)
                break
    if best is None:
        sys.exit("no sheet with width+length header found")
    name, header, body, m = best
    recs = []
    for r in body:
        g = lambda f: (r[m[f]] if f in m and m[f] < len(r) else "")
        rec = {f: g(f) for f in m}
        rec["width"], rec["length"] = num(rec["width"]), num(rec["length"])
        if "area" in rec:
            rec["area"] = num(rec["area"])
        if "year" in rec:
            y = re.search(r"(19|20)\d\d", str(rec["year"]))
            yv = num(rec["year"])
            rec["year"] = int(y.group(0)) if y else (int(yv) if yv and 1900 < yv < 2100 else None)
        recs.append(rec)
    meta = {"file": path.split("/")[-1], "sheet": name, "header": header,
            "columns": {f: header[i] if i < len(header) else "" for f, i in m.items()},
            "rows": len(recs)}
    json.dump({"meta": meta, "rows": recs}, open(out, "w"), ensure_ascii=False)
    print(json.dumps(meta, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
