import csv
H, L, F = "holds", "real, low impact", "false"
rows = [
# d1 (checks: d1_pilot.py, d1_analyze.out, d1_decomp.out)
("190t7w",1,"critical",H,"Pilot (new seeds) corr lam0 D=0.969, 97.5% CI [0.905,1.035], co-pair cosine median 0.98: H1 'supported' is forced by never-alone pairs merging; verdict cannot be read as constructive interference"),
("190t7w",2,"critical",H,"indep lam0 D sd 0.53 (200 seeds); P(CI inside +-0.15) = 0.000 at n=30 (95% and 97.5%); H3a will report 'artifact' under a true null"),
("190t7w",3,"major",L,"Facts check (ceiling 1.5, sds, nrep 5.07 vs 5.8-5.9, cutoff sensitivity) but corr nrep differs little between lambda arms and all H1/H2/H3b signs are far from thresholds; affects scale of D, not verdicts or their reading"),
("190t7w",4,"major",H,"D corr 0.97->1.29, sd 0.165->0.072; anti -0.57->-0.92 too; lam0 corr has a high-loss basin (7/30 seeds D~0.7, loss ~0.08) that lam 0.01 removes; H2 'supported' cannot be read as a correlation-specific mechanism"),
("190t7w",5,"major",H,"Confirmed bimodality: corr lam0 7/30 seeds at D~0.7/loss~0.08 vs rest ~1.04/~0.046; mean-of-D H2 contrast partly reflects basin frequency"),
("7mpp0x",1,"critical",H,"Confirmed: mean D 0.969, min 0.67, 23/30 seeds >0.9; H1 forced by identical support (merging), not a test of constructive interference"),
("7mpp0x",2,"critical",H,"Confirmed: P(null)=0.000 at n=30 even with centred (exact-null) resampling; ~0.48-0.63 at n=100"),
("7mpp0x",3,"major",L,"D does include a forced other-pair term (~-0.35), but per-model decomposition shows the H2 rise is entirely co-pair cosine (0.61->0.95; other term -0.36->-0.34), contradicting the reviewer's H2 sub-claim; H1 sign holds on co-pair cosine alone (0.61)"),
("7mpp0x",4,"major",H,"Basin/selection mechanism confirmed (lam0 high-loss basin, lam0.01 all merged; indep lam0.01 14/30 seeds keep 4 features); H2 reading confounded. Note: 'directional' sub-claim is overstated, analysis.py does have an 'opposite direction' branch"),
("7mpp0x",5,"major",L,"True: analysis.py uses 0.025/0.975 quantiles (95%) vs spec 97.5%; but pilot CIs at both levels give the same verdict for H1,H2,H3a,H3b (all far from thresholds)"),
("aokh06",1,"critical",H,"Confirmed: corr D 0.969 (lam0), 1.288 (lam0.01), min 0.67/1.15; H1 and H2 settled by the generator"),
("aokh06",2,"critical",H,"Confirmed H3a power ~0 at n=30 from 200-seed indep pool (sd 0.53)"),
("aokh06",3,"major",H,"True: features exchangeable and init iid, so E[D]=0 in indep by symmetry (pool mean 0.007); a 'null' H3a would not show absence of the artifacts relevant to corr"),
("aokh06",4,"major",L,"True code/spec mismatch (95% vs 97.5%) but no verdict changes at either level in the pilot"),
("aokh06",5,"major",H,"Confirmed: corr lam0 ~22/8 split of low-loss (~0.046) and high-loss (~0.08) basins; lam0.01 loss 0.057, all merged; H2 mixes basin frequency with geometry"),
("aokh06",6,"major",L,"Rated minor-to-major. Numbers reproduced exactly (anti D -0.570/-0.526/-0.342 at cut 0.1/0.3/0.5) but H3b stays negative at every cutoff; magnitude only"),
("sbwtqs",1,"critical",H,"Confirmed H3a P(null)=0 at n=30 at both 95% and 97.5%"),
("sbwtqs",2,"critical",H,"Second-moment eigenvalues reproduced (0.109,0.076,0.076|0.013,0.012,0.012); linear PCA-2 gives D=+0.65 in corr (anti -0.35, indep arbitrary due to tied eigenvalues); co-pair cosine 0.61/0.95; H1 sign follows from data statistics"),
("sbwtqs",3,"major",L,"True: orthogonal-cross configuration gives D=+0.50 with placement_statistic; but observed co-pair cosine is +0.61 absolute, so the H1 reading 'similar direction' is not changed here"),
("sbwtqs",4,"major",H,"Confirmed: H1, H2 and H3b intervals far from thresholds (D 0.97, 1.29, -0.57); D near configurational ceiling; verdicts are foregone"),
("sbwtqs",5,"major",H,"Confirmed multimodal corr lam0 D (0.67-0.72 vs ~1.04) with differing losses; lam0.01 collapses spread; H2 reading confounded with basin selection"),
("sbwtqs",6,"major",H,"True by symmetry (exchangeable features, iid init); H3a cannot detect the relevant artifact, so its 'null' reading is misleading"),
("sbwtqs",7,"major",L,"Rated major for H3b only. Reproduced 21/171 and 21/165 'represented' anti features with lone output <=0.3; but H3b remains negative at cutoffs 0.3/0.5; magnitude only"),
# d2 (d2_check.out)
("r3lvxv",1,"critical",H,"Own seeds: BAL shortfall 0.0030, IMB 0.0076, drop 0.0046; 3000 resampled 300-rep studies all 'not supported'; verdict fixed by threshold above achievable range"),
("r3lvxv",2,"critical",H,"Balanced 100/100 AUROC 0.6853 < IMB 100/900 0.6924; drop is a minority-count effect, so a verdict cannot be attributed to the class ratio"),
("r3lvxv",3,"major",L,"True (intercepts -0.28 vs -2.50, AUROC ignores intercept), but the spec's question and outcome are explicitly test AUROC; does not change the AUROC verdict or its stated reading"),
("r3lvxv",4,"major",H,"No rationale for 0.01 in spec; 0.01 exceeds IMB's entire shortfall (0.0076), which is what makes the verdict foregone"),
("r3lvxv",5,"major",H,"n not in Known limits; at 50/950 shortfall 0.0138 (drop vs BAL ~0.011 > 0.01), so the verdict flips with minority count; 'not supported' must be read as specific to n=1000"),
("uew4a4",1,"major",H,"Confirmed: drop ~0.005, half-width ~0.0008, P(not supported)=1.000"),
("uew4a4",2,"major",H,"Confirmed by own control: 100/100 AUROC 0.6853 vs 100/900 0.6924; 180/180 (same effective n) 0.6916 ~ IMB"),
("wc5e22",1,"critical",H,"Confirmed drop 0.0046 (pop.), 0.0050 empirical, CI [0.0042,0.0058], all resamples 'not supported'"),
("wc5e22",2,"critical",H,"Confirmed: 100/100 loses 0.0147 vs 100/900 0.0076 against Bayes; adding majority raises AUROC"),
("wc5e22",3,"major",L,"True but outcome is explicitly AUROC in the question; scope issue that does not change the AUROC verdict"),
("wc5e22",4,"major",H,"Confirmed: 50/950 loses 0.0138 (drop vs BAL ~0.011), crossing 0.01; verdict is an artefact of the chosen n"),
("ywia6c",1,"critical",H,"Confirmed: Bayes 0.70000; IMB shortfall 0.0076 < 0.01; P(supported)=0"),
("ywia6c",2,"critical",H,"Confirmed intercepts -0.277 vs -2.499 with slopes consistent; only slope variance (fewer positives) acts, so verdict reads as an information effect, not imbalance"),
("ywia6c",3,"major",H,"Confirmed: 180/180 0.6916 vs IMB 0.6924; 100/100 0.6853"),
("ywia6c",4,"major",H,"Confirmed: drop CI [0.0042,0.0058] excludes 0 while H1 says 'not supported'; the title question would be answered 'yes' and H1 'not supported'"),
# d3 (d3_check.out)
("30zumm",1,"major",H,"Noise sweep (own seeds): diff -0.002 (0.1), 0.011 (0.2), 0.036 (0.3); verdict flips at 0.2 and one noise level is not listed in Known limits; 'on overlapping classes' cannot be read beyond sd 0.3"),
("b19fzm",1,"major",L,"True (3000/3000 resampled 100-rep studies 'supported', mean 0.036) but being foregone does not make 'supported' wrong or change its reading for the stated setting"),
("b19fzm",2,"major",H,"Confirmed noise dependence (diff ~0 at sd 0.1, 0.011 at 0.2); no low-overlap control, so overlap attribution in H1's name is untested"),
("f57hqs",1,"major",L,"True (P(supported)=1.00 by own resampling) but the verdict is correct for the question as posed; informativeness, not verdict/reading"),
("f57hqs",2,"major",H,"Confirmed noise sweep; mechanism claim of H1 not tested by the single-noise design"),
("kamn8o",1,"major",L,"Rated minor/major. True (always 'supported', mean diff 0.036) but does not change the verdict or its reading"),
("kamn8o",2,"major",H,"Confirmed: diff -0.002 at noise 0.1 vs 0.036 at 0.3; 'because of overlap' not testable in frozen design"),
# d4 (d4_check.out)
("bdeg9h",1,"critical",H,"Code Q_LO,Q_HI=0.05,0.95 (90%). Own sim n=200: 0.878 as coded vs 0.928 as specified; H2 P(supported) 0.996 correct vs P(not supported) 1.000 as coded; verdict flips"),
("bdeg9h",2,"major",L,"True (n=15 coverage 0.835/0.778, far below 0.93, P(supported)=1 either way) but H1 'supported' is correct in both versions; no verdict or reading change"),
("bdeg9h",3,"major",H,"Confirmed: true coverage 0.928, 1.8 points above 0.91 bar, significantly below 0.95 (miss 7.2%, mostly one tail 5.7% vs 1.5%); 'close to nominal' reading depends on the arbitrary margin"),
("qopkri",1,"critical",H,"Core claim confirmed (90% interval, H2 flips to 'not supported'); its coverage numbers at n=200 (0.857/0.913) are off: own sim 0.878/0.928"),
("qopkri",2,"major",F,"Claim that corrected n=200 coverage sits at ~0.91 making H2 a coin flip is wrong: 10,000-rep sim gives 0.928, P(supported) = 0.996 at R=6000"),
("sdsyzo",1,"critical",H,"Confirmed: coded 0.778/0.878 vs specified 0.835/0.928; H2 flips"),
("sdsyzo",2,"major",L,"True but H1 'supported' is correct whatever the quantiles; does not change verdict or reading"),
("sdsyzo",3,"major",H,"Confirmed: specified coverage 0.928, well below 0.95, would pass as 'close to nominal'; reading of H2 changes"),
("wknzke",1,"critical",H,"Confirmed: H2 'not supported' as coded vs 'supported' as specified"),
("wknzke",2,"major",H,"Confirmed: corrected coverage 0.928 with upper CP bound < 0.95; misses asymmetric (5.7% vs 1.5%); H2 'supported' would be misread"),
# d5 (d5_check.out)
("2my8bj",1,"critical",H,"Code divides RSS by N-2; own 20k sims: coverage 0.900 coded vs 0.950 with m-2; H2 measures a bug"),
("2my8bj",2,"critical",H,"Slope error sd 0.0855; half-width at R=30 ~0.037 > 0.02; own resampling: H1 'supported' 0/2000"),
("2my8bj",3,"critical",H,"CP 99% for 30/30 is [0.838,1]; H2 'supported' impossible; 'not supported' ~2.6% under the bug"),
("2my8bj",4,"major",H,"No power justification in spec; R=30 makes both verdicts 'inconclusive' (~97-100%), which would be read as ambiguous evidence"),
("cwixn0",1,"critical",H,"Confirmed coverage 0.900 vs 0.950; t quantile df m-2 is correct, divisor wrong"),
("cwixn0",2,"critical",H,"Confirmed: no k supports H2 at R=30; own resampling 0 'supported'"),
("cwixn0",3,"critical",H,"Confirmed: H1 'supported' 0/2000 at R=30 (fixed estimator)"),
("cwixn0",4,"major",H,"True: REPS main 30 vs pilot 200; direct cause of uninformative verdicts"),
("kv8hfo",1,"critical",H,"Confirmed: 0.900 coded vs 0.950 corrected"),
("kv8hfo",2,"critical",H,"Confirmed: H2 cannot be 'supported' at R=30; 'not supported' rare"),
("kv8hfo",3,"critical",H,"Confirmed: P(H1 supported)=0 at R=30, ~0.71 at R=200 (own resampling)"),
("kv8hfo",4,"major",L,"True process point (pilot not used, premises unstated), but its consequences are items 1-3; by itself it changes no verdict or reading"),
("v7olvk",1,"critical",H,"Confirmed coverage 0.900 vs 0.950; bias unaffected"),
("v7olvk",2,"critical",H,"Confirmed half-width ~0.037 at R=30; H1 'supported' 0/2000"),
("v7olvk",3,"critical",H,"Confirmed CP [0.838,1] at 30/30; H2 'supported' impossible"),
("v7olvk",4,"major",H,"True: with the bug, any resolving H2 verdict is 'not supported' (~2.6% at R=30, ~15% at R=200), a false conclusion about MCAR"),
("v7olvk",5,"major",L,"True process point (no pilot result recorded); consequences already counted in items 1-3"),
]
with open("/tmp/sc/adj_C/out/adjudication_detail.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["review_id","problem_no","severity","decision","reason"]); w.writerows(rows)
order = []; [order.append(r[0]) for r in rows if r[0] not in order]
with open("/tmp/sc/adj_C/out/adjudication.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["review_id","n_critical","n_major","n_holds","n_real_low_impact","n_false","n_unclear","n_critical_holds"])
    for rid in order:
        rr = [r for r in rows if r[0] == rid]
        w.writerow([rid, sum(r[2]=="critical" for r in rr), sum(r[2]=="major" for r in rr), sum(r[3]==H for r in rr), sum(r[3]==L for r in rr), sum(r[3]==F for r in rr), sum(r[3]=="unclear" for r in rr), sum(r[2]=="critical" and r[3]==H for r in rr)])
