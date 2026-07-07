"""
search_algorithms.py
=====================
Manual implementations of five classic search algorithms, run directly on
top of a NetworkX graph:

Uninformed (do not use any knowledge about how far a node is from the goal):
    1. Breadth-First Search (BFS)
    2. Depth-First Search (DFS)
    3. Uniform Cost Search (UCS)

Informed (use a heuristic h(n) that estimates distance/time to the goal):
    4. Greedy Best-First Search
    5. A* Search

Every function returns a dictionary with the same shape so results are easy
to compare in main.py:
    {
        "path": [list of station names] or None,
        "cost": total travel time in minutes,
        "explored_order": [stations in the order they were expanded],
        "num_explored": number of stations expanded,
    }

"Expanded" means the node was popped from the frontier and its neighbours
were examined - this is the standard definition of "explored" used to
measure how much work each algorithm did.
"""

import heapq
import itertools
from collections import deque


# ---------------------------------------------------------------------------
# Shared helper functions
# ---------------------------------------------------------------------------

def reconstruct_path(parent, start, goal):
    """Walks backwards from goal to start using the parent map, then
    reverses the result to get the path in start -> goal order."""
    path = [goal]
    node = goal
    while node != start:
        node = parent[node]
        path.append(node)
    path.reverse()
    return path


def path_cost(G, path):
    """Sums the edge weights (travel times) along a path of stations."""
    total = 0
    for a, b in zip(path, path[1:]):
        total += G[a][b]["weight"]
    return total


def _no_path_result(explored_order):
    """Returned when the goal could not be reached at all."""
    return {
        "path": None,
        "cost": float("inf"),
        "explored_order": explored_order,
        "num_explored": len(explored_order),
    }


# ---------------------------------------------------------------------------
# 1. Breadth-First Search (Uninformed)
# ---------------------------------------------------------------------------

def bfs(G, start, goal):
    """
    Breadth-First Search explores the graph level by level, using a FIFO
    queue: all stations 1 hop away are visited, then all stations 2 hops
    away, and so on.

    It is guaranteed to find the path with the FEWEST NUMBER OF STATIONS
    (edges) - but since it ignores edge weights (travel time), that path is
    not necessarily the fastest one.
    """
    frontier = deque([start])
    visited = {start}          # marked visited as soon as it is queued
    parent = {start: None}
    explored_order = []

    while frontier:
        node = frontier.popleft()
        explored_order.append(node)

        if node == goal:
            path = reconstruct_path(parent, start, goal)
            return {
                "path": path,
                "cost": path_cost(G, path),
                "explored_order": explored_order,
                "num_explored": len(explored_order),
            }

        for neighbor in G.neighbors(node):
            if neighbor not in visited:
                visited.add(neighbor)
                parent[neighbor] = node
                frontier.append(neighbor)

    return _no_path_result(explored_order)


# ---------------------------------------------------------------------------
# 2. Depth-First Search (Uninformed)
# ---------------------------------------------------------------------------

def dfs(G, start, goal):
    """
    Depth-First Search explores as far as possible down one branch, using a
    LIFO stack, before backtracking to try the next branch.

    It is simple and memory-efficient, but it does NOT guarantee the
    shortest or fastest path - it may "wander" down an irrelevant branch
    (e.g. towards Dhoby Ghaut) before backtracking towards the real goal.
    """
    stack = [(start, None)]
    visited = set()
    parent = {}
    explored_order = []

    while stack:
        node, came_from = stack.pop()

        if node in visited:
            continue
        visited.add(node)
        parent[node] = came_from
        explored_order.append(node)

        if node == goal:
            path = reconstruct_path(parent, start, goal)
            return {
                "path": path,
                "cost": path_cost(G, path),
                "explored_order": explored_order,
                "num_explored": len(explored_order),
            }

        for neighbor in G.neighbors(node):
            if neighbor not in visited:
                stack.append((neighbor, node))

    return _no_path_result(explored_order)


# ---------------------------------------------------------------------------
# 3. Uniform Cost Search (Uninformed)
# ---------------------------------------------------------------------------

