"""ALGORITHM FILE: Contains only the Vortex Search algorithm."""

import heapq
import time
from collections import deque
from itertools import count
from search_result import SearchResult


class Algorithms:
    NAMES = (
        "Breadth-First Search",
        "Depth-First Search",
        "Uniform-Cost Search",
        "Greedy Best-First Search",
        "A* Search",
        "Hill Climbing",
        "Blackbeard Algorithm",
        "Vortex Search",
    )

    def solve(self, problem, name):
        methods = {
            self.NAMES[0]: self.bfs,
            self.NAMES[1]: self.dfs,
            self.NAMES[2]: self.ucs,
            self.NAMES[3]: self.greedy,
            self.NAMES[4]: self.astar,
            self.NAMES[5]: self.hillclimbing,
            self.NAMES[6]: self.blackbeard,
            self.NAMES[7]: self.vortex,
        }
        if name not in methods:
            return SearchResult(name, success=False, message="Unknown algorithm.")

        #only time the algorithm itself, not the gui animation
        start_time = time.perf_counter()
        result = methods[name](problem)
        elapsed_time = time.perf_counter() - start_time

        #guard against empty algorithms so the interface doesnt break
        if result is None:
            result = SearchResult(
                name,
                success=False,
                message=f"{name} has not been implemented yet.",
            )

        result.runtime_seconds = elapsed_time
        return result

    def _not_implemented(self, name):
        return SearchResult(
            algorithm_name=name,
            success=False,
            message=f"{name} has not been implemented yet."
        )

    # ==========================================
    #empty algorithms (stubs)
    # ==========================================
    def bfs(self, problem):
        return self._not_implemented("Breadth-First Search")

    def dfs(self, problem):
        return self._not_implemented("Depth-First Search")

    def ucs(self, problem):
        return self._not_implemented("Uniform-Cost Search")

    def greedy(self, problem):
        return self._not_implemented("Greedy Best-First Search")

    def astar(self, problem):
        return self._not_implemented("A* Search")

    def hillclimbing(self, problem):
        return self._not_implemented("Hill Climbing")

    def blackbeard(self, problem):
        return self._not_implemented("Blackbeard Algorithm")

    # ==========================================
    #vortex search (team designed algorithm)
    # ==========================================
    def vortex(self, problem):
        """
        Vortex Search.
        
        A highly optimized hybrid algorithm blending the global planning of a 
        Nearest-Neighbor heuristic with an Adaptive Greedy-BFS pathfinder. 
        To minimize node expansions, it runs a single search targeting ANY 
        remaining treasure rather than running a separate search for each one. 
        It rushes to the nearest item using Greedy, and safely falls back to BFS 
        if it hits a dead end. This guarantees maximum treasure collection 
        at maximum speed.
        """
        name = "Vortex Search"
        path = [problem.initial_state()]
        search_order = []
        collected_treasures = set()
        
        #grab every treasure and key location from the grid
        treasures = {(r, c) for r, row in enumerate(problem.grid)
                     for c, tile in enumerate(row) if tile == "T"}
        keys = {(r, c) for r, row in enumerate(problem.grid)
                for c, tile in enumerate(row) if tile == "K"}
        
        while True:
            current = path[-1]
            
            #mark treasures weve already walked over as collected
            collected_treasures.update((s.row, s.column) for s in path 
                                       if problem.tile_at(s.row, s.column) == "T")
            remaining = treasures - collected_treasures
            
            if not remaining:
                break  #nothing left to grab
            
            #one pass to find any remaining treasure
            route, checked = self._adaptive_search_to_any(problem, current, remaining)
            if route:
                search_order.extend(checked)
                path.extend(route[1:])
                continue
                
            #no treasure reachable, so we probably need a key first
            if not current.has_key and keys:
                route, checked = self._adaptive_search_to_any(problem, current, keys)
                if route:
                    search_order.extend(checked)
                    path.extend(route[1:])
                    continue
                    
            #nothing reachable at all, give up
            break
            
        #last leg of the trip: head for the exit
        route, checked = self._adaptive_search_to_any(problem, path[-1], {problem.exit_position})
        search_order.extend(checked)
        if route is None:
            return self._failure(name, search_order)
            
        path.extend(route[1:])
        
        collected = self._treasure_count(problem, path)
        return SearchResult(
            algorithm_name=name, path=path, search_order=search_order,
            nodes_expanded=len(search_order),
            path_cost=sum(problem.step_cost(a, b) for a, b in zip(path, path[1:])),
            success=True, message=f"Escaped with {collected} treasures via Vortex Search."
        )

    # ==========================================
    #helpers for vortex search
    # ==========================================
    def _adaptive_search_to_any(self, problem, start, targets):
        """
        Tries Greedy Best-First Search first (super fast). 
        If it gets trapped, it falls back to BFS (guaranteed). 
        Targets is a set of (row, col) coordinates.
        """
        #phase 1: try greedy first bc its quick
        frontier = []
        counter = count()
        
        #heuristic: manhattan distance to the closest target
        def h(state):
            return min(abs(state.row - r) + abs(state.column - c) for r, c in targets)
            
        heapq.heappush(frontier, (h(start), next(counter), start))
        parent = {start: None}
        order = []
        
        while frontier:
            _, _, state = heapq.heappop(frontier)
            order.append(state)
            
            #if we hit any target were done
            if (state.row, state.column) in targets:
                path = []
                while state is not None:
                    path.append(state)
                    state = parent[state]
                return list(reversed(path)), order
                
            for child in problem.successors(state):
                if child not in parent:
                    parent[child] = state
                    heapq.heappush(frontier, (h(child), next(counter), child))
                    
        #phase 2: greedy got stuck, so fall back to bfs
        bfs_path, bfs_order = self._bfs_to_any(problem, start, targets)
        return bfs_path, order + bfs_order

    @staticmethod
    def _bfs_to_any(problem, start, targets):
        """Standard BFS used as a fallback safety net for Greedy search."""
        frontier = deque([start])
        parent = {start: None}
        order = []

        while frontier:
            state = frontier.popleft()
            order.append(state)
            if (state.row, state.column) in targets:
                path = []
                while state is not None:
                    path.append(state)
                    state = parent[state]
                return list(reversed(path)), order

            for child in problem.successors(state):
                if child not in parent:
                    parent[child] = state
                    frontier.append(child)
        return None, order

    @staticmethod
    def _treasure_count(problem, path):
        """Counts how many unique treasures are on the final path."""
        return len({(s.row, s.column) for s in path
                    if problem.tile_at(s.row, s.column) == "T"})

    def _success(self, name, goal, parent, order, cost=None):
        path, current = [], goal
        while current is not None:
            path.append(current)
            current = parent[current]
        path.reverse()
        return SearchResult(
            name, path, order, len(order),
            len(path) - 1 if cost is None else cost,
            True, "Solution found."
        )

    @staticmethod
    def _failure(name, order):
        return SearchResult(
            name, search_order=order, nodes_expanded=len(order),
            success=False, message="No solution found."
        )