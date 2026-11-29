"""Mechanical audit of a spreadsheet model: implements rules A1, A3, A4 and the planted-defect check
of run gw-tbhcm-audit1 (rules are frozen in runs/gw-tbhcm-audit1/spec.json; this file only implements them).

Usage: python3 -I evals/xlsx_audit.py runs/<id> <xlsx-file-name-in-inputs> [Sheet!Cell headline] [--exempt-factor]

Writes runs/<id>/outputs/results.json (only the preregistered claim ids) and outputs/audit_report.json
(details). It never reads the author's budget file and never approves anything.

Readings of the frozen text that had to be chosen (recorded, not hidden):
- A4 (i): percent-formatted constant is a violation if abs(value) > 1.0, or if value < 0 and its row label
  contains cost/coverage/probability/proportion/share. A4 (ii): constant with label containing cost/price is
  a violation if negative (any number format).
- Materiality baseline for A1: H after recalculating the UNMODIFIED workbook through the same path
  (openpyxl save + LibreOffice), so engine differences cancel.
- c4 = the larger of the drift of (a) the original file recalculated directly in LibreOffice and (b) the file
  after an openpyxl round trip and LibreOffice recalculation (the path every edit takes).
"""
import json
import random
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from openpyxl import load_workbook
from openpyxl.formula import Tokenizer
from openpyxl.formula.translate import Translator
from openpyxl.utils import get_column_letter, range_boundaries

HEADLINE = ("Simple CEA", "C28")
REL_DEST = "AAA5000"
PCT_LABELS = re.compile(r"cost|coverage|probability|proportion|share", re.I)
COST_LABELS = re.compile(r"cost|price", re.I)
DYNAMIC = re.compile(r"\b(INDIRECT|OFFSET)\s*\(", re.I)
MATERIAL = 0.01
ERR_CODES = {"#REF!", "#DIV/0!", "#VALUE!", "#NAME?", "#N/A", "#NUM!", "#NULL!"}
LO_PROFILE = "file:///tmp/lo_profile_audit"
EXEMPT_FACTOR = False  # set by --exempt-factor: labels with factor/adjustment are not range-checked as percents
FACTOR_LABELS = re.compile(r"factor|adjustment|multiplier", re.I)


def is_formula(v):
    return isinstance(v, str) and v.startswith("=")


def is_num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


# ---------- dependency chain ----------
def _resolve_range(wb, cur_sheet, token):
    """Return (sheet, min_col, min_row, max_col, max_row) or None."""
    val = token
    if "!" in val:
        sh, rng = val.rsplit("!", 1)
        sh = sh.strip("'").replace("''", "'")
    else:
        sh, rng = cur_sheet, val
    rng = rng.replace("$", "")
    if sh not in wb.sheetnames:
        return None
    ws = wb[sh]
    try:
        c1, r1, c2, r2 = range_boundaries(rng)
    except Exception:
        return None
    c1 = c1 or 1
    c2 = c2 or ws.max_column
    r1 = r1 or 1
    r2 = r2 or ws.max_row
    return sh, c1, r1, c2, r2


def refs_of(wb, sheet, formula):
    """Ranges referenced by a formula, number of unresolved references, dynamic flag."""
    out, unresolved = [], 0
    try:
        toks = Tokenizer(formula).items
    except Exception:
        return out, 1, bool(DYNAMIC.search(formula))
    for t in toks:
        if t.type == "OPERAND" and t.subtype == "RANGE":
            r = _resolve_range(wb, sheet, t.value)
            if r is None:
                dn = wb.defined_names.get(t.value) if hasattr(wb.defined_names, "get") else None
                if dn is not None and dn.attr_text:
                    r = _resolve_range(wb, sheet, dn.attr_text)
            if r is None:
                unresolved += 1
            else:
                out.append(r)
    return out, unresolved, bool(DYNAMIC.search(formula))


def build_chain(wb, headline=None):
    headline = headline or HEADLINE
    """All non-empty cells the headline depends on, as {(sheet,row,col)}. Also counts caveats."""
    hs, hc = headline
    start = (hs, wb[hs][hc].row, wb[hs][hc].column)
    chain, queue = {start}, [start]
    unresolved = dynamic = 0
    nonempty = {s: [(rr, cc) for (rr, cc), t in wb[s]._cells.items() if t.value is not None] for s in wb.sheetnames}
    while queue:
        sh, r, c = queue.pop()
        cell = wb[sh]._cells.get((r, c))
        if cell is None or not is_formula(cell.value):
            continue
        rngs, un, dyn = refs_of(wb, sh, cell.value)
        unresolved += un
        dynamic += 1 if dyn else 0
        for (rs, c1, r1, c2, r2) in rngs:
            for (rr, cc) in nonempty[rs]:
                if r1 <= rr <= r2 and c1 <= cc <= c2 and (rs, rr, cc) not in chain:
                    chain.add((rs, rr, cc))
                    queue.append((rs, rr, cc))
    return chain, unresolved, dynamic


