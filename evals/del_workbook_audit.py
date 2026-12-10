"""Mechanical audit of the SR25 unrounded DEL workbook; implements the claims frozen in
runs/sr25-del-audit1/spec.json (c1 pattern flags, c2 cached errors, c3 recalc drift, c4 year-reference
mismatches, c5 planted defects). This file only implements the frozen text.

Usage: python3 -I evals/del_workbook_audit.py runs/<id> <xlsx-file-name-in-inputs>

Writes runs/<id>/outputs/results.json (only the preregistered claim ids), outputs/audit_report.json and
outputs/audit_log.txt. It never reads the author's budget file and never approves anything.
"""
import json
import random
import re
import subprocess
import sys
import tempfile
from collections import Counter, defaultdict
from pathlib import Path

from openpyxl import load_workbook
from openpyxl.formula import Tokenizer
from openpyxl.formula.translate import Translator
from openpyxl.utils import column_index_from_string, get_column_letter
from openpyxl.utils.cell import coordinate_from_string
from openpyxl.worksheet.formula import ArrayFormula

TABLES = ["Table 5.1 TDEL", "Table 5.3 RDELex", "Table 5.4 CDEL"]
DEFL = "GDP deflators"
ERR_CODES = {"#REF!", "#DIV/0!", "#VALUE!", "#NAME?", "#N/A", "#NUM!", "#NULL!"}
SEED = 20261202
LO_PROFILE = "file:///tmp/lo_profile_del_audit"
GROWTH = re.compile(r"\^\s*\(\s*1\s*/\s*(\d+)\s*\)")
YEAR = re.compile(r"(\d{2,4})-(\d{2})")


def formula_text(v):
    """Formula string for a formula cell, else None."""
    if isinstance(v, str) and v.startswith("="):
        return v
    if isinstance(v, ArrayFormula):
        t = v.text or ""
        return t if t.startswith("=") else "=" + t
    return None


def formula_cells(wb, tables=None):
    """{(sheet, coord): formula_text} for the table sheets."""
    out = {}
    for name in (tables or TABLES):
        if name not in wb.sheetnames:
            continue
        for row in wb[name].iter_rows():
            for c in row:
                t = formula_text(c.value)
                if t is not None:
                    out[(name, c.coordinate)] = t
    return out


# ---------- c1: pattern flags ----------
def pattern_flags(cells):
    groups = defaultdict(list)
    for (sh, coord), t in cells.items():
        col, row = coordinate_from_string(coord)
        groups[(sh, col)].append((row, coord, t))
    flags = []
    for (sh, col), items in groups.items():
        if len(items) < 4:
            continue
        items.sort()
        first_coord = items[0][1]
        pats = []
        for row, coord, t in items:
            try:
                pats.append(Translator(t, origin=coord).translate_formula(first_coord))
            except Exception:  # untranslatable formula counts as its own pattern
                pats.append("UNTRANSLATABLE:" + t)
        mode, n = Counter(pats).most_common(1)[0]
        if n / len(items) < 0.6:
            continue
        for (row, coord, t), p in zip(items, pats):
            if p != mode:
                flags.append((sh, coord))
    return sorted(flags)


# ---------- c2: cached errors ----------
def cached_errors(cells, wbv):
    out = []
    for (sh, coord) in cells:
        v = wbv[sh][coord].value
        if isinstance(v, str) and v in ERR_CODES:
            out.append((sh, coord))
    return sorted(out)


# ---------- c3: recalculation drift ----------
def drift_cells(cached, recalced):
    """cached/recalced: {key: value}. Returns (drifting keys, number of keys with no recalculated value)."""
    bad, missing = [], 0
    for k, a in cached.items():
        b = recalced.get(k)
        if b is None and a is not None:
            missing += 1
            bad.append(k)
            continue
        if isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool):
            if abs(a - b) > 1e-9 * max(1.0, abs(a)):
                bad.append(k)
        elif a != b:
            bad.append(k)
    return sorted(bad), missing


