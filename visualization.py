"""
visualization.py
=================
Draws the FULL Singapore MRT network using Matplotlib + NetworkX, and
highlights the path found by a search algorithm on top of it.

Every station is labelled with its name so the full map can be read on its
own. Stations on the highlighted route (plus the start/goal) are labelled
larger and bolder than the rest of the network so the suggested route still
stands out clearly.
"""

import networkx as nx
import matplotlib.pyplot as plt

NODE_COLOR = "#b0b0b0"       # grey        - normal (non-path) station
START_COLOR = "#33a02c"      # green       - start station
GOAL_COLOR = "#ff7f00"       # orange      - goal station
PATH_NODE_COLOR = "#e31a1c"  # red         - station on the highlighted path
EDGE_COLOR = "#d9d9d9"       # light grey  - normal connection
PATH_EDGE_COLOR = "#e31a1c"  # red         - connection on the highlighted path
LABEL_COLOR = "#555555"      # dark grey   - normal station name
PATH_LABEL_COLOR = "#000000"  # black      - highlighted station name


def _node_colors_and_sizes(G, path, start, goal):
    path_nodes = set(path) if path else set()
    colors, sizes = [], []
    for node in G.nodes():
        if node == start:
            colors.append(START_COLOR)
            sizes.append(140)
        elif node == goal:
            colors.append(GOAL_COLOR)
            sizes.append(140)
        elif node in path_nodes:
            colors.append(PATH_NODE_COLOR)
            sizes.append(90)
        else:
            colors.append(NODE_COLOR)
            sizes.append(25)
    return colors, sizes


def _path_edges(path):
    if not path:
        return set()
    return {frozenset((a, b)) for a, b in zip(path, path[1:])}


def draw_full_graph(G, start=None, goal=None):
    """
    Draws the complete Singapore MRT network in its real geographic layout,
    with every station labelled by name. Shown once at the start so the
    reader can see how large and dense the real network is before any
    search is run.
    """
    pos = nx.get_node_attributes(G, "pos")
    end_nodes = {n for n in (start, goal) if n}

    plt.figure(figsize=(20, 16))
    colors, sizes = _node_colors_and_sizes(G, path=None, start=start, goal=goal)

    nx.draw_networkx_edges(G, pos, edge_color=EDGE_COLOR, width=1.0)
    nx.draw_networkx_nodes(G, pos, node_color=colors, node_size=sizes, edgecolors="black", linewidths=0.3)

    normal_labels = {n: n for n in G.nodes() if n not in end_nodes}
    nx.draw_networkx_labels(G, pos, labels=normal_labels, font_size=5.5, font_color=LABEL_COLOR)

    end_labels = {n: n for n in end_nodes}
    nx.draw_networkx_labels(G, pos, labels=end_labels, font_size=10, font_weight="bold")

    plt.title(
        f"Singapore MRT Network (full) - {G.number_of_nodes()} stations, "
        f"{G.number_of_edges()} connections"
    )
    plt.gca().set_aspect("equal")
    plt.axis("off")
    plt.tight_layout()


def draw_single_path(G, result, title, start, goal):
    """
    Draws the FULL network (every station labelled) in the background, then
    highlights the suggested route for one algorithm on top of it: red
    stations/edges, bolder station names along the route, and the travel
    time labelled on each leg.
    """
    pos = nx.get_node_attributes(G, "pos")
    path = result["path"]
    path_nodes = set(path) if path else set()

    plt.figure(figsize=(20, 16))
    colors, sizes = _node_colors_and_sizes(G, path, start, goal)
    path_edge_set = _path_edges(path)

    edge_colors = [PATH_EDGE_COLOR if frozenset(e) in path_edge_set else EDGE_COLOR for e in G.edges()]
    edge_widths = [3.0 if frozenset(e) in path_edge_set else 1.0 for e in G.edges()]

    # Draw the full network faintly first, then the highlighted route on top.
    nx.draw_networkx_edges(G, pos, edge_color=edge_colors, width=edge_widths)
    nx.draw_networkx_nodes(G, pos, node_color=colors, node_size=sizes, edgecolors="black", linewidths=0.3)

    # Label every station: small/grey for the background network...
    normal_labels = {n: n for n in G.nodes() if n not in path_nodes}
    nx.draw_networkx_labels(G, pos, labels=normal_labels, font_size=5.5, font_color=LABEL_COLOR)

    # ...bigger/bold black for the stations on the suggested route.
    path_labels = {n: n for n in path_nodes}
    nx.draw_networkx_labels(G, pos, labels=path_labels, font_size=8, font_weight="bold", font_color=PATH_LABEL_COLOR)

    # Only show travel-time labels for the legs on the suggested route.
    if path:
        path_edge_labels = {(a, b): G[a][b]["weight"] for a, b in zip(path, path[1:])}
        nx.draw_networkx_edge_labels(G, pos, edge_labels=path_edge_labels, font_size=7, font_color="#333333")

    if path:
        subtitle = f"Cost = {result['cost']} min | Explored = {result['num_explored']} stations"
    else:
        subtitle = "No path found"
    plt.title(f"{title}\n{subtitle}")
    plt.gca().set_aspect("equal")
    plt.axis("off")
    plt.tight_layout()


def show_all():
    """Displays every figure that has been built so far."""
    plt.show()
