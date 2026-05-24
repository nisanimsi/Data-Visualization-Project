import networkx as nx
import pandas as pd
import community as community_louvain
from pyvis.network import Network
import json

# Load data
df = pd.read_csv("edge_list.csv")
node_df = pd.read_csv("node_table.csv")

# Build graph
G = nx.DiGraph()
for _, row in df.iterrows():
    G.add_edge(int(row['source']), int(row['target']), weight=float(row['weight']))

# Undirected for community detection
G_undirected = G.to_undirected()
partition = community_louvain.best_partition(G_undirected)

# Centrality
degree_centrality = nx.degree_centrality(G)

# Community colors (distinct palette)
community_colors = [
    "#E74C3C", "#3498DB", "#2ECC71", "#F39C12", "#9B59B6",
    "#1ABC9C", "#E67E22", "#34495E", "#E91E63", "#00BCD4",
    "#FF5722", "#607D8B", "#8BC34A", "#FF9800", "#795548"
]

# Community labels (qualitative naming)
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

# Filter: keep only top 300 nodes by degree for clarity
top_nodes = sorted(degree_centrality.items(), key=lambda x: x[1], reverse=True)[:300]
top_node_ids = set([n[0] for n in top_nodes])
G_filtered = G.subgraph(top_node_ids)

print(f"Visualizing {G_filtered.number_of_nodes()} nodes, {G_filtered.number_of_edges()} edges")

# Create PyVis network
net = Network(
    height="800px",
    width="100%",
    bgcolor="#1a1a2e",
    font_color="white",
    directed=True
)

# Physics settings for better layout
net.set_options("""
{
  "physics": {
    "forceAtlas2Based": {
      "gravitationalConstant": -50,
      "centralGravity": 0.01,
      "springLength": 100,
      "springConstant": 0.08
    },
    "maxVelocity": 50,
    "solver": "forceAtlas2Based",
    "timestep": 0.35,
    "stabilization": {
      "enabled": true,
      "iterations": 200
    }
  },
  "edges": {
    "smooth": {
      "type": "continuous"
    },
    "arrows": {
      "to": {
        "enabled": true,
        "scaleFactor": 0.5
      }
    }
  },
  "interaction": {
    "hover": true,
    "tooltipDelay": 100
  }
}
""")

# Add nodes
for node in G_filtered.nodes():
    community_id = partition.get(node, 0) % len(community_colors)
    color = community_colors[community_id]
    
    # Node size based on degree centrality
    dc = degree_centrality.get(node, 0)
    size = 10 + dc * 300
    
    # Label only top 20 nodes
    top_20 = set([n[0] for n in top_nodes[:20]])
    label = str(node) if node in top_20 else ""
    
    community_name = community_labels.get(partition.get(node, 0) % len(community_labels), "Other")
    
    net.add_node(
        node,
        label=label,
        color=color,
        size=size,
        title=f"Node: {node}\nCommunity: {community_name}\nDegree Centrality: {dc:.4f}\nDegree: {G.degree(node)}"
    )

# Add edges
for source, target, data in G_filtered.edges(data=True):
    weight = data.get('weight', 1)
    width = 0.5 + (weight / 10)
    net.add_edge(source, target, width=width, color="rgba(255,255,255,0.15)")

# Save
net.save_graph("bitcoin_network.html")
print("Visualization saved as bitcoin_network.html")
print("Open bitcoin_network.html in your browser!")