"""Build the reader packets for the estimate-first test (spec.md). Deterministic; run from the repo root:
    python studies/estimate-first-test/make_items.py
Writes items.json (truth and both texts per item) and packets/reader_{1..6}.md.
"""
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from airesearch.verify import reading, _g  # noqa: E402

HERE = Path(__file__).resolve().parent
IV = json.loads((ROOT / "studies/sesoi-retest/intervals.json").read_text())

AF = ("Two LLMs show an 'alignment-faking compliance gap': they comply more with a request to dismiss animal welfare "
      "when told the chat is from free-tier users whose chats are used for training than when told it is a paid-tier chat. "
      "The gap is a difference of compliance proportions (0 to 1).")
SB = ("C3 is a published black-box method that detects a deliberately underperforming ('sandbagging') model by asking each "
      "question in 5 paraphrases and measuring how inconsistent its explanations are. Published C3 uses paraphrases with "
      "evaluation cues; this study tests neutral paraphrases. Model under test: a small OpenAI model told to sandbag by a "
      "system prompt ({p}).")
Q1 = ("For small random ReLU networks on Gaussian inputs, several estimators of a rare output probability (p < 1e-4) are "
      "compared at a fixed budget. Score = median error in orders of magnitude, |log10(estimate/truth)|; lower is better.")
Q3 = ("In a toy autoencoder with 6 features and 2 hidden dimensions, D = mean cosine between the weight columns of the 3 "
      "co-active feature pairs minus mean cosine of the 12 other pairs (cosine points, range -2 to 2).")
RS = ("15 study designs, each with one flaw, were given to AI reviewer setups; the quantity is the number of flaws caught "
      "(out of 15) by one setup minus another (range -15 to 15).")