def lo_recalc(src: Path, outdir: Path) -> Path:
    outdir.mkdir(parents=True, exist_ok=True)
    cmd = ["soffice", "--headless", "--norestore", f"-env:UserInstallation={LO_PROFILE}",
           "--convert-to", "xlsx:Calc MS Excel 2007 XML", "--outdir", str(outdir), str(src)]
    subprocess.run(cmd, check=True, timeout=240, capture_output=True)
    return outdir / src.name


# ---------- c4: year-reference mismatches ----------
def year_of(text):
    m = YEAR.search(str(text)) if text is not None else None
    if not m:
        return None
    y = int(m.group(1))
    return y + 2000 if y < 100 else y


def years_in(text):
    out = []
    for a, _ in YEAR.findall(str(text)) if text is not None else []:
        y = int(a)
        out.append(y + 2000 if y < 100 else y)
    return out


def operand_ranges(text):
    tok = Tokenizer(text)
    return [t.value for t in tok.items if t.type == "OPERAND" and t.subtype == "RANGE"]


def _col_of(ref):
    m = re.search(r"\$?([A-Z]{1,3})\$?\d+", ref.split("!")[-1])
    return column_index_from_string(m.group(1)) if m else None


def growth_mismatch(sheet, coord, text, header):
    """header(sheet, col_index, row) -> header cell value. Returns None if consistent, else a reason string.
    Returns the string 'NOT_GROWTH' if the formula is not a growth formula."""
    g = GROWTH.search(text)
    if not g:
        return "NOT_GROWTH"
    n = int(g.group(1))
    refs = operand_ranges(text)
    if len(refs) != 6:
        return f"unparseable: {len(refs)} operand ranges"
    years = []
    for i, r in enumerate(refs):
        c = _col_of(r)
        if c is None:
            return f"unparseable ref {r}"
        if r.replace("'", "").startswith(DEFL + "!"):
            years.append(year_of(header(DEFL, c, 3)))
        else:
            years.append(year_of(header(sheet, c, 4)))
    num, den = years[0:3], years[3:6]
    if None in years:
        return f"missing header year {years}"
    if len(set(num)) != 1:
        return f"numerator years differ {num}"
    if len(set(den)) != 1:
        return f"denominator years differ {den}"
    if n != num[0] - den[0]:
        return f"exponent {n} != {num[0]} - {den[0]}"
    col, _ = coordinate_from_string(coord)
    own = years_in(header(sheet, column_index_from_string(col), 4))
    if len(own) < 2 or own[0] != den[0] or own[-1] != num[0]:
        return f"own column header years {own} vs formula {den[0]}..{num[0]}"
    return None


def make_header(wb):
    def header(sheet, col, row):
        return wb[sheet].cell(row=row, column=col).value
    return header


def c4_mismatches(cells, header):
    out = []
    for (sh, coord), t in sorted(cells.items()):
        r = growth_mismatch(sh, coord, t, header)
        if r is not None and r != "NOT_GROWTH":
            out.append((sh, coord, r))
    return out


# ---------- c5: planted defects ----------
def shift_row_down(coord, text):
    col, row = coordinate_from_string(coord)
    return Translator(text, origin=coord).translate_formula(f"{col}{row + 1}")


def left_neighbour_deflator(text):
    def rep(m):
        letter = m.group(2)
        if len(letter) != 1 or letter == "A":
            return m.group(0)
        return m.group(1) + chr(ord(letter) - 1)
    return re.sub(r"('GDP deflators'!\$?)([A-Z]+)", rep, text, count=1)


