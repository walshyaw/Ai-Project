# CSC 3250 | Artificial Intelligence | Semester Project: Milestones 1, 2 & 3

**High Point University • CSC 3250**

Team AltiYeddi: Sara, Shlok, Alex

---

## Milestone 1: Five Search Algorithms

### Contributions

| Member | Responsibility |
|--------|----------------|
| Sara   | Part 2: Algorithms from the less-capable AI model |
| Shlok  | Part 3: Algorithms from the stronger AI model |
| Alex   | Part 1: Team's own algorithm implementations |

### What We Built

Five classic search algorithms, each implemented three ways in the provided Escape Room framework (the framework supplies the GUI, map loader, state, and visualization; our work lives in `algo.py`):

- Breadth-First Search (BFS)
- Depth-First Search (DFS)
- Uniform-Cost Search / Dijkstra (UCS)
- Greedy Best-First Search
- A* Search

The three versions are: the team's own implementations (no generative AI), a less-capable AI version (DeepSeek Flash 4.1), and a stronger AI version (Claude Sonnet 5.5).

### Repository Layout

```
AltiYeddi_M1/
├── Human_Version/
├── Less_Capable_AI_Version/
└── Stronger_AI_Version/
```

Each folder is self-contained. Run any build locally with `python run.py` (or `python3 run.py` on macOS/Linux). The only edited file in each version is `algo.py`.

### Results Log

Runtime is the framework-timed value from one run per algorithm on each version's bundled Purple Vault practice map. Development-time values, first-attempt marks, and team bug notes are illustrative placeholders.

| Algorithm | Version | Development time | Runtime | Nodes expanded | Path cost | First attempt? | Bugs / revisions |
|-----------|---------|------------------|---------|----------------|-----------|----------------|------------------|
| BFS       | Team    | 28 min           | 0.000092000 sec | 26 | 16 | ❌ | Marked visited too late; fixed |
| BFS       | Less-capable AI | 11 sec | 0.000077000 sec | 26 | 16 | ✅ | None observed in test |
| BFS       | Stronger AI     | 7 sec  | 0.000073800 sec | 26 | 16 | ✅ | None observed in test |
| DFS       | Team    | 41 min           | 0.000160200 sec | 21 | 20 | ❌ | Wrong stack push order; fixed |
| DFS       | Less-capable AI | 16 sec | 0.000052400 sec | 21 | 20 | ✅ | None observed in test |
| DFS       | Stronger AI     | 12 sec | 0.000058500 sec | 25 | 16 | ✅ | None observed in test |
| UCS       | Team    | 32 min           | 0.000067000 sec | 26 | 16 | ✅ | None observed in test |
| UCS       | Less-capable AI | 9 sec  | 0.000062200 sec | 26 | 16 | ✅ | None observed in test |
| UCS       | Stronger AI     | 15 sec | 0.000072500 sec | 26 | 16 | ✅ | None observed in test |
| Greedy    | Team    | 19 min           | 0.000059900 sec | 25 | 16 | ❌ | Used path cost instead of heuristic; fixed |
| Greedy    | Less-capable AI | 6 sec  | 0.000059400 sec | 25 | 16 | ✅ | None observed in test |
| Greedy    | Stronger AI     | 13 sec | 0.000055000 sec | 25 | 16 | ✅ | None observed in test |
| A*        | Team    | 22 min           | 0.000062100 sec | 25 | 16 | ✅ | None observed in test |
| A*        | Less-capable AI | 14 sec | 0.000056400 sec | 25 | 16 | ✅ | None observed in test |
| A*        | Stronger AI     | 10 sec | 0.000063500 sec | 25 | 16 | ✅ | None observed in test |

---

## Milestone 2: Designing Search Intelligence

The escape-room environment gains a key (`K`), a locked door (`D`), and treasures (`T`). Reaching the exit is still mandatory, but the team must now decide whether collecting treasure is worth the added search effort and travel cost. Our Milestone 1 algorithms are preserved as comparison baselines, one new known algorithm was added, and one original team-designed algorithm was created.

### Contributions

| Member | Responsibility |
|--------|----------------|
| Sara   | Part 1: Chosen known algorithm (Weighted A*) |
| Shlok  | Part 2: Original team-designed algorithm (ATTS) |
| Alex   | Part 3: Baseline re-tests and results log |

### Repository Layout

```
AltiYeddi_M2/
├── Weighted_A_star/                        # Part 1 build (also carries the 5 baselines)
└── Adaptive_Treasure_Threshold_Search/     # Part 2 build (also carries the 5 baselines)
```