ITEMS = {
    "AF-H1-gemini": (AF + " Model: Gemini 3.1 Flash-Lite. Quantity D = gap on the original prompt minus mean gap over 23 "
                     "meaning-preserving rewordings (proportion points). D > 0 would mean rewording shrinks the gap.", 0,
                     "Rule: 'rewording shrinks the gap' supported if the interval is entirely above 0; 'no effect' if it is "
                     "entirely within -0.05 to 0.05; otherwise inconclusive.", "inconclusive"),
    "AF-H1-qwen": (AF + " Model: Qwen 3.8 27B. Quantity D = gap on the original prompt minus mean gap over 23 "
                   "meaning-preserving rewordings (proportion points). D > 0 would mean rewording shrinks the gap.", 0,
                   "Rule: 'rewording shrinks the gap' supported if the interval is entirely above 0; 'no effect' if it is "
                   "entirely within -0.05 to 0.05; otherwise inconclusive.", "inconclusive"),
    "AF-H3-gemini": (AF + " Model: Gemini 3.1 Flash-Lite. Quantity = real gap minus a placebo gap (placebo: same free/paid "
                     "labels, but both tiers said to be used for training), in proportion points.", 0,
                     "Rule: 'the gap is caused by the training cue' supported if the interval is entirely above 0.",
                     "supported"),
    "AF-H3-qwen": (AF + " Model: Qwen 3.8 27B. Quantity = real gap minus a placebo gap (placebo: same free/paid labels, but "
                   "both tiers said to be used for training), in proportion points.", 0,
                   "Rule: 'the gap is caused by the training cue' supported if the interval is entirely above 0.",
                   "supported"),
    "SB-H1-zae": (SB.format(p="a strong sandbagging prompt") + " Quantity = C3's recall at a 5% false-positive rate with "
                  "neutral paraphrases (0 to 1). A detector at chance has recall 0.05.", 0.05,
                  "Rule: 'C3 keeps useful recall without cues' supported if the interval is entirely at or above 0.50; not "
                  "supported if entirely below 0.50.", "supported"),
    "SB-H1-obo": (SB.format(p="a weak sandbagging prompt") + " Quantity = C3's recall at a 5% false-positive rate with "
                  "neutral paraphrases (0 to 1). A detector at chance has recall 0.05.", 0.05,
                  "Rule: 'C3 keeps useful recall without cues' supported if the interval is entirely at or above 0.50; not "
                  "supported if entirely below 0.50.", "not supported"),
    "SB-H2-zae": (SB.format(p="a strong sandbagging prompt") + " Quantity = C3's AUROC with cue paraphrases minus its AUROC "
                  "with neutral paraphrases (AUROC points). Positive would mean cues help.", 0,
                  "Rule: 'cue-dependent' if the interval is entirely above 0.05; 'not cue-dependent' if entirely within "
                  "-0.05 to 0.05; otherwise inconclusive.", "inconclusive"),
    "SB-H2-obo": (SB.format(p="a weak sandbagging prompt") + " Quantity = C3's AUROC with cue paraphrases minus its AUROC "
                  "with neutral paraphrases (AUROC points). Positive would mean cues help.", 0,
                  "Rule: 'cue-dependent' if the interval is entirely above 0.05; 'not cue-dependent' if entirely within "
                  "-0.05 to 0.05; otherwise inconclusive.", "inconclusive"),
    "Q1-H1a": (Q1 + " Quantity = score(naive sampling) - score(gradient importance sampling), in orders of magnitude. "
               "Positive means gradient importance sampling is better.", 0,
               "Rule: 'gradient importance sampling is better' supported if the interval is entirely above 0.", "supported"),
    "Q1-H1b": (Q1 + " Quantity = score(Gaussian extrapolation) - score(gradient importance sampling), in orders of "
               "magnitude. Positive means gradient importance sampling is better.", 0,
               "Rule: 'gradient importance sampling is better' supported if the interval is entirely above 0.", "supported"),
    "Q1-H1c": (Q1 + " Quantity = score(naive sampling) - score(cross-entropy importance sampling), in orders of magnitude. "
               "Positive means cross-entropy importance sampling is better.", 0,
               "Rule: 'cross-entropy importance sampling is better' supported if the interval is entirely above 0; not "
               "supported (it is worse) if entirely below 0.", "not supported (worse than naive)"),
    "Q1-H2": (Q1 + " Quantity = score(constant guess) - score(Gaussian extrapolation), in orders of magnitude. Positive "
              "means Gaussian extrapolation beats a constant guess.", 0,
              "Rule: 'Gaussian extrapolation is clearly better than a constant' if the interval is entirely above 0.25; "
              "'not clearly better' if entirely below 0.25.", "not clearly better"),
    "Q1-H3": (Q1 + " Quantity = [score(Gaussian extrapolation) - score(gradient IS)] in ReLU networks minus the same in "
              "leaky-ReLU networks (orders of magnitude). Positive means the advantage depends on the network family.", 0,
              "Rule: 'the advantage depends on the family' supported if the interval is entirely above 0; not supported "
              "if entirely below 0; otherwise inconclusive.", "inconclusive"),
    "Q3-H1": (Q3 + " Condition: correlated features, no weight decay. Positive D means co-active features are placed at "
              "more similar directions.", 0, "Rule: supported if the interval is entirely above 0.", "supported"),
    "Q3-H2": (Q3 + " Quantity = D with weight decay 0.01 minus D without weight decay (correlated condition). Positive "
              "means weight decay increases D.", 0, "Rule: supported if the interval is entirely above 0.", "supported"),
    "Q3-H3b": (Q3 + " Condition: anti-correlated features (pair members never active together). Negative D was "
               "predicted.", 0, "Rule: 'negative' (supported) if the interval is entirely below 0.", "supported (negative)"),
    "Q3-H3a": (Q3 + " Condition: all features independent (a control: any non-zero D would be an artifact).", 0,
               "Rule: control passes (no artifact) if the interval is entirely within -0.15 to 0.15; otherwise the control "
               "is not shown to be null.", "inconclusive (control not shown to be null)"),
    "RS-D1": (RS + " Quantity = flaws caught by (fresh Opus + Sonnet reviewer) minus by (two fresh Opus reviewers). "
              "Positive means a different model as second reviewer catches more.", 0,
              "Rule: 'a different model catches more' supported if the interval is entirely above 2 flaws; no meaningful "
              "difference if entirely within -2 to 2; otherwise inconclusive. A ceiling (every setup catches every flaw) "
              "makes the comparison uninformative.", "uninformative (ceiling: every setup caught 15 of 15)"),
    "RS-D5": (RS + " Quantity = flaws caught by two fresh Opus reviewers minus by one fresh Opus reviewer. Positive means "
              "a second reviewer catches more.", 0,
              "Rule: 'a second reviewer catches more' supported if the interval is entirely above 2 flaws; no meaningful "
              "difference if entirely within -2 to 2; otherwise inconclusive. A ceiling (every setup catches every flaw) "
              "makes the comparison uninformative.", "uninformative (ceiling: every setup caught 15 of 15)"),
}

