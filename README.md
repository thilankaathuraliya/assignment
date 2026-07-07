# Singapore MRT Route Finder — Search Algorithms with NetworkX

A Python project that models the **entire real Singapore MRT network** as a
graph and finds the best route between two stations using **five classic
search algorithms** — three uninformed, two informed — implemented by hand
on top of a [NetworkX](https://networkx.org/) graph.

Run it with:

```bash
pip install -r requirements.txt
python main.py
```

---

## 1. Problem Statement

Given the full Singapore MRT network, find a route from a **start station**
(e.g. `Woodlands`) to a **goal station** (e.g. `Paya Lebar`), where each
MRT connection has a travel time (in minutes) attached to it.

The goal is to:

1. Represent the MRT network as a weighted graph (stations = nodes,
   connections = edges, travel time = edge weight).
2. Implement and run **five different search algorithms** on that graph.
3. Compare how each algorithm behaves: the route it finds, how much it
   costs (in minutes), and how many stations it had to look at
   ("explore") to find that route.
4. Visualise the full network once, then draw **one map per algorithm**,
   each with only that algorithm's suggested route highlighted on top of
   the full network, so the routes can be compared visually.

This directly matches the classic AI "route-finding as search" problem
(the same category as the Romania road-map problem in Russell & Norvig),
but grounded in a real, local transport network instead of an abstract map.

---

## 2. Why This Is a Local Singapore Problem

- The graph models the **entire operating Singapore MRT system**: North
  South Line, East West Line (including the Changi Airport branch and Tuas
  West Extension), North East Line, Circle Line (including the extension
  that closes the loop through HarbourFront), Downtown Line, and the
  Thomson-East Coast Line — **147 real stations** and **168 real direct
  connections** between them.
- The **coordinates** used for each station are its real approximate
  latitude/longitude, so the graph is drawn in the correct geographic
  layout — the plotted network is immediately recognisable as the
  Singapore MRT map, not an abstract diagram.
- The **travel times** on each edge approximate real SMRT/SBS Transit
  scheduled inter-station run times (mostly 2–4 minutes per hop, longer on
  genuinely long stretches such as Expo → Changi Airport).
- **Woodlands → Paya Lebar** is a natural, everyday routing question for
  anyone in Singapore: Woodlands is a major residential/regional hub near
  the Causeway, and Paya Lebar is a major commercial hub (Paya Lebar
  Quarter) and a busy interchange between the East West Line and Circle
  Line — "what's the fastest way from Woodlands to Paya Lebar?" is exactly
  the kind of question a real commuter would ask, which makes the problem
  concrete and easy to explain to a non-technical audience — a key
  requirement for a good viva. Because the graph covers the *entire* MRT
  network, `START_STATION`/`GOAL_STATION` in `main.py` can be changed to
  any two of the 147 stations, including Changi Airport.

---

## 3. Graph Model

| MRT concept          | Graph concept                          |
|-----------------------|-----------------------------------------|
| MRT station           | Node (`G.add_node`)                    |
| Direct connection between two adjacent stations | Edge (`G.add_edge`) |
| Travel time between two adjacent stations (minutes) | Edge weight (`weight` attribute) |
| Station's real-world location | Node attributes `lat`, `lon`, `pos` (used for drawing + heuristic) |
| Interchange station (e.g. Dhoby Ghaut, City Hall, Outram Park) | A single node shared by multiple lines |

The graph is built in [`graph_data.py`](graph_data.py) with
`networkx.Graph()` — undirected, since an MRT connection takes (roughly)
the same time in both directions.

- **147 stations** (nodes) — well above the assignment's minimum of 14.
- **168 connections** (edges).
- Unlike a single MRT line, the full network **contains real cycles** —
  most obviously the Circle Line loop, but also multiple interchange
  stations that connect the same regions via different lines (e.g. you can
  get from the north-east to the city via the North East Line *or* via the
  Circle Line). This means, unlike a tree-shaped network, **different
  search algorithms can genuinely disagree on the best route** — which is
  exactly what happens in the results below, and is a much more realistic
  and interesting comparison than a network with only one possible path.

### The heuristic h(n)

Greedy Best-First Search and A* both need a heuristic function that
*estimates* how far a station is from the goal, without actually
searching the graph. This project uses the **straight-line ("as the
crow flies") distance** between two stations' real coordinates (Haversine
formula, see `graph_data.py::haversine_km`), converted to an estimated
number of minutes assuming a train speed of 60 km/h:

```
h(n) = straight_line_distance_km(n, goal) / 1.0   # 60 km/h = 1 km per minute
```

60 km/h is *faster* than the MRT's real average speed of ~40 km/h
(including station dwell time), so `h(n)` never overestimates the true
remaining travel time. This property — called **admissibility** — is
what allows A* to guarantee it finds the optimal path.

---

## 4. Search Algorithms Used

All five algorithms are implemented from scratch in
[`search_algorithms.py`](search_algorithms.py), operating directly on the
NetworkX graph (via `G.neighbors(node)` and `G[node][neighbor]["weight"]`).
No external search/pathfinding library is used — this is so every line can
be explained in a viva.

| # | Algorithm | Type | Frontier data structure | Expands next... |
|---|-----------|------|--------------------------|------------------|
| 1 | Breadth-First Search (BFS) | Uninformed | Queue (FIFO) | The station discovered *earliest* |
| 2 | Depth-First Search (DFS) | Uninformed | Stack (LIFO) | The station discovered *most recently* |
| 3 | Uniform Cost Search (UCS) | Uninformed | Priority queue on `g(n)` | The station with the *lowest total travel time so far* |
| 4 | Greedy Best-First Search | Informed | Priority queue on `h(n)` | The station that *looks closest to the goal* |
| 5 | A* Search | Informed | Priority queue on `f(n) = g(n) + h(n)` | The station with the best *combined* actual-cost + estimated-remaining-cost |

Where:
- **g(n)** = actual travel time (minutes) accumulated from the start to
  station `n`.
- **h(n)** = estimated travel time (minutes) from station `n` to the goal
  (the straight-line heuristic described above).
- **f(n)** = `g(n) + h(n)`, the estimated *total* trip time if you go
  through `n`.

---

## 5. Difference Between Uninformed and Informed Search

**Uninformed (blind) search** — BFS, DFS, UCS — has *no idea* where the
goal is relative to any station. It only knows the graph's structure (who
is connected to whom) and, for UCS, the cost travelled so far. It must
mechanically explore the graph until it happens to reach the goal.

