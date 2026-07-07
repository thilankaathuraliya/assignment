"""
main.py
=======
Singapore MRT Route Finder - entry point.

Builds the full Singapore MRT graph, runs all 5 search algorithms from a
start station to a goal station, prints the results and a comparison table,
then visualises the full network once, followed by one full-map figure per
algorithm with only that algorithm's suggested route highlighted.

Run with:
    python main.py
"""

from graph_data import build_mrt_graph, heuristic_time
from search_algorithms import bfs, dfs, ucs, greedy_best_first_search, astar
from visualization import draw_full_graph, draw_single_path, show_all

START_STATION = "Woodlands"
GOAL_STATION = "Paya Lebar"


def print_result(name, result):
    print(f"\n{'-' * 70}")
    print(f"Algorithm       : {name}")
    if result["path"]:
        print(f"Path            : {' -> '.join(result['path'])}")
        print(f"Total Cost      : {result['cost']} minutes")
    else:
        print("Path            : NOT FOUND")
        print("Total Cost      : N/A")
    print(f"Explored Nodes  : {', '.join(result['explored_order'])}")
    print(f"# Explored      : {result['num_explored']}")


def print_comparison_table(results):
    print(f"\n{'=' * 70}")
    print("COMPARISON TABLE")
    print(f"{'=' * 70}")

    header = f"{'Algorithm':<28}{'Stations in Path':<18}{'Cost (min)':<14}{'Explored':<10}"
    print(header)
    print("-" * len(header))

    for name, result in results.items():
        stations_in_path = len(result["path"]) if result["path"] else 0
        cost = result["cost"] if result["path"] else "N/A"
        print(f"{name:<28}{stations_in_path:<18}{str(cost):<14}{result['num_explored']:<10}")


def main():
    graph = build_mrt_graph()

    print("=" * 70)
    print("SINGAPORE MRT ROUTE FINDER - SEARCH ALGORITHM COMPARISON")
    print("=" * 70)
    print(f"Start Station : {START_STATION}")
    print(f"Goal Station  : {GOAL_STATION}")
    print(f"Stations      : {graph.number_of_nodes()}")
    print(f"Connections   : {graph.number_of_edges()}")

    # Run every algorithm on the same graph, start and goal.
    results = {
        "Breadth-First Search (BFS)":         bfs(graph, START_STATION, GOAL_STATION),
        "Depth-First Search (DFS)":           dfs(graph, START_STATION, GOAL_STATION),
        "Uniform Cost Search (UCS)":          ucs(graph, START_STATION, GOAL_STATION),
        "Greedy Best-First Search":           greedy_best_first_search(graph, START_STATION, GOAL_STATION, heuristic_time),
        "A* Search":                          astar(graph, START_STATION, GOAL_STATION, heuristic_time),
    }

    for name, result in results.items():
        print_result(name, result)

    print_comparison_table(results)

    # Draw the full network once (no route highlighted), then one full-map
    # figure per algorithm, each highlighting only that algorithm's route.
    draw_full_graph(graph, start=START_STATION, goal=GOAL_STATION)
    for name, result in results.items():
        draw_single_path(graph, result, name, START_STATION, GOAL_STATION)
    show_all()


if __name__ == "__main__":
    main()