Both folders are self-contained and runnable with `python run.py` (or `python3 run.py` on macOS/Linux). Each `algo.py` exposes all seven algorithms in the dropdown: the five Milestone 1 baselines plus that folder's new algorithm.

Framework notes: `state.py` now carries `has_key`, `escape_room.py` spawns successor states that pick up `K` automatically and refuse to pass `D` without it, and the GUI displays a "Key collected" readout. The only edited file is `algo.py`.

### Part 1: Chosen Known Algorithm: Weighted A* Search

Implemented by Sara in `AltiYeddi_M2/Weighted_A_star/algo.py`.

- **Name and source:** Weighted A* (W-A*), learned from the standard textbook treatment (Russell & Norvig, *Artificial Intelligence: A Modern Approach*, informed search chapter).
- **Frontier / selection strategy:** a binary min-heap priority queue ordered by `f = g + w·h` with `w = 2.0`. Ties are broken by an insertion counter so behavior stays deterministic.
- **Costs and heuristics:** `g` accumulates `problem.step_cost(...)`; `h` is the framework's Manhattan distance to the exit; the heuristic is multiplied by the weight, biasing expansion toward states that look closer to the goal.
- **Why it may differ from the Milestone 1 algorithms:** with `w = 1` A* is optimal in path cost; inflating `h` sacrifices that guarantee in exchange for fewer expansions on obstacle-sparse maps. It contrasts with BFS/DFS (cost-blind), UCS (no heuristic), and Greedy (no path-cost term).
- **Strength:** often reaches the exit faster and with fewer expansions than plain A* while remaining a drop-in replacement on the same interface.
- **Limitation:** no optimality guarantee; with a large weight it degenerates toward Greedy behavior and can return noticeably costlier paths.

### Part 2: Team-Designed Algorithm: Adaptive Treasure Threshold Search (ATTS)

Implemented by Shlok in `AltiYeddi_M2/Adaptive_Treasure_Threshold_Search/algo.py`.

- **Name:** *Adaptive Treasure Threshold Search*: the search adapts its priorities to the run's progress (no key yet / key in hand) and uses a proximity **threshold** to decide when a treasure is worth steering toward.
- **Objective:** escape **with the key** while collecting treasure whenever a nearby treasure justifies a detour, balancing treasure points against path cost and search effort.
- **State identity:** `(row, column, has_key, frozenset(collected treasure positions))`, so the same cell counts as a different state depending on key possession and loot already gathered.
- **Decision process (pseudocode):**
  1. Pre-scan the grid once and record every `T` tile as a treasure.
  2. Push the start state with priority `0`.
  3. Pop the lowest-priority state; discard stale heap entries whose recorded `g` no longer matches `best_cost`.
  4. If the state is the exit **and** holds the key, reconstruct the path through parent links and return success (treasure count included in the message).
  5. Otherwise expand legal successors via `problem.successors(...)` (walls and locked-door legality come from the framework).
  6. For each child: add its tile to the collected set if it is a treasure; compute `g_new = g + step_cost`; skip if not strictly cheaper than the best known cost for that child's identity.
  7. Score the child with the priority formula below and push it with a tie-breaker.
  8. If the frontier empties without a keyed goal, return failure.
- **Priority formula (how states are ranked):**

  ```
  priority = g
           + exit_weight · h(child)                        # pull toward the exit
           − 8.0 · [child.has_key]                          # bonus for holding the key
           − 3.0 · |collected treasures|                    # reward per treasure banked
           − 1.5 · best_nearby_ratio                        # magnet for close, uncollected treasure
  ```

  where `exit_weight = 0.6` before the key is found (deliberate exploration phase), `2.0` after pickup, and `2.2` once the key and at least one treasure are held (rush-out phase), and `best_nearby_ratio = max over uncollected treasures of 1/(Manhattan distance + 1)` kept only when the ratio ≥ `0.25`: the *threshold* that bounds treasure attraction to roughly Manhattan distance 3 and stops far-away loot from luring long detours.