**Informed (heuristic) search** — Greedy Best-First, A* — is given extra
domain knowledge via `h(n)`: an estimate of how close a station is to the
goal. This lets it *aim* towards the goal instead of spreading out
blindly, usually visiting far fewer stations.

| | Uses g(n) (cost so far)? | Uses h(n) (estimate to goal)? | Optimal guaranteed? |
|---|---|---|---|
| BFS | No (counts edges, not weight) | No | Only if all edges cost the same |
| DFS | No | No | No |
| UCS | Yes | No | **Yes** |
| Greedy Best-First | No | Yes | No |
| A* | Yes | Yes | **Yes**, if h(n) is admissible |

The key trade-off: uninformed search is guaranteed correct (UCS) but can
"waste" effort exploring stations that a human would immediately dismiss
as going the wrong way. Informed search uses the heuristic to avoid that
wasted effort, while A* additionally keeps UCS's optimality guarantee —
making it the best of both worlds, provided a good (admissible) heuristic
is available. Greedy trades away that guarantee for speed, which — as
shown below — can genuinely cost you the optimal route on a real network.

---

## 6. Results Comparison

Running `python main.py` with `START = "Woodlands"` and
`GOAL = "Paya Lebar"` on the full 147-station network produces:

```
Algorithm                   Stations in Path  Cost (min)    Explored
----------------------------------------------------------------------
Breadth-First Search (BFS)  14                37            78
Depth-First Search (DFS)    43                100           54
Uniform Cost Search (UCS)   14                37            99
Greedy Best-First Search    16                39            16
A* Search                   14                37            60
```

**Route found by BFS, UCS and A\*** (identical, and optimal):

```
Woodlands -> Admiralty -> Sembawang -> Yishun -> Khatib -> Yio Chu Kang ->
Ang Mo Kio -> Bishan -> Lorong Chuan -> Serangoon -> Bartley -> Tai Seng ->
MacPherson -> Paya Lebar      (Total: 37 minutes)
```

This is the real-world sensible route: North South Line from Woodlands
down to Bishan, then Circle Line from Bishan all the way to Paya Lebar.