# ---------- rules ----------
def rel_form(cell):
    try:
        return Translator(cell.value, origin=cell.coordinate).translate_formula(REL_DEST)
    except Exception:
        return None


def row_label(ws, row, col):
    for c in range(col - 1, 0, -1):
        cell = ws._cells.get((row, c))
        if cell is not None and isinstance(cell.value, str) and not is_formula(cell.value) and cell.value.strip():
            return cell.value
    return ""


def rule_a1(wb, chain):
    """Pattern breaks among formula cells of the chain (both directions)."""
    rels = {}
    for (sh, r, c) in chain:
        cell = wb[sh]._cells.get((r, c))
        if cell is not None and is_formula(cell.value):
            rels[(sh, r, c)] = rel_form(cell)
    flags = []
    for (sh, r, c), rel in sorted(rels.items()):
        for name, (dr, dc) in (("horizontal", (0, 1)), ("vertical", (1, 0))):
            a, b = (sh, r - dr, c - dc), (sh, r + dr, c + dc)
            if a in rels and b in rels and None not in (rel, rels[a], rels[b]):
                if rel != rels[a] and rel != rels[b] and rels[a] == rels[b]:
                    nb = wb[sh]._cells[(a[1], a[2])]
                    here = wb[sh]._cells[(r, c)]
                    pattern = Translator(nb.value, origin=nb.coordinate).translate_formula(here.coordinate)
                    flags.append({"sheet": sh, "cell": here.coordinate, "direction": name, "formula": here.value, "pattern_formula": pattern})
    return flags, rels


def rule_a3(values_wb, chain):
    hits = []
    for (sh, r, c) in sorted(chain):
        cell = values_wb[sh]._cells.get((r, c)) if sh in values_wb.sheetnames else None
        if cell is not None and isinstance(cell.value, str) and cell.value.startswith("#"):
            hits.append({"sheet": sh, "cell": cell.coordinate, "value": cell.value})
    return hits


def rule_a4(wb, chain):
    hits = []
    for (sh, r, c) in sorted(chain):
        cell = wb[sh]._cells.get((r, c))
        if cell is None or is_formula(cell.value) or not is_num(cell.value):
            continue
        label = row_label(wb[sh], r, c)
        pct = "%" in (cell.number_format or "")
        why = None
        if pct and EXEMPT_FACTOR and FACTOR_LABELS.search(label):
            pct = False
        if pct and (abs(cell.value) > 1.0 or (cell.value < 0 and PCT_LABELS.search(label))):
            why = "percent-formatted value outside range"
        elif COST_LABELS.search(label) and cell.value < 0:
            why = "negative value with cost/price label"
        if why:
            hits.append({"sheet": sh, "cell": cell.coordinate, "value": cell.value, "label": label, "why": why})
    return hits


def a2_constants(wb, chain):
    out = []
    for (sh, r, c) in sorted(chain):
        cell = wb[sh]._cells.get((r, c))
        if cell is None or not is_formula(cell.value):
            continue
        try:
            toks = Tokenizer(cell.value).items
        except Exception:
            continue
        for t in toks:
            if t.type == "OPERAND" and t.subtype == "NUMBER" and t.value not in ("0", "1"):
                out.append({"sheet": sh, "cell": cell.coordinate, "constant": t.value})
    return out


# ---------- LibreOffice ----------
def recalc(src: Path, outdir: Path) -> Path:
    outdir.mkdir(parents=True, exist_ok=True)
    cmd = ["soffice", "--headless", "--norestore", f"-env:UserInstallation={LO_PROFILE}",
           "--convert-to", "xlsx:Calc MS Excel 2007 XML", "--outdir", str(outdir), str(src)]
    subprocess.run(cmd, check=True, timeout=240, capture_output=True)
    return outdir / src.name


def headline_value(path: Path):
    wv = load_workbook(path, data_only=True)
    return wv[HEADLINE[0]][HEADLINE[1]].value


