"""Tests for evals/del_workbook_audit.py on a synthetic workbook (pure-Python rules only; no LibreOffice)."""
import importlib.util
from pathlib import Path

from openpyxl import Workbook

SPEC = importlib.util.spec_from_file_location(
    "del_workbook_audit", Path(__file__).resolve().parent.parent / "evals" / "del_workbook_audit.py")
da = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(da)

SHEET = "Table 5.3 RDELex"


def _wb(bad_ref=False, bad_pattern=False, bad_exponent=False):
    wb = Workbook()
    ws = wb.active
    ws.title = SHEET
    d = wb.create_sheet(da.DEFL)
    years = ["2023-24", "2024-25", "2025-26", "2026-27", "2027-28", "2028-29", "2029-30"]
    for i, y in enumerate(years):
        d.cell(row=3, column=2 + i, value=y)
        d.cell(row=4, column=2 + i, value=1.0 + 0.02 * i)
    for i, y in enumerate(["2023-24", "2024-25", "2025-26", "2026-27", "2027-28", "2028-29"]):
        ws.cell(row=4, column=4 + i, value=y)  # D..I
    ws["J4"] = "2025-26 to 2028-29"
    ws["K4"] = "2023-24 to 2028-29"
    ws["M4"], ws["N4"], ws["O4"] = "23-24", "25-26", "28-29"
    for r in range(5, 11):
        ws[f"B{r}"] = f"Dept {r}"
        for c in "DEFGHI":
            ws[f"{c}{r}"] = 10.0 + r
        ws[f"M{r}"], ws[f"N{r}"], ws[f"O{r}"] = 0, 0, 0
        j = f"=(((I{r}*1000+O{r})/'GDP deflators'!$G$4)/((F{r}*1000+N{r})/'GDP deflators'!$D$4))^(1/3)-1"
        k = f"=(((I{r}*1000+O{r})/'GDP deflators'!$G$4)/((D{r}*1000+M{r})/'GDP deflators'!$B$4))^(1/5)-1"
        ws[f"J{r}"], ws[f"K{r}"] = j, k
    if bad_ref:  # denominator deflator points at 2026-27 instead of 2025-26
        ws["J7"] = ws["J7"].value.replace("$D$4", "$E$4")
    if bad_pattern:
        ws["K8"] = ws["K8"].value.replace("I8", "I7")
    if bad_exponent:
        ws["J9"] = ws["J9"].value.replace("^(1/3)", "^(1/2)")
    return wb


def test_clean_workbook_has_no_flags():
    wb = _wb()
    cells = da.formula_cells(wb, [SHEET])
    assert len(cells) == 12
    assert da.pattern_flags(cells) == []
    assert da.c4_mismatches(cells, da.make_header(wb)) == []


def test_pattern_break_is_flagged_at_the_cell():
    wb = _wb(bad_pattern=True)
    cells = da.formula_cells(wb, [SHEET])
    assert da.pattern_flags(cells) == [(SHEET, "K8")]


def test_reference_and_exponent_mismatches():
    wb = _wb(bad_ref=True, bad_exponent=True)
    cells = da.formula_cells(wb, [SHEET])
    got = {(s, c) for s, c, _ in da.c4_mismatches(cells, da.make_header(wb))}
    assert got == {(SHEET, "J7"), (SHEET, "J9")}


def test_cached_error_detection_ignores_text_labels():
    wb = _wb()
    cells = da.formula_cells(wb, [SHEET])
    vals = _wb()  # stands in for the data_only workbook: formula cells hold numbers, one holds an error code
    for k in cells:
        vals[k[0]][k[1]].value = 0.01
    vals[SHEET]["B5"].value = "#label"  # text label starting with '#', not a formula cell
    vals[SHEET]["K6"].value = "#REF!"
    assert da.cached_errors(cells, vals) == [(SHEET, "K6")]


def test_drift_cells_tolerance_and_missing():
    cached = {("S", "A1"): 1.0, ("S", "A2"): 2.0, ("S", "A3"): 3.0, ("S", "A4"): "x"}
    recal = {("S", "A1"): 1.0 + 1e-12, ("S", "A2"): 2.1, ("S", "A4"): "x"}
    bad, missing = da.drift_cells(cached, recal)
    assert bad == [("S", "A2"), ("S", "A3")] and missing == 1


def test_planted_defects_all_caught_on_clean_workbook():
    wb = _wb()
    cells = da.formula_cells(wb, [SHEET])
    res = da.planted_check(cells, _wb(), da.make_header(wb), log=lambda s: None)
    assert len(res) == 12 and all(p["caught"] for p in res)