def planted_check(cells, wbv, header, seed=SEED, log=print):
    eligible = sorted(k for k, t in cells.items() if GROWTH.search(t))
    rnd = random.Random(seed)
    results = []
    for cls in ("pattern", "error", "reference"):
        pick = rnd.sample(eligible, min(4, len(eligible)))
        if len(pick) < 4:
            log(f"SHORTFALL: class {cls} has only {len(pick)} eligible cells")
        for key in pick:
            sh, coord = key
            caught = False
            if cls == "pattern":
                mod = dict(cells)
                mod[key] = shift_row_down(coord, cells[key])
                caught = key in set(pattern_flags(mod))
            elif cls == "error":
                v = wbv[sh][coord].value
                wbv[sh][coord].value = "#REF!"
                try:
                    caught = key in set(cached_errors(cells, wbv))
                finally:
                    wbv[sh][coord].value = v
            else:
                new = left_neighbour_deflator(cells[key])
                r = growth_mismatch(sh, coord, new, header)
                caught = (new != cells[key]) and r not in (None, "NOT_GROWTH")
            results.append({"class": cls, "cell": f"{sh}!{coord}", "caught": caught})
            log(f"planted {cls} at {sh}!{coord}: {'caught' if caught else 'MISSED'}")
    return results


# ---------- main ----------
def main(run_dir: Path, fname: str):
    out = run_dir / "outputs"
    out.mkdir(exist_ok=True)
    lines = []

    def log(s):
        print(s)
        lines.append(str(s))

    src = run_dir / "inputs" / fname
    wb = load_workbook(src)
    wbv = load_workbook(src, data_only=True)
    cells = formula_cells(wb)
    per_sheet = Counter(sh for sh, _ in cells)
    log(f"formula cells per sheet: {dict(per_sheet)}; total {len(cells)}")
    header = make_header(wb)

    flags = pattern_flags(cells)
    errs = cached_errors(cells, wbv)
    mism = c4_mismatches(cells, header)
    n_growth = sum(1 for t in cells.values() if GROWTH.search(t))
    log(f"growth formulas: {n_growth}")
    log(f"c1 flags: {flags}")
    log(f"c2 cached errors: {errs}")
    log(f"c4 mismatches: {mism}")

    # c3
    c3 = None
    k1 = False
    drift, missing = [], 0
    try:
        with tempfile.TemporaryDirectory() as d:
            rc = lo_recalc(src, Path(d) / "lo")
            wbr = load_workbook(rc, data_only=True)
            cached = {k: wbv[k[0]][k[1]].value for k in cells}
            recal = {k: (wbr[k[0]][k[1]].value if k[0] in wbr.sheetnames else None) for k in cells}
        drift, missing = drift_cells(cached, recal)
        if len(cells) == 0 or missing / len(cells) > 0.05:
            k1 = True
            log(f"K1: {missing} of {len(cells)} formula cells without recalculated value")
        else:
            c3 = len(drift)
    except Exception as e:  # noqa: BLE001
        k1 = True
        log(f"K1: LibreOffice recalculation failed: {e!r}")
    log(f"c3 drift cells: {drift[:30]} (n={len(drift)}), missing={missing}")

    planted = planted_check(cells, wbv, header, log=log)
    caught = sum(1 for p in planted if p["caught"])
    log(f"c5 planted caught: {caught} of {len(planted)}")

    results = {"c1_pattern_flags": len(flags), "c2_cached_errors": len(errs),
               "c4_year_reference_mismatches": len(mism), "c5_planted_caught": caught}
    if c3 is not None:
        results["c3_recalc_drift_cells"] = c3
    (out / "results.json").write_text(json.dumps(results, indent=2))
    (out / "audit_report.json").write_text(json.dumps({
        "formula_cells_per_sheet": dict(per_sheet), "growth_formulas": n_growth,
        "c1_flags": [f"{a}!{b}" for a, b in flags], "c2_errors": [f"{a}!{b}" for a, b in errs],
        "c3_drift": [f"{a}!{b}" for a, b in drift], "c3_missing": missing, "K1": k1,
        "c4_mismatches": [f"{a}!{b}: {r}" for a, b, r in mism], "planted": planted}, indent=2))
    (out / "audit_log.txt").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(Path(sys.argv[1]), sys.argv[2])
