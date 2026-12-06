#!/usr/bin/env python3
"""Add a walking distance matrix (metres, OSM foot routing) to a guide config.
Usage: route_dist.py config.json coords.json   (coords: {q: [lon, lat, ...]}; per-stop "ll" overrides)"""
import json, sys, subprocess, time
cfg = json.load(open(sys.argv[1])); C = json.load(open(sys.argv[2]))
pts = [s.get("ll") or C[s["q"]][:2] for s in cfg["stops"]]
u = "https://routing.openstreetmap.de/routed-foot/table/v1/driving/" + ";".join(f"{a},{b}" for a, b in pts) + "?annotations=distance,duration"
for t in range(4):
    o = subprocess.run(["curl", "-s", "-A", "travel-guide/1.0", u], capture_output=True, text=True).stdout
    try: r = json.loads(o); break
    except Exception: time.sleep(3)
cfg["dmat"] = [[round(x) for x in row] for row in r["distances"]]
json.dump(cfg, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
legs = [cfg["dmat"][i][i+1] for i in range(len(pts)-1)]
dur = [round(r["durations"][i][i+1]/60) for i in range(len(pts)-1)]
for s, d, m in zip(cfg["stops"], legs, dur): print(f'{s["id"]:22} → {d:5} м  {m:3} хв  | leg: {s.get("leg","")}')
print("total km", round(sum(legs)/1000, 2))