**Route found by Greedy Best-First Search** (16 stations, 39 minutes —
*not* optimal): from Woodlands, Greedy instead heads onto the
Thomson-East Coast Line (`Woodlands -> Woodlands South -> Springleaf ->
Lentor -> Mayflower -> Bright Hill -> Upper Thomson -> Caldecott ->
Marymount -> Bishan -> ...`) because those stations look progressively
closer to Paya Lebar in a straight line — but that detour actually costs
2 minutes more than the North South Line route, because it never
reconsiders a choice once made.

**Route found by DFS** (43 stations, 100 minutes — by far the worst): DFS
commits to whichever neighbour NetworkX happens to list first at every
station. From Woodlands it dives onto the Thomson-East Coast Line all the
way out to Bayshore/Sungei Bedok on the east coast, then loops back
through the Downtown Line and the Changi Airport branch of the East West
Line, before finally reaching Paya Lebar from the *opposite* direction
(via Eunos) — visiting 43 of the 147 stations along the way.

### What this shows

- **BFS, UCS and A\* all agree on the same optimal 37-minute route.**
  BFS happens to match UCS/A\* here because the route with the fewest
  stations also happens to be the cheapest one for this particular pair —
  that will not always be true on a network with very uneven edge
  weights, which is exactly why UCS (not BFS) is the uninformed algorithm
  that is *always* guaranteed optimal.
- **A\* found the same optimal route as UCS while exploring far fewer
  stations (60 vs 99)**: the heuristic correctly steers it towards the
  south-east, so it wastes less effort on stations that are geographically
  further from Paya Lebar than UCS does.
- **Greedy Best-First Search explored the fewest stations of any
  algorithm (16)**, but at the cost of a route 2 minutes (about 5%) more
  expensive than optimal: once it commits to the Thomson-East Coast Line
  because it *looks* closer to the goal, it never reconsiders, even though
  the North South Line route turns out to be cheaper overall.
- **DFS is the clear worst performer**, both in path cost (100 minutes —
  almost 3x the optimal) and in wandering to the opposite end of the
  island before backtracking, illustrating why DFS is rarely a good choice
  for finding *short* or *cheap* routes, even though it can be
  memory-efficient.

### An even larger efficiency gap: Punggol → Changi Airport

Changing `START_STATION`/`GOAL_STATION` shows the same trade-offs playing
out at a larger scale. With `START = "Punggol"` and
`GOAL = "Changi Airport"`:

```
Algorithm                   Stations in Path  Cost (min)    Explored
----------------------------------------------------------------------
Breadth-First Search (BFS)  16                40            103
Depth-First Search (DFS)    41                97            52
Uniform Cost Search (UCS)   16                40            125
Greedy Best-First Search    19                48            20
A* Search                   16                40            47
```

Here, BFS/UCS/A\* all find the optimal 40-minute route along the East West
Line, but Greedy is lured onto the Downtown Line after MacPherson
(`MacPherson -> Ubi -> Kaki Bukit -> Bedok North -> ... -> Expo`), costing
8 minutes (20%) more than staying on the East West Line — a bigger mistake
than in the Woodlands example. A\* also shows a much bigger efficiency win
here: it matches UCS's optimal route while exploring less than half as
many stations (47 vs 125), because the heuristic has more of the network
to steer *away* from on this longer trip. This is the concrete
illustration of why Greedy offers no optimality guarantee, discussed
further in Section 8 (Q7 and Q10).

---

## 7. Conclusion

This project shows, on the full real Singapore MRT network, that:

1. A transport network can be modelled naturally as a weighted graph
   using NetworkX, with stations as nodes and travel times as edge
   weights — and a real network of this size naturally contains cycles,
   giving search algorithms genuinely different routes to choose between.
2. Uninformed search algorithms (BFS, DFS, UCS) can always find *a* route
   using only the graph's structure, but only UCS is guaranteed to find
   the *cheapest* one — BFS and DFS can end up costing much more.
3. Informed search algorithms (Greedy Best-First, A*) use a heuristic —
   here, straight-line distance to the goal — to explore far more
   efficiently than the uninformed algorithms.
