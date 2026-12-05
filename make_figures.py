#!/usr/bin/env python3
"""Generate publication-quality knowledge graph figures with matplotlib."""
import json, os, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
import networkx as nx
import numpy as np

# Font setup for Chinese
plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

DATA = r"D:/AIGC/WorkBuddy/2026-12-05-17-13-26/kb/data"
OUT = r"D:/AIGC/WorkBuddy/2026-12-05-17-13-26/kb/screenshots"
os.makedirs(OUT, exist_ok=True)

ents = json.load(open(os.path.join(DATA, "kb_entities.json"), encoding="utf-8"))["entities"]
rels = json.load(open(os.path.join(DATA, "kb_relations.json"), encoding="utf-8"))["relations"]
emeta = {e["id"]: e for e in ents}

TYPE_COLOR = {
    "人物": "#e05c5c", "概念/理论": "#4a90d9", "作品/器物": "#5cb85c",
    "关键文献": "#e8a33d", "流派/运动": "#9b59b6", "机构/制度": "#3cb8c9",
    "事件": "#e91e8c", "地点": "#9e8b6f"
}
TYPE_MARKER = {
    "人物": "o", "概念/理论": "s", "作品/器物": "D",
    "关键文献": "^", "流派/运动": "v", "机构/制度": "s",
    "事件": "H", "地点": "p"
}
REL_STYLE = {
    "师承/影响": ("#c0392b", 2.2, "-"), "提出/阐释": ("#2980b9", 1.6, "-"),
    "批评/回应": ("#e91e8c", 1.5, "--"), "演变/转化": ("#e67e22", 1.6, "-."),
    "著录/引证": ("#7f8c8d", 1.2, ":"), "组织/参与": ("#16a085", 1.3, "-"),
    "制作/生产": ("#27ae60", 1.2, "-"), "位于/举办": ("#95a5a6", 1.0, "-"),
    "借鉴/吸收": ("#8e44ad", 1.6, "--"), "合作/共事": ("#1abc9c", 1.3, "-"),
    "属于/隶属": ("#bdc3c7", 1.0, "-")
}

def build_graph(subset_ids=None, rel_types=None):
    G = nx.Graph()
    for e in ents:
        if subset_ids is None or e["id"] in subset_ids:
            G.add_node(e["id"], type=e["type"], name=e["name"])
    for r in rels:
        if r["source"] in G and r["target"] in G:
            if rel_types is None or r["type"] in rel_types:
                G.add_edge(r["source"], r["target"], rtype=r["type"], verified=r.get("verified", True))
    return G

