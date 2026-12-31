"""
Strictly validate reviewer and rater .xlsx files against evaluation/e2_pairs.json.
Never edits, fills, or guesses any rating or comment.
"""

from __future__ import annotations

import json
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SHEETS_DIR = ROOT / "paper_evidence" / "sheets"
NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}


def read_xlsx_sheets(path: Path) -> dict[str, list[dict[str, str]]]:
    with zipfile.ZipFile(path) as z:
        shared: list[str] = []
        if "xl/sharedStrings.xml" in z.namelist():
            sst = ET.fromstring(z.read("xl/sharedStrings.xml"))
            for si in sst.findall("m:si", NS):
                shared.append("".join(t.text or "" for t in si.findall(".//m:t", NS)))
        wb = ET.fromstring(z.read("xl/workbook.xml"))
        rels = ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))
        rid_to_target = {el.attrib["Id"]: el.attrib["Target"] for el in rels}
        out: dict[str, list[dict[str, str]]] = {}
        for sh in wb.findall(".//m:sheet", NS):
            name = sh.attrib["name"]
            rid = sh.attrib["{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"]
            raw_target = rid_to_target[rid].lstrip("/")
            target = raw_target if raw_target.startswith("xl/") else f"xl/{raw_target}"
            root = ET.fromstring(z.read(target))
            rows: list[dict[str, str]] = []
            for row in root.findall(".//m:sheetData/m:row", NS):
                vals: dict[str, str] = {}
                for c in row.findall("m:c", NS):
                    ref = c.attrib["r"]
                    col = "".join(ch for ch in ref if ch.isalpha())
                    t = c.attrib.get("t")
                    v_el = c.find("m:v", NS)
                    is_el = c.find("m:is", NS)
                    if t == "s" and v_el is not None and v_el.text is not None:
                        val = shared[int(v_el.text)]
                    elif t == "inlineStr" and is_el is not None:
                        val = "".join(x.text or "" for x in is_el.findall(".//m:t", NS))
                    elif v_el is not None and v_el.text is not None:
                        val = v_el.text
                    else:
                        val = ""
                    vals[col] = val
                rows.append(vals)
            out[name] = rows
        return out


def main():
    pairs = {p["pair_id"]: p for p in json.loads((ROOT / "evaluation" / "e2_pairs.json").read_text(encoding="utf-8"))}
    print(f"Canonical e2_pairs.json: {len(pairs)} pairs")
    print(f"Canonical P01 JD[:80]: {pairs['P01']['job_description'][:80]!r}")

    targets = ["reviewer (1).xlsx", "rater_1 (1).xlsx", "rater_2 (1).xlsx", "rater_3 (1).xlsx"]
    any_error = False

    for fn in targets:
        p = SHEETS_DIR / fn
        if not p.exists():
            print(f"\nMISSING: {fn}")
            any_error = True
            continue
        sheets = read_xlsx_sheets(p)
        print(f"\n=== {fn} ===")
        print(f"Sheets: {list(sheets.keys())}")
        sheet_names = list(sheets.keys())
        inst_rows = sheets[sheet_names[0]] if len(sheet_names) > 1 else []
        data_rows_all = sheets[sheet_names[1]] if len(sheet_names) > 1 else sheets[sheet_names[0]]

        if inst_rows:
            print("Instructions metadata:")
            for r in inst_rows:
                line = " | ".join(v.strip() for v in r.values() if v.strip())
                if any(k in line.lower() for k in ("rater", "role", "date", "reviewer", "name", "experience")):
                    print(f"  {line}")

        header = data_rows_all[0] if data_rows_all else {}
        print(f"Header: {header}")
        data_rows = [
            r for r in data_rows_all[1:]
            if r.get("A", "").strip() and r.get("A", "").strip().upper() != "EXAMPLE"
        ]
        ids = [r.get("A", "").strip() for r in data_rows]
        missing = sorted(set(pairs) - set(ids))
        extra = sorted(set(ids) - set(pairs))
        dups = sorted({i for i in ids if ids.count(i) > 1})

        # Support both 6-col layout (A=ID, B=Title, C=JD, D=Resume, E=Value, F=Note)
        # and 5-col layout (A=ID, B=JD, C=Resume, D=Value, E=Note)
        has_title_col = "title" in (header.get("B", "") or "").lower()
        c_jd, c_res, c_val, c_note = ("C", "D", "E", "F") if has_title_col else ("B", "C", "D", "E")

        jd_diffs: list[str] = []
        res_diffs: list[str] = []
        for r in data_rows:
            pid = r.get("A", "").strip()
            if pid in pairs:
                jd_xl = (r.get(c_jd, "") or "").strip()
                rs_xl = (r.get(c_res, "") or "").strip()
                if jd_xl != pairs[pid]["job_description"].strip():
                    jd_diffs.append(pid)
                if rs_xl != pairs[pid]["resume_text"].strip():
                    res_diffs.append(pid)

        print(f"Rows={len(data_rows)}, Unique={len(set(ids))}, Dups={dups}, Missing={missing}, Extra={extra}")
        print(f"JD verbatim diffs ({len(jd_diffs)}): {jd_diffs[:10]}")
        print(f"Resume verbatim diffs ({len(res_diffs)}): {res_diffs[:10]}")
        if missing or extra or dups or jd_diffs or res_diffs:
            any_error = True

        if "reviewer" in fn.lower():
            vals = [r.get(c_val, "").strip() for r in data_rows]
            yes_n = sum(1 for v in vals if v.lower() == "yes")
            nos = [(r.get("A", "").strip(), r.get(c_note, "").strip()) for r in data_rows if r.get(c_val, "").strip().lower() == "no"]
            blanks = sum(1 for v in vals if not v)
            print(f"Reviewer: Yes={yes_n}, No={len(nos)}, Blanks={blanks}")
            if blanks > 0:
                any_error = True
            for pid, note in nos:
                print(f"  NO {pid}: {note}")
        else:
            vals = [r.get(c_val, "").strip() for r in data_rows]
            blanks = [r.get("A", "").strip() for r in data_rows if not r.get(c_val, "").strip()]
            bad = [(r.get("A", "").strip(), r.get(c_val, "").strip()) for r in data_rows if r.get(c_val, "").strip() and r.get(c_val, "").strip() not in {"1", "2", "3", "4", "5"}]
            dist = {k: sum(1 for v in vals if v == k) for k in ("1", "2", "3", "4", "5")}
            print(f"Ratings filled={len(vals)-len(blanks)}, Blanks={len(blanks)} {blanks[:5]}, Bad={bad}, Dist={dist}")
            if blanks or bad:
                any_error = True

        if data_rows:
            print(f"First row {data_rows[0].get('A','')} JD[:80]: {data_rows[0].get(c_jd,'')[:80]!r}")

    print(f"\nOVERALL_VALID: {not any_error}")
    sys.exit(0 if not any_error else 2)


if __name__ == "__main__":
    main()
