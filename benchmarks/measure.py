"""Measure end-to-end processing on this machine; no hard-coded performance claims."""
import os, platform, time, json, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from marketsentinel.detection import Detector
from marketsentinel.pipeline import run
d=Detector()
t=time.perf_counter()
r=run(d,4042,"GC-SIM","load",1000)
elapsed=time.perf_counter()-t
l=sorted(x["latency_ms"] for x in r["rows"])
import math
print(json.dumps(dict(platform=platform.platform(),python=platform.python_version(),cpu_count=os.cpu_count(),
    events=len(l),seconds=elapsed,events_per_second=len(l)/elapsed,
    p95_path_ms=l[math.ceil(.95*len(l))-1],p99_path_ms=l[math.ceil(.99*len(l))-1]),indent=2))
