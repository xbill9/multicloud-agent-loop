"""Per-stage seconds for the aws and maf runs (the gcp output has no stage timings)."""
import re, statistics as st
from pathlib import Path
D = Path(__file__).parent
for s in ["aws", "maf"]:
    by = {}
    for f in sorted(D.glob(f"{s}-*.out")):
        for node, secs in re.findall(r"^  (researcher|judge|content_builder)\s+([\d.]+) s", f.read_text(), re.M):
            by.setdefault(node, []).append(float(secs))
    for node in ["researcher", "judge", "content_builder"]:
        v = by[node]
        print(f"{s} {node:16s} n={len(v)} median={st.median(v):.1f} min={min(v):.1f} max={max(v):.1f}")