def draw(G, title, filename, figsize=(16, 11), label_all=True, label_set=None, seed=42):
    fig, ax = plt.subplots(figsize=figsize, dpi=180)
    fig.patch.set_facecolor("#f8f9fa")
    ax.set_facecolor("#f8f9fa")

    pos = nx.spring_layout(G, seed=seed, k=0.45, iterations=200)
    # normalize to fill roughly [-1, 1] in both axes, centered on mean
    xs = np.array([p[0] for p in pos.values()]); ys = np.array([p[1] for p in pos.values()])
    span = max(xs.max() - xs.min(), ys.max() - ys.min(), 1e-6)
    for n in pos:
        pos[n] = ((pos[n][0] - xs.mean()) / span * 2.05,
                  (pos[n][1] - ys.mean()) / span * 2.05)

    # edges grouped by relation type
    for rtype, (color, lw, ls) in REL_STYLE.items():
        edges = [(u, v) for u, v, d in G.edges(data=True) if d.get("rtype") == rtype]
        if edges:
            nx.draw_networkx_edges(G, pos, edgelist=edges, ax=ax, edge_color=color,
                                   width=lw, style=ls, alpha=0.55)

    # nodes grouped by entity type
    for etype, color in TYPE_COLOR.items():
        nodes = [n for n, d in G.nodes(data=True) if d.get("type") == etype]
        if not nodes:
            continue
        sizes = [180 + G.degree(n) * 65 for n in nodes]
        nx.draw_networkx_nodes(G, pos, nodelist=nodes, ax=ax, node_color=color,
                               node_size=sizes, node_shape=TYPE_MARKER[etype],
                               alpha=0.9, edgecolors="white", linewidths=1.2)

    # labels
    labels = {}
    for n, d in G.nodes(data=True):
        if label_all or (label_set and n in label_set) or G.degree(n) >= 4:
            labels[n] = d["name"]
    nx.draw_networkx_labels(G, pos, labels, ax=ax, font_size=8.5,
                            font_family="Microsoft YaHei", font_color="#2c3e50")

    ax.set_title(title, fontsize=17, fontweight="bold", color="#2c3e50", pad=18)
    ax.set_xlim(-1.3, 1.3); ax.set_ylim(-1.15, 1.15)
    # legend
    handles = []
    for etype, color in TYPE_COLOR.items():
        handles.append(plt.Line2D([0], [0], marker=TYPE_MARKER[etype], color="w",
                                  markerfacecolor=color, markersize=10, label=etype))
    ax.legend(handles=handles, loc="upper left", fontsize=9, framealpha=0.95,
              title="实体类型", title_fontsize=10, ncol=2)
    ax.axis("off")
    plt.tight_layout()
    path = os.path.join(OUT, filename)
    plt.savefig(path, dpi=180, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close()
    print("saved", path)
    return G

# Figure 1: Full network (largest connected component)
full = build_graph()
largest = max(nx.connected_components(full), key=len)
G1 = full.subgraph(largest).copy()
draw(G1, "图1  水晶宫博览会与维多利亚设计改革知识图谱（最大连通子图，123节点）",
     "fig1_full_network.png", figsize=(18, 12), label_all=False, seed=7)

# Figure 2: Core influence / mentorship network
influence_rels = {"师承/影响", "批评/回应", "演变/转化", "借鉴/吸收"}
core_ids = {"P010","P008","P004","P009","P014","P015","P007","P005","P006","P011",
            "P012","P013","P021","P022","P020","P025","P028","P017","M001","M002","M003","M004",
            "C003","C004","C007","C009","C010","C011","C012","C006","C005","W001","W008","W009","W010"}
G2 = build_graph(core_ids, influence_rels)
# keep only the largest connected component for a focused, balanced subgraph
_lc2 = max(nx.connected_components(G2), key=len)
G2 = G2.subgraph(_lc2).copy()
draw(G2, "图2  核心师承·影响·批评关系子图（隐性师承与传播脉络）",
     "fig2_influence_subgraph.png", figsize=(15, 11), label_all=True, seed=11)

# Figure 3: Concept evolution & intertextuality
concept_rels = {"提出/阐释", "著录/引证", "演变/转化", "属于/隶属"}
concept_ids = {"C001","C002","C003","C004","C005","C006","C007","C008","C009","C010","C011","C012","C013","C014","C015","C016","C017","C018",
               "W001","W002","W003","W004","W005","W006","W007","W008","W009","W010","W011","W012","W015","W021","W022","W023",
               "P001","P004","P005","P006","P007","P008","P009","P014","P029","P030","P025","M001","M003"}
G3 = build_graph(concept_ids, concept_rels)
_lc3 = max(nx.connected_components(G3), key=len)
G3 = G3.subgraph(_lc3).copy()
draw(G3, "图3  概念流变·跨文本互文关系子图",
     "fig3_concept_intertext.png", figsize=(16, 11), label_all=True, seed=3)

# Figure 4: Statistics charts
stats = json.load(open(os.path.join(DATA, "kb_stats.json"), encoding="utf-8"))
fig, axes = plt.subplots(1, 2, figsize=(15, 6), dpi=160)
fig.patch.set_facecolor("white")
et = stats["entity_types"]
axes[0].bar(range(len(et)), list(et.values()), color=[TYPE_COLOR[k] for k in et.keys()])
axes[0].set_xticks(range(len(et)))
axes[0].set_xticklabels(list(et.keys()), rotation=30, ha="right", fontsize=10)
axes[0].set_title("实体类型分布", fontsize=14, fontweight="bold")
axes[0].set_ylabel("数量", fontsize=11)
for i, v in enumerate(et.values()):
    axes[0].text(i, v + 0.5, str(v), ha="center", fontsize=9)
rt = stats["relation_types"]
axes[1].barh(range(len(rt)), list(rt.values()), color="#4a90d9")
axes[1].set_yticks(range(len(rt)))
axes[1].set_yticklabels(list(rt.keys()), fontsize=9)
axes[1].set_title("关系类型分布", fontsize=14, fontweight="bold")
axes[1].set_xlabel("数量", fontsize=11)
for i, v in enumerate(rt.values()):
    axes[1].text(v + 0.3, i, str(v), va="center", fontsize=9)
plt.tight_layout()
p = os.path.join(OUT, "fig4_statistics.png")
plt.savefig(p, dpi=160, bbox_inches="tight")
plt.close()
print("saved", p)

print("All figures generated.")
