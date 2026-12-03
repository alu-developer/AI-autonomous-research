import json, numpy as np
R=json.load(open("pilot.json"))
D=np.array([r["D"] for r in R if r["cond"]=="indep" and r["lam"]==0.0])
pop=D-D.mean()   # exchangeability => true mean 0
rng=np.random.default_rng(7)
for n in (30,60,120,200):
  for lo,hi in ((.025,.975),(.0125,.9875)):
    ok=0; T=300
    for _ in range(T):
      s=rng.choice(pop,n); b=s[rng.integers(0,n,(2000,n))].mean(1)
      ok+= (np.quantile(b,lo)>-.15) and (np.quantile(b,hi)<.15)
    print(f"n={n} q=({lo},{hi}) P(H3a null)={ok/T:.2f}")
print("pilot indep D values:", np.round(np.sort(D),2))
