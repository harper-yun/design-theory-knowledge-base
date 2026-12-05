#!/usr/bin/env python3
"""Generate D3 graph data JSON from the knowledge base."""
import json, os
from collections import Counter

DATA = r"D:/AIGC/WorkBuddy/2026-12-05-17-13-26/kb/data"
VIZ = r"D:/AIGC/WorkBuddy/2026-12-05-17-13-26/kb/viz"

e = json.load(open(os.path.join(DATA, "kb_entities.json"), encoding="utf-8"))["entities"]
r = json.load(open(os.path.join(DATA, "kb_relations.json"), encoding="utf-8"))["relations"]

deg = Counter()
for rel in r:
    deg[rel["source"]] += 1
    deg[rel["target"]] += 1

nodes = []
for ent in e:
    nodes.append({
        "id": ent["id"],
        "name": ent["name"],
        "type": ent["type"],
        "desc": ent.get("desc", ""),
        "sources": ent.get("sources", []),
        "degree": deg[ent["id"]],
        "radius": min(20, max(5, 4 + deg[ent["id"]] * 0.9)),
        "verified": ent.get("verified", True)
    })

links = []
for rel in r:
    links.append({
        "source": rel["source"],
        "target": rel["target"],
        "type": rel["type"],
        "id": rel["id"],
        "verified": rel.get("verified", True),
        "evidence": rel.get("evidence", "")
    })

os.makedirs(os.path.join(VIZ, "data"), exist_ok=True)
with open(os.path.join(VIZ, "data", "graph_data.json"), "w", encoding="utf-8") as fp:
    json.dump({"nodes": nodes, "links": links}, fp, ensure_ascii=False, indent=2)
print(f"graph data: {len(nodes)} nodes, {len(links)} links")
