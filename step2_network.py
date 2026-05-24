"""
Track A - Network Construction and Community Detection

This script:
1. Loads the positive Bitcoin OTC trust edge list.
2. Builds a directed trust graph.
3. Runs Louvain community detection on an undirected projection.
4. Calculates degree and sampled betweenness centrality.
5. Exports the graph and node table for visualization/reporting.
"""

from collections import Counter

import networkx as nx
import pandas as pd
import community as community_louvain


EDGE_LIST_FILE = "edge_list.csv"
NODE_TABLE_FILE = "node_table.csv"
GEXF_FILE = "bitcoin_network.gexf"


def main() -> None:
    # Load edge list
    df = pd.read_csv(EDGE_LIST_FILE)
    print(f"Loaded {len(df)} positive trust edges")

    # Build directed graph because trust ratings have direction:
    # source user -> target user
    G = nx.DiGraph()
    for _, row in df.iterrows():
        G.add_edge(
            int(row["source"]),
            int(row["target"]),
            weight=float(row["weight"])
        )

    print(f"Nodes: {G.number_of_nodes()}")
    print(f"Edges: {G.number_of_edges()}")

    # Louvain expects an undirected graph, so community detection is run
    # on an undirected projection while the original directed graph is kept
    # for degree/in-degree/out-degree interpretation.
    G_undirected = G.to_undirected()

    print("\nRunning Louvain community detection...")
    partition = community_louvain.best_partition(G_undirected)

    community_sizes = Counter(partition.values())
    print(f"Number of communities found: {len(community_sizes)}")
    print("\nTop 10 communities by size:")
    for comm_id, size in community_sizes.most_common(10):
        print(f"  Community {comm_id}: {size} nodes")

    # Centrality metrics
    print("\nCalculating centrality metrics...")
    degree_centrality = nx.degree_centrality(G)

    # k=100 keeps the calculation practical for a 5k+ node graph.
    # This should be described in the report as an approximation.
    betweenness_centrality = nx.betweenness_centrality(
        G,
        k=100,
        normalized=True,
        seed=42
    )

    print("\nTop 5 nodes by Degree Centrality (The Hubs):")
    top_degree = sorted(
        degree_centrality.items(),
        key=lambda x: x[1],
        reverse=True
    )[:5]
    for node, score in top_degree:
        print(f"  Node {node}: {score:.4f}")

    print("\nTop 5 nodes by Betweenness Centrality (The Gatekeepers):")
    top_betweenness = sorted(
        betweenness_centrality.items(),
        key=lambda x: x[1],
        reverse=True
    )[:5]
    for node, score in top_betweenness:
        print(f"  Node {node}: {score:.4f}")

    nx.write_gexf(G, GEXF_FILE)
    print(f"\nNetwork saved as {GEXF_FILE}")

    node_data = []
    for node in G.nodes():
        node_data.append({
            "node_id": node,
            "community": partition.get(node, -1),
            "degree": G.degree(node),
            "in_degree": G.in_degree(node),
            "out_degree": G.out_degree(node),
            "degree_centrality": round(degree_centrality.get(node, 0), 6),
            "betweenness_centrality": round(
                betweenness_centrality.get(node, 0),
                6
            ),
        })

    node_df = pd.DataFrame(node_data).sort_values(
        "degree",
        ascending=False
    )
    node_df.to_csv(NODE_TABLE_FILE, index=False)
    print(f"{NODE_TABLE_FILE} saved!")


if __name__ == "__main__":
    main()
