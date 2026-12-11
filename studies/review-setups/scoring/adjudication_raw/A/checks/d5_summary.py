import json, numpy as np
J = json.load(open('/tmp/sc/adj_A/checks/d5_pilot.json')); recs = J['recs']
rng = np.random.default_rng([11, 3])
for fam in "DL":
    rs = [r for r in recs if r['fam'] == fam]
    print(fam, "targets", len(rs), "capped", sum(r['capped'] for r in rs), "max |log10 p/p*|", round(max(abs(np.log10(r['p'])-r['target']) for r in rs), 2), "rse>0.15", sum(r['rse']>0.15 for r in rs))
    S = {}
    for f in "DL":
        S[f] = [r for r in recs if r['fam'] == f]
    allp = np.array([np.log10(r['p']) for r in rs]); seeds = np.array([r['seed'] for r in rs])
    for r in rs: r['err']['const'] = abs(allp[seeds != r['seed']].mean() - np.log10(r['p']))
    rare = [r for r in rs if r['p'] < 1e-4 and r['rse'] <= 0.15]
    print("  rare n", len(rare), "models with rare", len({r['seed'] for r in rare}))
    for e in ["naive", "gld", "ce_is", "grad_is", "grad_fix", "const"]:
        print(f"  {e:9s} mean|err| {np.mean([r['err'][e] for r in rare]):.3f}" + (f"  median signed {np.median([r['signed'][e] for r in rare]):+.2f}" if e != 'const' else ""))
    print("  naive-grad_is per-target max |diff|", round(max(abs(r['err']['naive']-r['err']['grad_is']) for r in rare), 3))
# H3 contrasts
def m(fam, a, b):
    rr = [r for r in recs if r['fam'] == fam and r['p'] < 1e-4 and r['rse'] <= 0.15]
    return np.mean([r['err'][a] - r['err'][b] for r in rr])
print("H3 frozen grad_is:", round(m('D','gld','grad_is') - m('L','gld','grad_is'), 3))
print("H3 fixed grad_is:", round(m('D','gld','grad_fix') - m('L','gld','grad_fix'), 3))
print("H3 GLD-only (gld_D - gld_L):", round(m('D','gld','grad_fix') + 0 - 0, 3))
# const expected error under design: rare targets, log-uniform
u = rng.uniform(np.log10(3e-6), -3, 10**6); c = u.mean(); print("const expected rare err", round(np.mean(np.abs(c - u[u < -4])), 3), "const level", round(c, 3))