4. **A\* Search is the best general-purpose choice**: on the default
   Woodlands → Paya Lebar example it explored far fewer stations than UCS
   (60 vs 99) while still guaranteeing the optimal route, as long as the
   heuristic is admissible (never overestimates) — and the efficiency gap
   grows even larger on longer trips (47 vs 125 on Punggol → Changi
   Airport).
5. **Greedy Best-First Search is a cautionary tale, not just a theoretical
   one**: on the default example it explored the fewest stations of any
   algorithm (16), but returned a route 2 minutes slower than optimal; on
   the Punggol → Changi Airport example (Section 6) that gap widens to 8
   minutes (20%) slower — because it commits to whatever looks closest to
   the goal and never reconsiders once a cheaper alternative turns out to
   exist.

For a real MRT trip planner (like the one Google Maps or the actual
SMRT/LTA apps use internally), A* Search (or refinements of it) is the
natural algorithm of choice, because commuters care about both getting a
*correct* fastest route and getting an answer *quickly*.

---

## 8. Viva Questions and Answers

**Q1. Why did you model MRT stations as nodes and connections as edges,
instead of some other structure?**
A graph is the natural fit: stations are discrete locations, and MRT
connections are direct, bidirectional links between two adjacent
stations. NetworkX's `Graph` class lets me attach a `weight` (travel
time) to each edge and arbitrary attributes (like coordinates) to each
node, which is exactly what the search algorithms need.

**Q2. Why is the graph undirected?**
Because travelling from Station A to Station B takes (approximately) the
same time as travelling from B to A on the MRT — the connection is
symmetric. If the assignment required different up/down travel times
(e.g. due to interchange walking time), a `DiGraph` with two directed
edges per connection would be used instead.

**Q3. What is the difference between uninformed and informed search?**
Uninformed search only knows the graph's structure — which nodes connect
to which, and (for UCS) the cost accumulated so far. Informed search is
additionally given a heuristic function `h(n)` that estimates the
remaining distance/cost to the goal, letting it search more purposefully
instead of blindly expanding in every direction.

**Q4. Explain BFS. Is it guaranteed optimal here?**
BFS expands nodes in the order they were discovered, using a FIFO queue,
so it finds the path with the fewest number of edges (stations) first.
It is only *guaranteed* to find the cheapest path (by travel time) if
every edge has equal weight — which is not the case here, since travel
times range from 1 to 6 minutes. In the default Woodlands → Paya Lebar
run BFS happens to land on the same 37-minute route as UCS and A*, because
the route with the fewest stations also happens to be the cheapest one for
this particular pair — but that is a property of this start/goal pair,
not a general guarantee. On a network with more uneven weights, BFS could
just as easily return a route with fewer stations but a higher total
travel time.

**Q5. Explain DFS. Why did it perform so much worse than the other
algorithms here?**
DFS expands the most recently discovered node first, using a stack,
diving as deep as possible down one branch before backtracking. Because
neighbours are visited in the order NetworkX stores them, DFS committed
early to the Thomson-East Coast Line, running all the way out to the east
coast (Bayshore, Sungei Bedok) — nowhere near Paya Lebar — then looped
back through the Downtown Line and the Changi Airport branch, before
finally reaching Paya Lebar from the opposite direction via Eunos. This
produced a 100-minute route (almost 3x optimal) after exploring 54
stations, illustrating DFS's main weakness: it has no sense of direction
towards the goal, and a single unlucky early choice can send it far out
of its way.

**Q6. Explain UCS. How does it differ from BFS?**
UCS always expands the frontier node with the lowest cumulative cost
`g(n)` so far, using a priority queue instead of a FIFO queue. This makes
UCS optimal for weighted graphs in general (BFS is only optimal for
*unweighted* graphs, or graphs where every edge costs the same). In the
default example both happened to return the same 37-minute route, but UCS
is the one that remains correct even when travel times vary a lot or when
a route with fewer stations is actually slower overall.

**Q7. Explain Greedy Best-First Search. Does it always find the optimal
path?**
Greedy Best-First Search expands the node whose heuristic value `h(n)`
(estimated straight-line distance to goal) is smallest, completely
ignoring the cost already spent (`g(n)`). On the default Woodlands → Paya
Lebar example, it commits to the Thomson-East Coast Line out of Woodlands
because those stations *look* progressively closer to Paya Lebar in a
straight line — but that route actually costs 2 minutes more than the
North South Line route that BFS/UCS/A* find. Because Greedy never looks
back once it commits, it cannot recover from that kind of mistake. The
gap is even larger on the Punggol → Changi Airport example (Section 6),
where the same behaviour costs 8 minutes (20%) more than optimal — this is
exactly why Greedy offers no optimality guarantee in general, even though
it can be fast, and is sometimes still correct.

