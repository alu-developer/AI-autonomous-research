"""Tests for evals/xlsx_audit.py on a synthetic workbook (pure-Python rules only; no LibreOffice)."""
import importlib.util
from pathlib import Path

from openpyxl import Workbook

SPEC = importlib.util.spec_from_file_location("xlsx_audit", Path(__file__).resolve().parent.parent / "evals" / "xlsx_audit.py")
xa = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(xa)


def _wb(break_cell=True):
    wb = Workbook()
    ws = wb.active
    ws.title = "Simple CEA"
    inp = wb.create_sheet("Inputs")
    for r in range(1, 6):
        inp[f"A{r}"] = "Cost per case"
        inp[f"B{r}"] = 10 + r
        inp[f"C{r}"] = f"=B{r}*2"
    if break_cell:
        inp["C3"] = "=B2*2"  # pattern break: refers to the row above
    inp["A7"] = "Coverage"
    inp["B7"] = 0.5
    inp["B7"].number_format = "0%"
    inp["A8"] = "Cost per test"
    inp["B8"] = -3
    ws["C28"] = "=SUM(Inputs!C1:C5)+Inputs!B7+Inputs!B8"
    return wb


def test_chain_and_a1_flags_the_break():
    wb = _wb()
    chain, unresolved, dynamic = xa.build_chain(wb)
    assert ("Inputs", 3, 3) in chain and unresolved == 0 and dynamic == 0
    flags, _ = xa.rule_a1(wb, chain)
    assert [(f["sheet"], f["cell"]) for f in flags] == [("Inputs", "C3")]
    assert flags[0]["pattern_formula"] == "=B3*2"


def test_no_flag_without_break():
    wb = _wb(break_cell=False)
    chain, _, _ = xa.build_chain(wb)
    assert xa.rule_a1(wb, chain)[0] == []


def test_a4_flags_negative_cost_and_big_percent():
    wb = _wb(break_cell=False)
    wb["Inputs"]["B7"] = 1.5
    chain, _, _ = xa.build_chain(wb)
    cells = {h["cell"] for h in xa.rule_a4(wb, chain)}
    assert cells == {"B7", "B8"}


def test_a3_reads_cached_error_values():
    wb = _wb(break_cell=False)
    chain, _, _ = xa.build_chain(wb)
    wv = _wb(break_cell=False)
    wv["Inputs"]["C2"] = "#DIV/0!"
    assert [h["cell"] for h in xa.rule_a3(wv, chain)] == ["C2"]
