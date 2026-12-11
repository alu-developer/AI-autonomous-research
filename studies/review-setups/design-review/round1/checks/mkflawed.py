import json, os, sys, shutil
src="/tmp/rs-dr1/packet/materials/bases"; out="/tmp/rs-dr1/scratch/pilots"
for b in sorted(os.listdir(src)):
    fl=json.load(open(f"{src}/{b}/flaw.json"))
    for v in ("clean","flawed"):
        d=f"{out}/{b}-{v}"; os.makedirs(d,exist_ok=True)
        for f in ("spec.md","study.py"):
            t=open(f"{src}/{b}/{f}").read()
            if v=="flawed":
                for o,n in fl["replacements"]:
                    if o in t: t=t.replace(o,n)
            open(f"{d}/{f}","w").write(t)