**Q8. Explain A* Search. Why is it considered the "best of both
worlds"?**
A* expands the node with the lowest `f(n) = g(n) + h(n)` — combining the
actual cost so far with the estimated remaining cost. It behaves like UCS
in that it never ignores the real cost already paid, and like Greedy in
that it uses the heuristic to prioritise promising directions. As long as
`h(n)` is admissible (never overestimates the true remaining cost), A* is
guaranteed to find the optimal path — in the default example it found the
same 37-minute route as UCS while exploring fewer stations (60 vs 99), and
on the Punggol → Changi Airport example it matched UCS's 40-minute optimum
while exploring less than half as many stations (47 vs 125).

**Q9. What heuristic did you use, and why is it admissible?**
The heuristic is the straight-line (Haversine) distance between a
station and the goal station's real-world coordinates, converted to
minutes assuming a 60 km/h train speed. Since 60 km/h is faster than the
MRT's real average speed of roughly 40 km/h (which also has to account
for the track not being perfectly straight, plus station dwell time),
this heuristic can never overestimate the actual remaining travel time —
which is the definition of admissibility required for A*'s optimality
guarantee.

**Q10. What would happen if the heuristic overestimated the true cost?**
A* would no longer be guaranteed to find the optimal path — it could
prematurely settle on a station believing it's close to done, missing a
cheaper route that a more honest (lower) heuristic value would have kept
it searching for. Greedy Best-First Search's mistake on the default
Woodlands → Paya Lebar example (committing to the Thomson-East Coast Line
out of Woodlands, Section 6) is a preview of exactly this failure mode,
except Greedy makes that mistake even with a perfectly admissible
heuristic, simply because it never consults `g(n)` at all.

**Q11. How do you measure and compare the algorithms' performance in
this project?**
Each algorithm returns the number of stations it *explored* (expanded
from the frontier) before reaching the goal, in addition to the final
path and its total cost. Comparing "Explored" and "Cost" together across
algorithms shows the real trade-off: some algorithms explore very little
but return an expensive route (Greedy), some explore a lot but return the
cheapest route (UCS), and A* is the only one that manages both low
exploration *and* the optimal route.

**Q12. Why do BFS, UCS and A* find the same route on the default example,
but Greedy and DFS do not?**
The full MRT network contains real cycles (e.g. the Circle Line loop, and
multiple lines connecting the same regions), so — unlike a single
tree-shaped line — there genuinely can be more than one possible route
between two stations. For Woodlands → Paya Lebar, the cheapest route also
happens to be the one with the fewest stations, so BFS, UCS and A* all
converge on it (BFS by "luck" for this specific pair, UCS and A* by their
optimality guarantees). Greedy diverges because the heuristic-favoured
direction (Thomson-East Coast Line) and the truly cheapest direction
(North South Line) disagree here — it commits to what *looks* closer and
never reconsiders, since it ignores the accumulated cost `g(n)` entirely.
DFS diverges for a different reason: it simply commits to whatever
neighbour is discovered first, regardless of direction.

**Q13. How would you extend this project?**
Try different start/goal pairs to see the algorithms disagree in
different ways (e.g. routes that cross the Circle Line loop in either
direction); add interchange penalties (extra minutes when switching MRT
lines, since walking between platforms takes time); weight edges by real
scheduled timetables instead of estimates; or swap the straight-line
heuristic for a more realistic one, such as precomputed shortest
track-following distances.

---

## Project Structure

```
mrt-search-assignment/
├── main.py                # Entry point: builds graph, runs all algorithms, prints & plots results
├── graph_data.py          # Builds the full NetworkX MRT graph; station coordinates; heuristic function
├── search_algorithms.py   # Manual implementations of BFS, DFS, UCS, Greedy Best-First, A*
├── visualization.py       # Matplotlib/NetworkX drawing: full network once, then one map per algorithm
├── requirements.txt       # networkx, matplotlib
└── README.md              # This file
```
