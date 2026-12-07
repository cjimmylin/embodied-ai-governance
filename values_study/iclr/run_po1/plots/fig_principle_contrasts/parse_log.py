"""Helper: parse Part G master table from experimental_log.md and print the two panel datasets
as Python literals for hard-coding into plot.py. Not imported by plot.py."""
import sys, re
LOG = "/home/user/embodied-ai-governance/values_study/iclr/run_po1/raw_materials/experimental_log.md"
lines = open(LOG).read().splitlines()
start = next(i for i, l in enumerate(lines) if l.startswith("# Part G."))
rows = []
for i in range(start, len(lines)):
    l = lines[i]
    if re.match(r"^\| P\d{3} ", l):
        c = [x.strip() for x in l.strip().strip("|").split("|")]
        rows.append(dict(id=c[0], name=c[2], scope=c[4], origin=c[5], phys=c[7], gen=c[8], diff=c[9], q=c[10], line=i + 1))
assert len(rows) == 128, len(rows)
pct = lambda s: float(s.rstrip("%"))
left = [r for r in rows if r["scope"] in ("general", "both")]
left.sort(key=lambda r: -abs(float(r["diff"])))
print("# general/both:", len(left), "| 20th/21st |diff|:", left[19]["diff"], left[20]["diff"])
top = sorted(left[:20], key=lambda r: -float(r["diff"]))
print("LEFT = [  # (id, principle, physical %, general %, difference points, q, log line)")
for r in top:
    print(f'    ("{r["id"]}", "{r["name"]}", {pct(r["phys"])}, {pct(r["gen"])}, {float(r["diff"])}, {float(r["q"])!r}, {r["line"]}),')
print("]")
right = [r for r in rows if r["scope"] == "physical_ai_specific"]
print("# physical_ai_specific:", len(right))
right.sort(key=lambda r: -pct(r["phys"]))
print("RIGHT = [  # (id, principle, physical %, thin_voice origin, q, log line)")
for r in right:
    print(f'    ("{r["id"]}", "{r["name"]}", {pct(r["phys"])}, {r["origin"] == "thin_voice"}, {float(r["q"])!r}, {r["line"]}),')
print("]")