def edit_and_recalc(src: Path, edits: dict, work: Path, tag: str):
    """edits = {(sheet, coord): new_value}. Returns the recalculated copy's path."""
    wb = load_workbook(src)
    for (sh, coord), v in edits.items():
        wb[sh][coord].value = v
    p = work / f"{tag}.xlsx"
    wb.save(p)
    return recalc(p, work / f"{tag}_out")


# ---------- planted defects ----------
def planted_check(src: Path, work: Path, seed: int, log):
    wb = load_workbook(src)
    chain, _, _ = build_chain(wb)
    flags, rels = rule_a1(wb, chain)
    hs, hc = HEADLINE
    hcell = wb[hs][hc].coordinate

    elig_a1, elig_a3, elig_pct, elig_cost = [], [], [], []
    for key in sorted(chain):
        sh, r, c = key
        cell = wb[sh]._cells[(r, c)]
        if is_formula(cell.value):
            if cell.coordinate != hcell or sh != hs:
                elig_a3.append(key)
            a, b = (sh, r, c - 1), (sh, r, c + 1)
            a2_, b2_ = (sh, r - 1, c), (sh, r + 1, c)
            for p, q in ((a, b), (a2_, b2_)):
                if p in rels and q in rels and rels[p] and rels[p] == rels[q] == rels.get(key):
                    shifted_to = f"{get_column_letter(c)}{r + 1}" if p[1] != r else f"{get_column_letter(c + 1)}{r}"
                    try:
                        newf = Translator(cell.value, origin=cell.coordinate).translate_formula(shifted_to)
                    except Exception:
                        continue
                    if newf != cell.value:
                        elig_a1.append((key, newf))
                        break
        elif is_num(cell.value):
            label = row_label(wb[sh], r, c)
            if "%" in (cell.number_format or "") and abs(cell.value) <= 1.0 and not (EXEMPT_FACTOR and FACTOR_LABELS.search(label)):
                elig_pct.append(key)
            if COST_LABELS.search(label) and cell.value > 0:
                elig_cost.append(key)

    rng = random.Random(seed)
    a1_pick = rng.sample(elig_a1, min(4, len(elig_a1)))
    a3_pick = rng.sample(elig_a3, min(4, len(elig_a3)))
    pct_pick = rng.sample(elig_pct, min(2, len(elig_pct)))
    cost_pool = [k for k in elig_cost if k not in pct_pick]
    cost_pick = rng.sample(cost_pool, min(2, len(cost_pool)))
    a4_pick = [(k, "pct") for k in pct_pick] + [(k, "cost") for k in cost_pick]
    pool = [k for k in elig_pct + cost_pool if k not in pct_pick and k not in cost_pick]
    while len(a4_pick) < 4 and pool:
        k = pool.pop(rng.randrange(len(pool)))
        a4_pick.append((k, "pct" if k in elig_pct else "cost"))

    planned = len(a1_pick) + len(a3_pick) + len(a4_pick)
    caught, detail = 0, []

    for (key, newf) in a1_pick:
        w = load_workbook(src)
        w[key[0]][wb[key[0]]._cells[(key[1], key[2])].coordinate].value = newf
        ch, _, _ = build_chain(w)
        fl, _ = rule_a1(w, ch)
        coord = wb[key[0]]._cells[(key[1], key[2])].coordinate
        ok = any(f["sheet"] == key[0] and f["cell"] == coord for f in fl)
        caught += ok
        detail.append({"class": "A1", "sheet": key[0], "cell": coord, "caught": ok})
        log(f"planted A1 {key[0]}!{coord}: caught={ok}")

    for i, key in enumerate(a3_pick):
        coord = wb[key[0]]._cells[(key[1], key[2])].coordinate
        out = edit_and_recalc(src, {(key[0], coord): "=1/0"}, work, f"planted_a3_{i}")
        w = load_workbook(src)
        w[key[0]][coord].value = "=1/0"
        ch, _, _ = build_chain(w)
        hits = rule_a3(load_workbook(out, data_only=True), ch)
        ok = any(h["sheet"] == key[0] and h["cell"] == coord for h in hits)
        caught += ok
        detail.append({"class": "A3", "sheet": key[0], "cell": coord, "caught": ok})
        log(f"planted A3 {key[0]}!{coord}: caught={ok}")

    for key, kind in a4_pick:
        w = load_workbook(src)
        coord = wb[key[0]]._cells[(key[1], key[2])].coordinate
        cell = w[key[0]][coord]
        cell.value = 1.5 if kind == "pct" else -abs(cell.value)
        ch, _, _ = build_chain(w)
        hits = rule_a4(w, ch)
        ok = any(h["sheet"] == key[0] and h["cell"] == coord for h in hits)
        caught += ok
        detail.append({"class": "A4", "sheet": key[0], "cell": coord, "caught": ok})
        log(f"planted A4 {key[0]}!{coord}: caught={ok}")

    return caught, planned, detail


