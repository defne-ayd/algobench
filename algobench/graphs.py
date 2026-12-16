"""Graph generators and algorithms: BFS, Dijkstra and two diameter algorithms.

A graph is an adjacency list: adj[u] is a list of (v, weight) pairs, with nodes
numbered 0..n-1. Graphs are undirected and connected."""
from __future__ import annotations
import heapq
import random
from collections import deque
from typing import List, Tuple

Adj = List[List[Tuple[int, float]]]


def random_tree(n: int, rng: random.Random) -> Adj:
    """Random recursive tree: node i attaches to a uniformly random earlier node."""
    adj: Adj = [[] for _ in range(n)]
    for i in range(1, n):
        p = rng.randrange(i)
        w = rng.uniform(1, 10)
        adj[i].append((p, w))
        adj[p].append((i, w))
    return adj


def random_connected_graph(n: int, m: int, rng: random.Random) -> Adj:
    """Random tree plus (m - n + 1) extra random edges. Requires n-1 <= m <= n(n-1)/2."""
    if not (n - 1 <= m <= n * (n - 1) // 2):
        raise ValueError("m must be between n-1 and n(n-1)/2")
    adj = random_tree(n, rng)
    seen = {(min(u, v), max(u, v)) for u in range(n) for v, _ in adj[u]}
    while len(seen) < m:
        u, v = rng.randrange(n), rng.randrange(n)
        if u == v:
            continue
        key = (min(u, v), max(u, v))
        if key in seen:
            continue
        seen.add(key)
        w = rng.uniform(1, 10)
        adj[u].append((v, w))
        adj[v].append((u, w))
    return adj


def bfs_distances(adj: Adj, source: int) -> List[int]:
    """Hop distances from source (weights ignored). O(n + m)."""
    dist = [-1] * len(adj)
    dist[source] = 0
    q = deque([source])
    while q:
        u = q.popleft()
        for v, _ in adj[u]:
            if dist[v] < 0:
                dist[v] = dist[u] + 1
                q.append(v)
    return dist


def dijkstra(adj: Adj, source: int) -> List[float]:
    """Weighted shortest paths with a binary heap. O(m log n)."""
    inf = float("inf")
    dist = [inf] * len(adj)
    dist[source] = 0.0
    heap = [(0.0, source)]
    while heap:
        d, u = heapq.heappop(heap)
        if d > dist[u]:
            continue
        for v, w in adj[u]:
            nd = d + w
            if nd < dist[v]:
                dist[v] = nd
                heapq.heappush(heap, (nd, v))
    return dist


def diameter_exact(adj: Adj) -> int:
    """Exact hop diameter: BFS from every node. O(n (n + m))."""
    return max(max(bfs_distances(adj, s)) for s in range(len(adj)))


def diameter_double_sweep(adj: Adj) -> int:
    """Double-sweep heuristic: BFS from node 0, then BFS from the farthest node
    found. O(n + m). Always a lower bound; exact on trees, not always on general graphs."""
    d0 = bfs_distances(adj, 0)
    u = max(range(len(adj)), key=d0.__getitem__)
    return max(bfs_distances(adj, u))
