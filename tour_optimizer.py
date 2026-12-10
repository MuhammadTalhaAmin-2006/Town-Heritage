# Town Heritage - local search to find the shortest order to visit many places
import random
import math
import time
from route_search import ucs, route_distance


# Syed Abdul Ghani (BSAI25060)
walk_cache = {}


# Shortest walking distance between two places (UCS), saved in a cache so it is computed once
def walk(a, b):
    if a == b:
        return 0
    if (a, b) not in walk_cache:
        path, explored = ucs(a, b)
        if path is None:
            walk_cache[(a, b)] = 99999
        else:
            walk_cache[(a, b)] = route_distance(path)
    return walk_cache[(a, b)]


# Total walking distance of a tour that visits places in the given order
def tour_length(order):
    total = 0
    for i in range(len(order) - 1):
        total = total + walk(order[i], order[i + 1])
    return total


# Greedy tour: always walk to the closest place not visited yet
def nearest_neighbour(start, places):
    order = [start]
    left = []
    for p in places:
        if p != start:
            left.append(p)
    while len(left) > 0:
        current = order[-1]
        closest = left[0]
        for p in left:
            if walk(current, p) < walk(current, closest):
                closest = p
        order.append(closest)
        left.remove(closest)
    return order


# A random tour that keeps the start place first
def random_order(start, places):
    rest = []
    for p in places:
        if p != start:
            rest.append(p)
    random.shuffle(rest)
    return [start] + rest


# Neighbour move for local search: reverse a random part of the tour (2-opt)
def reverse_part(order):
    new_order = order[:]
    i = random.randint(1, len(order) - 2)
    j = random.randint(i + 1, len(order) - 1)
    new_order[i:j + 1] = reversed(new_order[i:j + 1])
    return new_order


# Hill climbing with 2-opt: keep reversing parts while the tour gets shorter; stops at a local minimum
def hill_climbing(order):
    best = order[:]
    best_len = tour_length(best)
    improved = True
    while improved:
        improved = False
        for i in range(1, len(best) - 1):
            for j in range(i + 1, len(best)):
                new_order = best[:]
                new_order[i:j + 1] = reversed(new_order[i:j + 1])
                new_len = tour_length(new_order)
                if new_len < best_len:
                    best = new_order
                    best_len = new_len
                    improved = True
    return best


# Simulated annealing: like hill climbing but sometimes accepts a worse tour to escape local minima
def simulated_annealing(order, t=1000, alpha=0.995, t_min=1):
    current = order[:]
    current_len = tour_length(current)
    best = current[:]
    best_len = current_len
    if len(order) < 3:
        return best
    while t > t_min:
        new_order = reverse_part(current)
        new_len = tour_length(new_order)
        delta = new_len - current_len
        # always accept a shorter tour; accept a longer one with probability e^(-delta / t)
        if delta < 0 or random.random() < math.exp(-delta / t):
            current = new_order
            current_len = new_len
            if current_len < best_len:
                best = current[:]
                best_len = current_len
        # cool down slowly
        t = alpha * t
    return best


# Run NN once and HC/SA 30 times from random orders; return average length, best length and time
def compare_tours(start, places, runs=30):
    for a in places:
        for b in places:
            walk(a, b)
    t0 = time.perf_counter()
    nn = tour_length(nearest_neighbour(start, places))
    nn_ms = (time.perf_counter() - t0) * 1000
    hc_total = 0
    sa_total = 0
    hc_ms = 0
    sa_ms = 0
    hc_best = None
    sa_best = None
    for r in range(runs):
        random.seed(r)
        t0 = time.perf_counter()
        hc = tour_length(hill_climbing(random_order(start, places)))
        hc_ms = hc_ms + (time.perf_counter() - t0) * 1000
        t0 = time.perf_counter()
        sa = tour_length(simulated_annealing(random_order(start, places)))
        sa_ms = sa_ms + (time.perf_counter() - t0) * 1000
        hc_total = hc_total + hc
        sa_total = sa_total + sa
        if hc_best is None or hc < hc_best:
            hc_best = hc
        if sa_best is None or sa < sa_best:
            sa_best = sa
    return {
        "Nearest Neighbour": [nn, nn, nn_ms],
        "Hill Climbing": [hc_total / runs, hc_best, hc_ms / runs],
        "Simulated Annealing": [sa_total / runs, sa_best, sa_ms / runs],
    }


# Best tour we can find: start with NN, improve with HC, then try SA
def best_order(start, places):
    order = nearest_neighbour(start, places)
    order = hill_climbing(order)
    order2 = simulated_annealing(order)
    if tour_length(order2) < tour_length(order):
        order = order2
    return order
