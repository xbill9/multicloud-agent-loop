"""Read results.tsv and each run's output; print one row per run and a per-stack summary."""
import json, re, statistics as st, sys
from pathlib import Path

D = Path(__file__).parent
TOPICS = ["Curling", "Photosynthesis", "TCP congestion control", "The French Revolution", "Sourdough baking"]
rows = []
for line in (D / "results.tsv").read_text().splitlines():
    if line == "ALLDONE": continue
    s, t, rc, wall = line.split("\t")
    out = (D / f"{s}-{TOPICS.index(t)}.out")
    txt = out.read_text(errors="replace") if out.exists() else ""
    verdicts, course = [], ""
    if s == "gcp":
        parts = re.split(r"^--- (.+)$", txt, flags=re.M)
        for head, body in zip(parts[1::2], parts[2::2]):
            if head.startswith("judge"):
                m = re.search(r'"status"\s*:\s*"(\w+)"', body); verdicts.append(m.group(1) if m else "unreadable")
            elif head == "content_builder":
                course = body.strip()
    elif s == "aws":
        verdicts = re.findall(r"verdict=(\w+)", txt)
        m = re.search(r"^  content_builder [^\n]*\n\n(.*)", txt, flags=re.M | re.S); course = m.group(1).strip() if m else ""
        if "(no course" in course: course = ""
    else:
        m = re.search(r"verdicts=(\[.*?\])", txt); verdicts = eval(m.group(1)) if m else []
        m = re.search(r"^  content_builder [^\n]*\n\n(.*)", txt, flags=re.M | re.S); course = m.group(1).strip() if m else ""
    errs = len(re.findall(r"Traceback|FAILED on the remote side|Agent execution failed", txt))
    rows.append(dict(stack=s, topic=t, rc=int(rc) if rc.isdigit() else rc, wall=float(wall), rounds=len(verdicts),
                     verdicts=",".join(verdicts), course_chars=len(course), errors=errs))

print(f"{'stack':5} {'topic':24} {'exit':>4} {'wall_s':>7} {'rounds':>6} {'verdicts':22} {'course_chars':>12} {'errors':>6}")
for r in rows:
    print(f"{r['stack']:5} {r['topic']:24} {r['rc']!s:>4} {r['wall']:7.1f} {r['rounds']:6} {r['verdicts']:22} {r['course_chars']:12} {r['errors']:6}")
print()
print(f"{'stack':5} {'runs':>4} {'exit0':>5} {'course':>6} {'pass_r1':>7} {'rounds_mean':>11} {'wall_med':>8} {'wall_min':>8} {'wall_max':>8} {'errors':>6}")
for s in ["gcp", "aws", "maf"]:
    rs = [r for r in rows if r["stack"] == s]
    if not rs: continue
    w = [r["wall"] for r in rs]
    print(f"{s:5} {len(rs):4} {sum(r['rc']==0 for r in rs):5} {sum(r['course_chars']>0 for r in rs):6} "
          f"{sum(r['verdicts'].startswith('pass') for r in rs):7} {st.mean(r['rounds'] for r in rs):11.2f} "
          f"{st.median(w):8.1f} {min(w):8.1f} {max(w):8.1f} {sum(r['errors'] for r in rs):6}")

print()
print(f"all stacks: {sum(r['rc']==0 for r in rows)} of {len(rows)} exited 0, {sum(r['course_chars']>0 for r in rows)} of {len(rows)} wrote a course, "
      f"{sum(r['verdicts'].startswith('pass') for r in rows)} of {len(rows)} passed on the first round, {sum(r['errors'] for r in rows)} errors")
for s in ["gcp", "aws", "maf"]:
    rs = [r for r in rows if r["stack"] == s]
    print(f"{s}: {sum(r['verdicts'].startswith('pass') for r in rs)} of {len(rs)} passed on the first round")
