"""Static sanity checks for the generated blueprints: balanced parentheses, unique ids, refs to known modules."""
import json, re, glob, collections, sys

def strings(o):
    if isinstance(o, str): yield o
    elif isinstance(o, dict):
        for v in o.values(): yield from strings(v)
    elif isinstance(o, list):
        for v in o: yield from strings(v)

def walk(flow):
    for m in flow:
        yield m
        for h in m.get("onerror") or []: yield from walk([h])
        for r in m.get("routes") or []: yield from walk(r["flow"])

bad = 0
for f in sorted(glob.glob("blueprints/*.json")):
    bp = json.load(open(f, encoding="utf-8"))
    mods = list(walk(bp["flow"]))
    ids = [m["id"] for m in mods]
    dups = [k for k, v in collections.Counter(ids).items() if v > 1]
    known = set(map(str, ids))
    for s in strings(bp["flow"]):
        for e in re.findall(r"\{\{(.*?)\}\}", s, flags=re.S):
            e2 = re.sub(r'"[^"]*"', '', e)
            e2 = re.sub(r'/\^?[^/]*?/g?(?=;|\))', '', e2)
            if e2.count("(") != e2.count(")"):
                bad += 1; print("UNBALANCED", f, e[:140])
            for ref in re.findall(r'(?<![\w.])(\d+)\.(?=[`a-zA-Z_])', e2):
                if ref not in known:
                    bad += 1; print("UNKNOWN MODULE REF", f, ref, e[:100])
    print(f, "modules:", len(ids), "dup ids:", dups)
    bad += len(dups)
print("problems:", bad)
sys.exit(1 if bad else 0)
