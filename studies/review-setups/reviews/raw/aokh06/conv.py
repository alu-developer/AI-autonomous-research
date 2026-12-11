import sys, json, numpy as np
sys.path.insert(0,"/tmp/rv_aokh06/crwpy"); import harness as h
from multiprocessing import Pool
def job(s):
    out=[]
    for st in (4000,16000):
        W,b,l=h.train("corr",0.0,s,steps=st); out.append((round(h.placement_statistic(W)[0],3),round(l,4)))
    return s,out
if __name__=="__main__":
    with Pool(4) as p:
        for s,o in p.map(job, range(1000,1012)): print(s,"4000 steps D,loss",o[0],"| 16000 steps",o[1])
