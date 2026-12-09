# Town Heritage - graph search (BFS, UCS, A*) to find walking routes
import heapq
import time
from places_data import get_neighbors, straight_line


# Talha Amin (BSAI25048)
explored_order = []


# Total walking distance of a route in metres
def route_distance(route):
    if route is None:
        return 0
    total = 0
    for i in range(len(route) - 1):
        total = total + get_neighbors(route[i])[route[i + 1]]
    return total


# Breadth-First Search: finds the route with the fewest road segments (not the shortest walk)
def bfs(start, goal):
    explored_order.clear()
    queue = [[start]]
    visited = {start}
    explored = 0
    while len(queue) > 0:
        # take the oldest path from the queue (first in, first out)
        path = queue.pop(0)
        place = path[-1]
        explored = explored + 1
        explored_order.append(place)
        if place == goal:
            return path, explored
        for n in get_neighbors(place):
            if n not in visited:
                visited.add(n)
                queue.append(path + [n])
    return None, explored


# Uniform Cost Search (Dijkstra): always expands the cheapest path first, so it finds the shortest walk
def ucs(start, goal):
    explored_order.clear()
    frontier = [[0, [start]]]
    done = set()
    explored = 0
    while len(frontier) > 0:
        # take the cheapest path so far
        cost, path = heapq.heappop(frontier)
        place = path[-1]
        if place in done:
            continue
        done.add(place)
        explored = explored + 1
        explored_order.append(place)
        if place == goal:
            return path, explored
        for n, d in get_neighbors(place).items():
            if n not in done:
                heapq.heappush(frontier, [cost + d, path + [n]])
    return None, explored


# A* search: f = g + h, with h = straight-line distance to the goal, so it finds the shortest walk with fewer expansions
def a_star(start, goal):
    explored_order.clear()
    frontier = [[straight_line(start, goal), 0, [start]]]
    done = set()
    explored = 0
    while len(frontier) > 0:
        # take the path with the smallest f = g + h
        f, cost, path = heapq.heappop(frontier)
        place = path[-1]
        if place in done:
            continue
        done.add(place)
        explored = explored + 1
        explored_order.append(place)
        if place == goal:
            return path, explored
        for n, d in get_neighbors(place).items():
            if n not in done:
                new_cost = cost + d
                # f = cost so far (g) + straight-line distance to the goal (h)
                heapq.heappush(frontier, [new_cost + straight_line(n, goal), new_cost, path + [n]])
    return None, explored


# Run BFS, UCS and A* on the same trip and record distance, steps, nodes expanded and time
def compare_search(start, goal):
    results = []
    for name, method in [["BFS", bfs], ["UCS", ucs], ["A*", a_star]]:
        t0 = time.perf_counter()
        path, explored = method(start, goal)
        ms = (time.perf_counter() - t0) * 1000
        if path is None:
            path = [start]
        results.append({"method": name, "path": path, "explored": explored,
                        "distance": route_distance(path), "stops": len(path) - 1, "time_ms": ms})
    return results
