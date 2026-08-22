"""Graph topology feature extraction engine for payment networks.

Constructs directed payment flow graphs using NetworkX and extracts structural graph
signals: in/out degree, fan-in/fan-out asymmetry ratios, PageRank centrality,
clustering coefficient, and weakly connected component membership.
"""

from typing import List, Dict, Any, Tuple, Optional
import numpy as np
import pandas as pd
import networkx as nx


def extract_graph_features(
    df: pd.DataFrame
) -> Tuple[pd.DataFrame, List[str]]:
    """Builds a directed transaction network and maps graph structural features onto every transaction.

    Features generated:
    - sender_in_degree, sender_out_degree, sender_fan_in_ratio, sender_fan_out_ratio
    - receiver_in_degree, receiver_out_degree, receiver_fan_in_ratio, receiver_fan_out_ratio
    - sender_pagerank, receiver_pagerank
    - sender_clustering, receiver_clustering
    - component_size_sender
    """
    df = df.copy()

    # Construct directed graph
    G = nx.DiGraph()
    for _, row in df.iterrows():
        s = str(row.get("sender_id", ""))
        r = str(row.get("receiver_id", ""))
        amt = float(row.get("amount", 1.0))
        if s and r:
            if G.has_edge(s, r):
                G[s][r]["weight"] += amt
                G[s][r]["count"] += 1
            else:
                G.add_edge(s, r, weight=amt, count=1)

    # Precompute node metrics
    in_degrees = dict(G.in_degree())
    out_degrees = dict(G.out_degree())

    try:
        pageranks = nx.pagerank(G, alpha=0.85, max_iter=50)
    except Exception:
        pageranks = {n: 1.0 / len(G) for n in G.nodes()}

    # Clustering on undirected projection
    G_undirected = G.to_undirected()
    clustering = nx.clustering(G_undirected)

    # Component sizes
    components = list(nx.weakly_connected_components(G))
    comp_size_map = {}
    for comp in components:
        size = len(comp)
        for node in comp:
            comp_size_map[node] = size

    # Map onto transactions
    senders = df["sender_id"].astype(str)
    receivers = df["receiver_id"].astype(str)

    s_in = senders.map(in_degrees).fillna(0).values.astype(float)
    s_out = senders.map(out_degrees).fillna(0).values.astype(float)
    r_in = receivers.map(in_degrees).fillna(0).values.astype(float)
    r_out = receivers.map(out_degrees).fillna(0).values.astype(float)

    # Fan-in and Fan-out ratios (key mule signatures)
    df["sender_in_degree"] = s_in
    df["sender_out_degree"] = s_out
    df["sender_fan_in_ratio"] = (s_in + 1.0) / (s_out + 1.0)
    df["sender_fan_out_ratio"] = (s_out + 1.0) / (s_in + 1.0)

    df["receiver_in_degree"] = r_in
    df["receiver_out_degree"] = r_out
    df["receiver_fan_in_ratio"] = (r_in + 1.0) / (r_out + 1.0)
    df["receiver_fan_out_ratio"] = (r_out + 1.0) / (r_in + 1.0)

    # Mule funneling indicator: Receiver has high in-degree + high out-degree or rapid pass-through
    df["is_mule_funnel_node"] = ((df["receiver_fan_in_ratio"] > 3.0) & (df["receiver_in_degree"] >= 5)).astype(float)
    df["is_mule_dispersal_node"] = ((df["sender_fan_out_ratio"] > 3.0) & (df["sender_out_degree"] >= 5)).astype(float)

    # PageRank & Clustering
    df["sender_pagerank"] = senders.map(pageranks).fillna(0.0).values.astype(float)
    df["receiver_pagerank"] = receivers.map(pageranks).fillna(0.0).values.astype(float)
    df["sender_clustering"] = senders.map(clustering).fillna(0.0).values.astype(float)
    df["receiver_clustering"] = receivers.map(clustering).fillna(0.0).values.astype(float)
    df["component_size_sender"] = senders.map(comp_size_map).fillna(1.0).values.astype(float)

    graph_feature_cols = [
        "sender_in_degree", "sender_out_degree", "sender_fan_in_ratio", "sender_fan_out_ratio",
        "receiver_in_degree", "receiver_out_degree", "receiver_fan_in_ratio", "receiver_fan_out_ratio",
        "is_mule_funnel_node", "is_mule_dispersal_node",
        "sender_pagerank", "receiver_pagerank",
        "sender_clustering", "receiver_clustering", "component_size_sender"
    ]

    for c in graph_feature_cols:
        df[c] = df[c].fillna(0.0).astype(float)

    return df, graph_feature_cols
