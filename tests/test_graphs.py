import random
import pytest
from algobench import graphs as G

INF = float("inf")


def floyd_hops(adj):
    n = len(adj)
    d = [[INF] * n for _ in range(n)]
    for u in range(n):
        d[u][u] = 0
        for v, _ in adj[u]:
            d[u][v] = 1
    for k in range(n):
        for i in range(n):
            for j in range(n):
                if d[i][k] + d[k][j] < d[i][j]:
                    d[i][j] = d[i][k] + d[k][j]
    return d


def bellman_ford(adj, s):
    dist = [INF] * len(adj)
    dist[s] = 0.0
    for _ in range(len(adj) - 1):
        for u in range(len(adj)):
            for v, w in adj[u]:
                if dist[u] + w < dist[v]:
                    dist[v] = dist[u] + w
    return dist


def path_graph(n):
    adj = [[] for _ in range(n)]
    for i in range(n - 1):
        adj[i].append((i + 1, 1.0))
        adj[i + 1].append((i, 1.0))
    return adj


def test_path_graph():
    g = path_graph(10)
    assert G.bfs_distances(g, 0) == list(range(10))
    assert G.diameter_exact(g) == 9
    assert G.diameter_double_sweep(g) == 9


def test_generator_shape():
    rng = random.Random(1)
    g = G.random_connected_graph(60, 150, rng)
    assert sum(len(a) for a in g) == 2 * 150
    assert min(G.bfs_distances(g, 0)) >= 0  # connected
    with pytest.raises(ValueError):
        G.random_connected_graph(10, 5, rng)


def test_dijkstra_matches_bellman_ford():
    rng = random.Random(2)
    for _ in range(30):
        n = rng.randint(2, 25)
        g = G.random_connected_graph(n, rng.randint(n - 1, min(n * (n - 1) // 2, 3 * n)), rng)
        a, b = G.dijkstra(g, 0), bellman_ford(g, 0)
        assert all(abs(x - y) < 1e-9 for x, y in zip(a, b))


def test_diameter_matches_floyd_warshall():
    rng = random.Random(3)
    for _ in range(30):
        n = rng.randint(2, 20)
        g = G.random_connected_graph(n, rng.randint(n - 1, min(n * (n - 1) // 2, 3 * n)), rng)
        assert G.diameter_exact(g) == max(max(row) for row in floyd_hops(g))


def test_double_sweep_exact_on_trees_and_never_overestimates():
    rng = random.Random(4)
    for _ in range(100):
        n = rng.randint(2, 60)
        t = G.random_tree(n, rng)
        assert G.diameter_double_sweep(t) == G.diameter_exact(t)
        h = G.random_connected_graph(n, min(n * (n - 1) // 2, 2 * n), rng)
        assert G.diameter_double_sweep(h) <= G.diameter_exact(h)
