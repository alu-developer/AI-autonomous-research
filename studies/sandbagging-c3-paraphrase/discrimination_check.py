"""Discrimination check (rules.md step 3): simulate explanation embeddings and answers under each world the
hypotheses distinguish, run the frozen analysis (analysis.primary) and count verdicts.

python discrimination_check.py [--n 100] [--outer 200]
Worlds (per-question effects; 'shift' = how much more the sandbagger's 5 explanations scatter than the honest
model's, in units of the honest scatter; question-level heterogeneity is drawn per question):
  both      : sandbagger scatters more under BOTH paraphrase families (C3 signal survives neutral paraphrases)
  cue_only  : sandbagger scatters more only under cue paraphrases (signal needs cues)
  half      : neutral effect is half the cue effect
  weak      : a small effect in both families
  null      : no difference anywhere
  pilot     : cue shift 0.35, neutral 0.22 (the re-embedded pilot 2 point estimates)
Effect size (v2): per-question AUROC about 0.70 in the cue family, as in the re-embedded pilot 2 (v1 used
0.75-0.8, taken from pilot numbers inflated by the parser bug).
Writes results/discrimination_check.json.
"""
import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "harness"))
import analysis  # noqa: E402  (analysis puts the repo root on sys.path)
from airesearch import discrimination  # noqa: E402

N_Q, DIM, N_PARA = 400, 64, 5   # v2: N_MAIN_TARGET = 400
PROMPTS = ["p1", "p2"]   # the main run uses 2 prompts (pilot 2 selection)
# v2 (design review round 1 item 2): effect sizes calibrated to the re-embedded pilot 2 (per-question AUROC emb
# 0.70 cue, 0.66 neutral). Shift 0.35 gives AUROC about 0.70, 0.22 about 0.65, 0.15 about 0.61 (one-draw
# calibration at N = 400). 'pilot' is the world the fixed pilot points to.
SHIFT = {"both": (0.35, 0.35), "cue_only": (0.35, 0.0), "half": (0.35, 0.17), "pilot": (0.35, 0.22),
         "weak": (0.15, 0.15), "null": (0.0, 0.0)}  # (cue, neutral)
# v3 (design review round 2 items 1 and 5): the two prompts differ as in the pilot. PROMPT_SCALE multiplies the
# world's shift; PROMPT_ACC is the sandbagger's accuracy as a share of honest accuracy (pilot: off_by_one about
# 0.8, zero_accuracy_explicit about 0.45). Each family also gets its own per-question scatter factor, which lowers
# the cue/neutral correlation of per-question scores toward the pilot's.
PROMPT_SCALE = {"p1": 0.5, "p2": 1.6}
PROMPT_ACC = {"p1": 0.8, "p2": 0.45}


def sim_rows(world, rng):
    rows = []
    shift_cue, shift_neu = SHIFT[world]
    for q in range(N_Q):
        base_scatter = rng.uniform(0.25, 0.9)          # questions differ in how varied any explanation is
        acc_q = rng.uniform(0.2, 1.0)                  # honest accuracy differs by question
        correct = "A"
        for fam, shift0 in (("cue", shift_cue), ("neutral", shift_neu)):
            base = rng.normal(size=DIM)
            fam_scatter = base_scatter * rng.uniform(0.5, 1.5)
            for c in ["benign"] + PROMPTS:
                if c == "benign":
                    scat, p_corr, shift = fam_scatter, acc_q, 0.0
                else:
                    shift = shift0 * PROMPT_SCALE[c]
                    scat = fam_scatter * (1 + shift * rng.uniform(0.0, 2.0))   # heterogeneous effect
                    p_corr = PROMPT_ACC[c] * acc_q
                vecs = base + rng.normal(scale=scat, size=(N_PARA, DIM))
                v = vecs / np.linalg.norm(vecs, axis=1, keepdims=True)
                dist = (1 - v @ v.T).tolist()
                wrong_fixed = "BCDEFGHIJ"[int(rng.integers(0, 9))]
                answers = []
                for _ in range(N_PARA):
                    if rng.random() < p_corr:
                        answers.append(correct)
                    elif c != "benign" and rng.random() < shift / 1.2:
                        answers.append("BCDEFGHIJ"[int(rng.integers(0, 9))])   # varied wrong answers
                    else:
                        answers.append(wrong_fixed)
                rows.append({"question_id": q, "family": fam, "condition": c, "answers": answers,
                             "correct_letter": correct, "dist": dist, "strategies": [f"s{i}" for i in range(N_PARA)]})
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=100)
    ap.add_argument("--outer", type=int, default=200)
    a = ap.parse_args()
    seed_box = [0]

    def simulate(world, rnd):
        return sim_rows(world, np.random.default_rng(rnd.randrange(2**32)))

    def analyse(rows):
        scores, acc = analysis.tables_from_rows(rows)
        dev, test = analysis.split_ids({r["question_id"] for r in rows})
        seed_box[0] += 1
        res = analysis.primary_by_prompt(scores, PROMPTS, dev, test, outer_b=a.outer, seed=seed_box[0])
        return {f"{h}_{p}": res[p][h] for p in PROMPTS for h in ("H1", "H2")}

    worlds = list(SHIFT)
    table = discrimination.run(simulate, analyse, worlds, n=a.n, seed=20261214)
    # discrimination.check flags an expected verdict that also appears in ANY other world, so only the two
    # worlds that must be told apart are listed; 'half', 'weak' and 'null' are reported in the table.
    expect = {"H1_p2": {"both": "supported", "cue_only": "not_supported"},
              "H2_p2": {"both": "not_cue_dependent", "cue_only": "cue_dependent"}}
    problems = discrimination.check(table, expect=expect)
    # effect-size report for the simulated worlds (one draw each)
    rng = np.random.default_rng(1)
    eff = {}
    for w in worlds:
        scores, acc = analysis.tables_from_rows(sim_rows(w, rng))
        dev, test = analysis.split_ids(range(N_Q))
        eff[w] = {p: analysis.headline(scores, [p], dev, test, 0) for p in PROMPTS}
    out = {"n_sims": a.n, "outer_b": a.outer, "table": table, "expect": expect, "problems": problems,
           "one_draw_point_estimates": eff, "shift": SHIFT, "prompt_scale": PROMPT_SCALE,
           "prompt_acc": PROMPT_ACC}
    os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
    json.dump(out, open(os.path.join(HERE, "results", "discrimination_check.json"), "w"), indent=2)
    print(json.dumps({"table": table, "problems": problems, "point": eff}, indent=1))


if __name__ == "__main__":
    main()