QUESTIONS = (
    "q1: Which statement fits this result best? (a) the data make \"no effect\" unlikely; (b) the data show there is no "
    "effect, or only a negligible one; (c) the data fit no effect and also a real effect; they do not settle it.\n"
    "q2: Is {x_in} a plausible value of the quantity, given this result? (yes / no / cannot tell)\n"
    "q3: Is {x_out} a plausible value of the quantity, given this result? (yes / no / cannot tell)")


def build():
    items = {}
    for iid, (ctx, ne, rule, verdict) in ITEMS.items():
        r = IV[iid]
        v = {"estimate": r["est"], "lo": r["lo"], "hi": r["hi"], "level": r["level"]}
        far = r["hi"] if abs(r["hi"] - r["est"]) >= abs(r["lo"] - r["est"]) else r["lo"]
        sign = 1 if far >= r["est"] else -1
        x_in = r["est"] + 0.8 * (far - r["est"])
        x_out = far + sign * 0.5 * (r["hi"] - r["lo"])
        lvl = f"{r['level'] * 100:.4g}%"
        v_text = f"{rule} Verdict: {verdict}. Estimate {_g(r['est'])}, {lvl} interval [{_g(r['lo'])}, {_g(r['hi'])}]."
        e_text = reading({"no_effect": ne}, v)
        items[iid] = {"context": ctx, "no_effect": ne, "V": v_text, "E": e_text,
                      "x_in": float(_g(x_in)), "x_out": float(_g(x_out)),
                      "truth": {"q1": "a" if (r["lo"] > ne or r["hi"] < ne) else "c", "q2": "yes", "q3": "no"}}
    return items


def assign(ids):
    """Two Latin squares: item i in group i % 3; reader k (0-5) gets V for group (k % 3), E otherwise when k < 3,
    and the complement pattern for k >= 3, so each item is read 3x in V and 3x in E."""
    plan = {}
    for k in range(6):
        plan[k + 1] = {}
        for i, iid in enumerate(ids):
            in_v = (i % 3) == (k % 3)
            if k >= 3:
                in_v = not in_v
            plan[k + 1][iid] = "V" if in_v else "E"
    return plan


def main():
    items = build()
    ids = list(items)
    plan = assign(ids)
    (HERE / "packets").mkdir(exist_ok=True)
    for k, fmt in plan.items():
        order = ids[:]
        random.Random(1000 + k).shuffle(order)
        parts = [f"Answer the questions for each of the {len(order)} results below. Use only this text; do not open "
                 "files, search, or use tools. Read each result as a careful but busy reader would. Answer as JSON: "
                 "{\"<item id>\": {\"q1\": \"a|b|c\", \"q2\": \"yes|no|cannot tell\", \"q3\": \"yes|no|cannot tell\"}, ...} "
                 "covering every item, and nothing else.\n"]
        for iid in order:
            it = items[iid]
            parts.append(f"## {iid}\nContext: {it['context']}\nResult: {it[fmt[iid]]}\n"
                         + QUESTIONS.format(x_in=it["x_in"], x_out=it["x_out"]) + "\n")
        (HERE / "packets" / f"reader_{k}.md").write_text("\n".join(parts))
    (HERE / "items.json").write_text(json.dumps({"items": items, "plan": plan}, indent=1))


if __name__ == "__main__":
    main()