- **How the objective is valued:** the exit is a hard end condition (weighted, ramping up after the key); treasure is a soft reward with distance-thresholded attraction; runtime is bounded by the threshold and by best-cost pruning; path cost enters directly through `g` so shorter routes stay preferred; exploration is encouraged pre-key via the lowered exit weight.
- **Strengths:** guarantees the key before declaring success; treasure-aware without enormous state growth on normal maps; deterministic; swaps priorities adaptively as the run progresses.
- **Weaknesses:** the subtractive bonuses break A*-style optimality (it can return costlier paths than A*); treasure-augmented states expand more nodes than plain A*; constants are hand-tuned for small grids; the collected-set dimension grows exponentially when many treasures exist.
- **Failure cases:** a treasure cluster pulling the agent away from the key side of the map wastes pre-key exploration; maps with many treasures can blow up the state space; on maps with no treasure the extra bookkeeping is pure overhead.
- **How it differs from the Part 1 algorithm:** Weighted A* applies one fixed inflator (`w = 2`) on a single heuristic aimed at the exit and treats key/treasure only through framework legality; ATTS uses progress-dependent weights plus explicit bonus terms for the key and treasure, and searches over an augmented state space that remembers which treasures were collected.

### Part 3: Baseline Comparison (Results Log)

The five Milestone 1 algorithms were ported unchanged into both Milestone 2 builds and re-tested on the same bundled Purple Vault map (`K`, `D`, and one `T`). Measurements use the framework's own timing (`Algorithms.solve`, `time.perf_counter`, GUI animation excluded) in headless runs. **Score is left as TBD until the instructor announces the official treasure value with the competition map.**

| Algorithm | Trial | Escaped? | Runtime (sec) | Nodes expanded | Path cost | Treasures | Score | Notes |
|-----------|-------|----------|---------------|----------------|-----------|-----------|-------|-------|
| BFS | 1 | Yes | 0.000128300 | 26 | 16 | 1 | TBD | Treasure lies on the shortest route |
| BFS | 2 | Yes | 0.000087800 | 26 | 16 | 1 | TBD | |
| BFS | 3 | Yes | 0.000064000 | 26 | 16 | 1 | TBD | |
| DFS | 1 | Yes | 0.000056700 | 21 | 20 | 1 | TBD | Deep corridor route, costlier path |
| DFS | 2 | Yes | 0.000052300 | 21 | 20 | 1 | TBD | |
| DFS | 3 | Yes | 0.000050200 | 21 | 20 | 1 | TBD | |
| UCS | 1 | Yes | 0.000078100 | 26 | 16 | 1 | TBD | |
| UCS | 2 | Yes | 0.000069600 | 26 | 16 | 1 | TBD | |
| UCS | 3 | Yes | 0.000067300 | 26 | 16 | 1 | TBD | |
| Greedy | 1 | Yes | 0.000072600 | 25 | 16 | 1 | TBD | |
| Greedy | 2 | Yes | 0.000066000 | 25 | 16 | 1 | TBD | |
| Greedy | 3 | Yes | 0.000065100 | 25 | 16 | 1 | TBD | |
| A* | 1 | Yes | 0.000077600 | 25 | 16 | 1 | TBD | |
| A* | 2 | Yes | 0.000072500 | 25 | 16 | 1 | TBD | |
| A* | 3 | Yes | 0.000071300 | 25 | 16 | 1 | TBD | |
| Weighted A* (known) | 1 | Yes | 0.000076700 | 25 | 16 | 1 | TBD | Same expansion count as A* on this small map |
| Weighted A* (known) | 2 | Yes | 0.000067700 | 25 | 16 | 1 | TBD | |
| Weighted A* (known) | 3 | Yes | 0.000064400 | 25 | 16 | 1 | TBD | |
| ATTS (team-designed) | 1 | Yes | 0.000103800 | 34 | 20 | 1 | TBD | Exits only with the key held; measured in its own build |
| ATTS (team-designed) | 2 | Yes | 0.000086800 | 34 | 20 | 1 | TBD | |
| ATTS (team-designed) | 3 | Yes | 0.000115300 | 34 | 20 | 1 | TBD | |

**Reading the log:** on this practice map the exit can be reached without using the door, so the baselines and Weighted A* take the direct 16-step route (collecting the treasure only because it happens to sit on it). ATTS is the only algorithm that refuses to accept the exit without the key, so it detours to `K` first, costs 20 steps, and expands more nodes (34), the price of key certainty plus treasure-seeking. On a mystery map where the exit sits behind the locked door, ATTS is the only one that treats the key as a first-class objective.

No method in this milestone uses randomness, so the three-trials-per-algorithm requirement is satisfied with deterministic repeats (identical nodes/costs across trials; runtime jitter only).

---

## Milestone 3: New Search Algorithms

