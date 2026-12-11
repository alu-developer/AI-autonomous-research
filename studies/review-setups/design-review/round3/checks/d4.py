from scipy import stats
for q in (0.05,0.1,0.2,0.3):
    one=stats.binom.sf(2,6,q); anyf=1-(1-one)**4
    # CP 95% half-width for a FA share observed at q with 6 vs 15 reviews
    def w(n):
        k=round(q*n); lo=stats.beta.ppf(.025,k,n-k+1) if k>0 else 0; hi=stats.beta.ppf(.975,k+1,n-k); return round(hi-lo,2)
    print(f"q={q}: P(arm>=3/6)={one:.3f}  P(any of 4 arms)={anyf:.3f}  CP95 width n=6:{w(6)} n=15:{w(15)}")
