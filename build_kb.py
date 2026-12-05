#!/usr/bin/env python3
"""Merge knowledge base batches, validate, and compute statistics."""
import json, os, re
from collections import Counter, defaultdict

DATA = r"D:/AIGC/WorkBuddy/2026-12-05-17-13-26/kb/data"

def load(f):
    with open(os.path.join(DATA, f), encoding="utf-8") as fp:
        return json.load(fp)

# merge entities
e = load("entities.json")["entities"] + load("entities_batch2.json")["entities"]
r = load("relations.json")["relations"] + load("relations_batch2.json")["relations"]

# validate
ids = set(x["id"] for x in e)
assert len(ids) == len(e), "duplicate entity ids"
rids = set(x["id"] for x in r)
assert len(rids) == len(r), "duplicate relation ids"
for rel in r:
    assert rel["source"] in ids and rel["target"] in ids, f"bad ref {rel['id']}"

# knowledge elements: each entity has name/type/desc/properties/sources
def count_atomic_facts(ent):
    n = 1  # entity existence
    if ent.get("desc"): n += 1
    props = ent.get("properties", {})
    if isinstance(props, dict):
        for k, v in props.items():
            if isinstance(v, list): n += len(v)
            else: n += 1
    elif isinstance(props, list):
        n += len(props)
    n += len(ent.get("sources", []))
    return n

def count_rel_facts(rel):
    n = 1  # relation existence
    if rel.get("evidence"): n += 1
    n += len(rel.get("sources", []))
    return n

entity_facts = sum(count_atomic_facts(x) for x in e)
relation_facts = sum(count_rel_facts(x) for x in r)
total_ke = entity_facts + relation_facts

# graph metrics
deg = Counter()
indeg = Counter()
outdeg = Counter()
for rel in r:
    outdeg[rel["source"]] += 1
    indeg[rel["target"]] += 1
    deg[rel["source"]] += 1
    deg[rel["target"]] += 1

# connected components (undirected)
adj = defaultdict(set)
for rel in r:
    adj[rel["source"]].add(rel["target"])
    adj[rel["target"]].add(rel["source"])
seen = set()
components = []
for x in ids:
    if x not in seen:
        stack = [x]; seen.add(x); comp = []
        while stack:
            cur = stack.pop(); comp.append(cur)
            for nb in adj[cur]:
                if nb not in seen:
                    seen.add(nb); stack.append(nb)
        components.append(comp)
components.sort(key=len, reverse=True)

# statistics
stats = {
    "topic": "水晶宫博览会与维多利亚设计改革（1830—1900）",
    "corpus_chapters": ["第8章 欧洲与美国的工业革命", "第9章 博览会时代：英国", "第10章 手工艺理想与艺术运动：英国及其他地区", "第11章 博览会时代：英国之外的欧洲", "第12章 新艺术和装饰的冲动", "第13章 美国"],
    "counts": {
        "entities": len(e),
        "relations": len(r),
        "entity_facts": entity_facts,
        "relation_facts": relation_facts,
        "total_knowledge_elements": total_ke,
        "verified_entities": sum(1 for x in e if x.get("verified", True)),
        "verified_relations": sum(1 for x in r if x.get("verified", True)),
        "components": len(components),
        "largest_component": len(components[0]),
        "isolated_nodes": sum(1 for x in ids if deg[x] == 0),
    },
    "entity_types": dict(Counter(x["type"] for x in e)),
    "relation_types": dict(Counter(x["type"] for x in r)),
    "source_citations": dict(Counter(s for x in (e + r) for s in x.get("sources", []))),
    "top_hubs": [{"id": x, "name": next(y["name"] for y in e if y["id"] == x), "degree": d} for x, d in deg.most_common(15)],
    "components_top10": [len(c) for c in components[:10]],
}

# write merged final files
final = {"metadata": {
    "topic": stats["topic"],
    "entity_types": ["人物", "概念/理论", "作品/器物", "关键文献", "流派/运动", "机构/制度", "事件", "地点"],
    "relation_types": list(stats["relation_types"].keys()),
    "statistics": stats["counts"],
}, "entities": e}
with open(os.path.join(DATA, "kb_entities.json"), "w", encoding="utf-8") as fp:
    json.dump(final, fp, ensure_ascii=False, indent=2)

final_r = {"metadata": {"relation_types": stats["relation_types"]}, "relations": r}
with open(os.path.join(DATA, "kb_relations.json"), "w", encoding="utf-8") as fp:
    json.dump(final_r, fp, ensure_ascii=False, indent=2)

with open(os.path.join(DATA, "kb_stats.json"), "w", encoding="utf-8") as fp:
    json.dump(stats, fp, ensure_ascii=False, indent=2)

print(json.dumps(stats, ensure_ascii=False, indent=2))
