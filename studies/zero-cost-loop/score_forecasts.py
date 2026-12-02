"""Score my preregistered forecasts (the tables in each spec.md) against the frozen analyses. Usage: python score_forecasts.py"""
import json, numpy as np
def cov(rows): return sum(lo <= v <= hi for lo, hi, v in rows), len(rows)
def brier(rows): return float(np.mean([(p - o) ** 2 for p, o in rows]))
out = {}
a = json.load(open("q2-attribution-ground-truth/results/analysis.json")); m = a["mean_auroc"]
rows = [(.75,1.0,m["XOR3|gxi_abs"][0]),(.35,.80,m["XOR3|gxi_signed"][0]),(.70,1.0,m["XOR3|ig_abs"][0]),(.60,1.0,m["XOR3|ablate0"][0]),(.90,1.0,m["XOR3|permute"][0]),
        (.90,1.0,m["MAJ|gxi_signed"][0]),(.90,1.0,m["MAJ|permute"][0]),(.50,.90,m["MIX|gxi_signed"][0]),(.85,1.0,m["MIX|permute"][0])]
v = [(.50, a["H1"] == "supported"), (.60, a["H2"] == "supported"), (.40, a["H3"] == "supported")]
out["Q2"] = {"interval_coverage": cov(rows), "brier_verdicts": brier(v), "misses": [(lo, hi, round(x, 3)) for lo, hi, x in rows if not lo <= x <= hi]}
b = json.load(open("q3-superposition-correlation/results/analysis.json"))
rows = [(-.20,.70,b["D"]["corr|lam=0.0"][0]),(-.10,.80,b["D"]["corr|lam=0.01"][0]),(-.15,.15,b["D"]["indep|lam=0.0"][0]),(-.80,.10,b["D"]["anti|lam=0.0"][0]),(3.0,5.0,b["mean_represented"]["indep|lam=0.0"])]
v = [(.55, b["H1"] == "supported"), (.45, b["H2"] == "supported"), (.75, b["H3_control_null"].startswith("null")), (.60, b["H3_anti"] == "negative")]
out["Q3"] = {"interval_coverage": cov(rows), "brier_verdicts": brier(v), "misses": [(lo, hi, round(x, 3)) for lo, hi, x in rows if not lo <= x <= hi]}
try:
    c = json.load(open("q1-rare-output/results/analysis.json")); mm = c["means"]
    D, L = mm["D|rare(p<1e-4)"], mm["L|rare(p<1e-4)"]
    rows = [(.4,3.0,D["naive"]),(.3,2.5,D["gld"]),(.1,1.5,D["ce_is"]),(.05,1.0,D["grad_is"]),(.2,.8,D["const"]),(.4,3.0,L["naive"]),(.02,.5,L["gld"]),(.1,1.5,L["ce_is"]),(.05,1.0,L["grad_is"]),(.2,.8,L["const"])]
    vd = c["verdicts"]; v = [(.65, vd["H1"] == "supported"), (.35, vd["H2"].startswith("supported")), (.70, vd["H3"] == "supported")]
    out["Q1"] = {"interval_coverage": cov(rows), "brier_verdicts": brier(v), "misses": [(lo, hi, round(x, 3)) for lo, hi, x in rows if not lo <= x <= hi]}
except FileNotFoundError:
    out["Q1"] = "not yet analysed"
json.dump(out, open("forecast_scores.json", "w"), indent=1); print(json.dumps(out, indent=1))