# ---------- main ----------
def main(run_dir: Path, fname: str):
    run_dir = Path(run_dir)
    src = run_dir / "inputs" / fname
    spec = json.loads((run_dir / "spec.json").read_text())
    seed = spec["pinned"]["software"]["random_seed"]
    logf = run_dir / "outputs" / "audit_log.txt"
    logf.parent.mkdir(parents=True, exist_ok=True)

    def log(msg):
        print(msg, flush=True)
        with open(logf, "a") as fh:
            fh.write(msg + "\n")

    work = Path(tempfile.mkdtemp(prefix="audit_work_"))
    wf = load_workbook(src)
    wv = load_workbook(src, data_only=True)
    chain, unresolved, dynamic = build_chain(wf)
    log(f"chain size {len(chain)}; unresolved refs {unresolved}; formulas with INDIRECT/OFFSET {dynamic}")

    h_cached = wv[HEADLINE[0]][HEADLINE[1]].value
    direct = recalc(src, work / "direct")
    h_direct = headline_value(direct)
    rt = work / "roundtrip.xlsx"
    wf.save(rt)
    rt_out = recalc(rt, work / "roundtrip_out")
    h_round = headline_value(rt_out)
    drift = max(abs(h_direct - h_cached), abs(h_round - h_cached)) / abs(h_cached)
    log(f"H cached {h_cached}; direct {h_direct}; roundtrip {h_round}; drift {drift:.3e}")

    a3 = rule_a3(wv, chain)
    a4 = rule_a4(wf, chain)
    flags, _ = rule_a1(wf, chain)
    log(f"A1 flags {len(flags)}; A3 hits {len(a3)}; A4 hits {len(a4)}")

    material = 0
    a1_detail = []
    if drift <= 0.001:  # kill rule K1
        for i, f in enumerate(flags):
            out = edit_and_recalc(src, {(f["sheet"], f["cell"]): f["pattern_formula"]}, work, f"a1_{i}")
            h_new = headline_value(out)
            rel = abs(h_new - h_round) / abs(h_round) if h_round else float("nan")
            f2 = dict(f, h_after=h_new, rel_change=rel, material=bool(rel >= MATERIAL))
            material += f2["material"]
            a1_detail.append(f2)
            log(f"A1 {f['sheet']}!{f['cell']}: H {h_round} -> {h_new} (rel change {rel:.4f})")
    else:
        log("K1 triggered: recalculation drift above tolerance; A1 materiality not computed")

    caught, planned, pdetail = planted_check(src, work, seed, log)
    log(f"planted defects caught {caught} of {planned} planned")

    consts = a2_constants(wf, chain)
    err_cells = sum(1 for ws in wv.worksheets for c in ws._cells.values()
                    if c.value in ERR_CODES)

    results = {
        "c1_a1_material": material,
        "c2_a3_error_cells_in_chain": len(a3),
        "c3_a4_range_violations": len(a4),
        "c4_recalc_drift": drift,
        "c5_planted_caught": caught,
    }
    (run_dir / "outputs" / "results.json").write_text(json.dumps(results, indent=2))
    report = {
        "headline": {"cell": f"{HEADLINE[0]}!{HEADLINE[1]}", "cached": h_cached, "direct_recalc": h_direct, "roundtrip_recalc": h_round},
        "chain_size": len(chain), "unresolved_refs": unresolved, "formulas_with_indirect_or_offset": dynamic,
        "a1_flags": a1_detail if a1_detail else flags, "a3_hits": a3, "a4_hits": a4,
        "planted": {"caught": caught, "planned": planned, "detail": pdetail},
        "descriptive_not_findings": {
            "a2_constants_in_formulas_in_chain": consts,
            "error_valued_cells_in_whole_workbook": err_cells,
            "sensitivity_ranking": "not done (would need one LibreOffice run per input)",
        },
    }
    (run_dir / "outputs" / "audit_report.json").write_text(json.dumps(report, indent=2))
    log("done")


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if "--exempt-factor" in sys.argv:
        EXEMPT_FACTOR = True
    if len(args) > 2:  # optional headline 'Sheet!Cell'
        sh, ce = args[2].rsplit("!", 1)
        HEADLINE = (sh, ce)
    main(Path(args[0]), args[1])