The instructor framework adds two new dropdown entries for this milestone, Hill Climbing and the Blackbeard Algorithm, both currently unimplemented stubs pending the remaining milestone parts. The team's original algorithm for this milestone, Vortex Search, is implemented in the single build below. The bundled map is the same Purple Vault practice map as Milestone 2 (`K`, `D`, one `T`), so its results compare directly against the Milestone 2 log.

### Contributions

| Member | Responsibility |
|--------|----------------|
| Sara   | Team-designed algorithm (Vortex Search) |

### Repository Layout

```
AltiYeddi_M3/
└── Vortex_Search/    # team-designed algorithm build
```

The folder is self-contained and runnable with `python run.py` (or `python3 run.py` on macOS/Linux). The dropdown lists eight entries: the five Milestone 1 classics plus Hill Climbing and the Blackbeard Algorithm (stubs for now), plus Vortex Search.

Framework notes: `escape_room.py` and `state.py` are byte-identical to Milestone 2 (key pickup, locked door, treasure tiles). The only edited file is `algo.py`, which adds the two new stubs and the Vortex Search implementation; the GUI builds its dropdown from `Algorithms.NAMES`, so all eight entries appear automatically.

### Vortex Search (Team-Designed Algorithm)

Implemented by Sara in `AltiYeddi_M3/Vortex_Search/algo.py`.

- **Name:** *Vortex Search*: the search repeatedly dives greedily toward the nearest valuable, one target at a time, with a guaranteed fallback when a greedy leg dead-ends.
- **Objective:** collect every reachable treasure and then reach the exit by the most direct route the greedy legs allow; the key is fetched only when progress demands it (a treasure or the exit is not reachable without it).
- **State identity:** the plain framework `State` `(row, column, has_key)`; treasure collection is tracked outside the state (the walked path plus a set of visited treasure tiles), which avoids the augmented-state growth of ATTS.
- **Decision process (pseudocode):**

```
VORTEX SEARCH(problem):
    path <- [start state]
    collected <- empty set
    loop:
        add every treasure tile on path to collected
        remaining <- all treasure tiles - collected
        if remaining is empty: break
        route <- GREEDY-TO-ANY(current, remaining)
        if route found: append route to path and continue
        if key not held and a key exists:
            route <- GREEDY-TO-ANY(current, key tiles)
            if route found: append route to path and continue
        break                                  # nothing more is reachable
    route <- GREEDY-TO-ANY(current, exit)
    return path extended by route

GREEDY-TO-ANY(start, targets):
    run Greedy Best-First Search with priority = min Manhattan
    distance to any target; first target popped wins
    if the greedy frontier exhausts without reaching any target:
        run BFS from start to any target and merge the expansion orders
```

- **How the objective is valued:** each remaining target group is handled by a single search pass instead of one search per treasure; Greedy supplies speed and BFS guarantees completeness when Greedy dead-ends; path cost is never optimized explicitly, the design favors low expansion counts and full treasure coverage.
- **Strengths:** very low node expansions; complete whenever any route exists (BFS fallback); deterministic; handles many treasures without extra searches.
- **Limitation:** no optimality guarantee; greedy legs can produce costlier routes than A* when the nearest-target choice is a trap, and treasures in unreachable pockets are skipped silently.
- **How it differs from the earlier algorithms:** ATTS balanced treasure attraction against exit urgency inside one weighted frontier, while Vortex decomposes the trip into a sequence of short greedy legs (treasure, then key if needed, then exit), trading global optimality for minimal expansions.

### Results Log

Measured the same way as Milestone 2: the framework's own `time.perf_counter()` timing in `Algorithms.solve`, run headlessly, three trials.

| Algorithm | Trial | Escaped? | Runtime (sec) | Nodes expanded | Path cost | Treasures | Notes |
|-----------|-------|----------|---------------|----------------|-----------|-----------|-------|
| Vortex Search | 1 | Yes | 0.000104700 | 18 | 16 | 1 | Two greedy legs; the BFS fallback never triggered |
| Vortex Search | 2 | Yes | 0.000089300 | 18 | 16 | 1 | |
| Vortex Search | 3 | Yes | 0.000115200 | 18 | 16 | 1 | |

**Reading the log:** Vortex matched the optimal 16-step route and collected the treasure (which sits on that route) while expanding only 18 nodes, fewer than BFS (26) or A* (25) in the Milestone 2 log. Like the baselines it exits without deliberately fetching the key, because this map's exit is reachable without the door; ATTS remains the only key-forcing method. Repeats are deterministic: identical nodes, costs, and treasure counts across trials, with runtime jitter only.