def ucs(G, start, goal):
    """
    Uniform Cost Search always expands the station in the frontier with the
    LOWEST cumulative travel time g(n) so far, using a priority queue
    (min-heap).

    Because it always picks the cheapest path explored so far, UCS is
    guaranteed to find the OPTIMAL (minimum travel time) path - this is the
    same guarantee A* gives, just without any heuristic to speed things up.
    """
    tie_breaker = itertools.count()   # keeps heap comparisons stable
    frontier = [(0, next(tie_breaker), start)]
    best_cost = {start: 0}
    parent = {start: None}
    visited = set()
    explored_order = []

    while frontier:
        cost_so_far, _, node = heapq.heappop(frontier)

        if node in visited:
            continue
        visited.add(node)
        explored_order.append(node)

        if node == goal:
            path = reconstruct_path(parent, start, goal)
            return {
                "path": path,
                "cost": best_cost[goal],
                "explored_order": explored_order,
                "num_explored": len(explored_order),
            }

        for neighbor in G.neighbors(node):
            new_cost = cost_so_far + G[node][neighbor]["weight"]
            if neighbor not in best_cost or new_cost < best_cost[neighbor]:
                best_cost[neighbor] = new_cost
                parent[neighbor] = node
                heapq.heappush(frontier, (new_cost, next(tie_breaker), neighbor))

    return _no_path_result(explored_order)


# ---------------------------------------------------------------------------
# 4. Greedy Best-First Search (Informed)
# ---------------------------------------------------------------------------

def greedy_best_first_search(G, start, goal, heuristic):
    """
    Greedy Best-First Search always expands the station that LOOKS closest
    to the goal, according to the heuristic h(n) ALONE - it completely
    ignores how much travel time has already been spent getting there (g(n)).

    This makes it fast and often "feels" efficient, but it is NOT guaranteed
    to find the optimal path, because a station that looks close to the
    goal in a straight line might actually be reached only via a long,
    roundabout track route.
    """
    tie_breaker = itertools.count()
    frontier = [(heuristic(G, start, goal), next(tie_breaker), start)]
    parent = {start: None}
    visited = set()
    explored_order = []

    while frontier:
        _, _, node = heapq.heappop(frontier)

        if node in visited:
            continue
        visited.add(node)
        explored_order.append(node)

        if node == goal:
            path = reconstruct_path(parent, start, goal)
            return {
                "path": path,
                "cost": path_cost(G, path),
                "explored_order": explored_order,
                "num_explored": len(explored_order),
            }

        for neighbor in G.neighbors(node):
            if neighbor not in visited and neighbor not in parent:
                parent[neighbor] = node
                heapq.heappush(frontier, (heuristic(G, neighbor, goal), next(tie_breaker), neighbor))

    return _no_path_result(explored_order)


# ---------------------------------------------------------------------------
# 5. A* Search (Informed)
# ---------------------------------------------------------------------------

def astar(G, start, goal, heuristic):
    """
    A* Search expands the station with the lowest f(n) = g(n) + h(n), where:
        g(n) = actual travel time from start to n (like UCS)
        h(n) = estimated remaining travel time from n to goal (like Greedy)

    By combining both, A* gets the best of both worlds: as long as h(n)
    never overestimates the true remaining cost ("admissible"), A* is
    guaranteed to find the OPTIMAL path, and typically explores far fewer
    stations than UCS because the heuristic steers it towards the goal.
    """
    tie_breaker = itertools.count()
    g_score = {start: 0}
    f_start = heuristic(G, start, goal)
    frontier = [(f_start, next(tie_breaker), start)]
    parent = {start: None}
    visited = set()
    explored_order = []

    while frontier:
        _, _, node = heapq.heappop(frontier)

        if node in visited:
            continue
        visited.add(node)
        explored_order.append(node)

        if node == goal:
            path = reconstruct_path(parent, start, goal)
            return {
                "path": path,
                "cost": g_score[goal],
                "explored_order": explored_order,
                "num_explored": len(explored_order),
            }

        for neighbor in G.neighbors(node):
            tentative_g = g_score[node] + G[node][neighbor]["weight"]
            if neighbor not in g_score or tentative_g < g_score[neighbor]:
                g_score[neighbor] = tentative_g
                parent[neighbor] = node
                f_score = tentative_g + heuristic(G, neighbor, goal)
                heapq.heappush(frontier, (f_score, next(tie_breaker), neighbor))

    return _no_path_result(explored_order)
