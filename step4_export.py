import networkx as nx
import pandas as pd
import community as community_louvain

# Load data
df = pd.read_csv("edge_list.csv")
node_df = pd.read_csv("node_table.csv")

# Rebuild graph
G = nx.DiGraph()
for _, row in df.iterrows():
    G.add_edge(int(row['source']), int(row['target']), weight=float(row['weight']))

G_undirected = G.to_undirected()
partition = community_louvain.best_partition(G_undirected)

degree_centrality = nx.degree_centrality(G)
betweenness_centrality = nx.betweenness_centrality(G, k=100, normalized=True)

# Community labels
community_labels = {
    0: "High-Frequency Traders",
    1: "Early Adopters",
    2: "Core Validators",
    3: "Peripheral Users",
    4: "Bridge Connectors",
    5: "Casual Traders",
    6: "Power Nodes",
    7: "Fringe Network",
    8: "Whale Cluster",
    9: "Active Speculators"
}

# ── 1. FINAL NODE TABLE ──────────────────────────────────────────
node_records = []
for node in G.nodes():
    comm_id = partition.get(node, 0)
    node_records.append({
        'node_id': node,
        'community_id': comm_id,
        'community_name': community_labels.get(comm_id % len(community_labels), "Other"),
        'degree': G.degree(node),
        'in_degree': G.in_degree(node),
        'out_degree': G.out_degree(node),
        'degree_centrality': round(degree_centrality.get(node, 0), 6),
        'betweenness_centrality': round(betweenness_centrality.get(node, 0), 6)
    })

node_table = pd.DataFrame(node_records).sort_values('degree', ascending=False)
node_table.to_csv("final_node_table.csv", index=False)
print("final_node_table.csv saved!")
print(node_table.head(10).to_string())

# ── 2. FINAL EDGE LIST ───────────────────────────────────────────
edge_records = []
for source, target, data in G.edges(data=True):
    weight = data.get('weight', 1)
    edge_records.append({
        'source': source,
        'target': target,
        'weight': weight,
        'tie_strength': 'strong' if weight >= 7 else 'weak'
    })

edge_table = pd.DataFrame(edge_records)
edge_table.to_csv("final_edge_list.csv", index=False)
print(f"\nfinal_edge_list.csv saved!")
print(f"Strong ties: {len(edge_table[edge_table['tie_strength'] == 'strong'])}")
print(f"Weak ties: {len(edge_table[edge_table['tie_strength'] == 'weak'])}")

# ── 3. COMMUNITY SUMMARY ─────────────────────────────────────────
comm_summary = node_table.groupby(['community_id', 'community_name']).agg(
    node_count=('node_id', 'count'),
    avg_degree=('degree', 'mean'),
    max_degree=('degree', 'max'),
    top_node=('node_id', 'first')
).reset_index().sort_values('node_count', ascending=False)

comm_summary.to_csv("community_summary.csv", index=False)
print("\ncommunity_summary.csv saved!")
print(comm_summary.to_string())

# ── 4. KEY PLAYERS ───────────────────────────────────────────────
print("\n── TOP 5 KEY PLAYERS (Degree) ──")
top5_degree = node_table.head(5)[['node_id', 'community_name', 'degree', 'degree_centrality']]
print(top5_degree.to_string())

print("\n── TOP 5 GATEKEEPERS (Betweenness) ──")
top5_between = node_table.nlargest(5, 'betweenness_centrality')[['node_id', 'community_name', 'betweenness_centrality']]
print(top5_between.to_string())