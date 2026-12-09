from collections import deque
from graph_lib import AbstractGraph


def weighted_pagerank(
    graph: AbstractGraph,
    damping: float = 0.85,
    max_iter: int = 100,
    tol: float = 1e-8,
) -> list[float]:
    """
    Calcula o PageRank direcionado e ponderado usando apenas a interface AbstractGraph.
    """
    n = graph.getVertexCount()
    if n == 0:
        return []

    out_weight_sum = [0.0] * n
    adjacency: list[list[tuple[int, float]]] = [[] for _ in range(n)]

    for u in range(n):
        total_w = 0.0
        for v in range(n):
            if graph.hasEdge(u, v):
                w = graph.getEdgeWeight(u, v)
                adjacency[u].append((v, w))
                total_w += w
        out_weight_sum[u] = total_w

    rank = [1.0 / n] * n
    base_teleport = (1.0 - damping) / n

    for _ in range(max_iter):
        new_rank = [base_teleport] * n
        dangling_mass = sum(rank[u] for u in range(n) if out_weight_sum[u] == 0.0)
        dangling_share = damping * (dangling_mass / n)

        for v in range(n):
            new_rank[v] += dangling_share

        for u in range(n):
            if out_weight_sum[u] > 0.0:
                for v, w in adjacency[u]:
                    new_rank[v] += damping * rank[u] * (w / out_weight_sum[u])

        diff = sum(abs(new_rank[i] - rank[i]) for i in range(n))
        rank = new_rank
        if diff < tol:
            break

    return rank


def brandes_betweenness_centrality(
    graph: AbstractGraph,
    normalized: bool = True,
) -> list[float]:
    """
    Algoritmo de Brandes (2001) para Centralidade de Intermediação em grafos direcionados,
    operando exclusivamente sobre a interface AbstractGraph.
    """
    n = graph.getVertexCount()
    betweenness = [0.0] * n

    neighbors: list[list[int]] = [
        [v for v in range(n) if graph.hasEdge(u, v)] for u in range(n)
    ]

    for s in range(n):
        stack: list[int] = []
        predecessors: list[list[int]] = [[] for _ in range(n)]
        sigma = [0.0] * n
        sigma[s] = 1.0
        dist = [-1] * n
        dist[s] = 0

        queue = deque([s])
        while queue:
            v = queue.popleft()
            stack.append(v)
            for w in neighbors[v]:
                if dist[w] < 0:
                    queue.append(w)
                    dist[w] = dist[v] + 1
                if dist[w] == dist[v] + 1:
                    sigma[w] += sigma[v]
                    predecessors[w].append(v)

        delta = [0.0] * n
        while stack:
            w = stack.pop()
            for v in predecessors[w]:
                if sigma[w] > 0:
                    delta[v] += (sigma[v] / sigma[w]) * (1.0 + delta[w])
            if w != s:
                betweenness[w] += delta[w]

    if normalized and n > 2:
        scale = 1.0 / ((n - 1) * (n - 2))
        betweenness = [b * scale for b in betweenness]

    return betweenness


def top_k_users(
    scores: list[float],
    id_to_user: dict[int, str],
    k: int = 10,
) -> list[tuple[str, float]]:
    """Retorna os top-k usuários ordenados pela métrica decrescente."""
    ranked = sorted(
        ((id_to_user.get(i, str(i)), score) for i, score in enumerate(scores)),
        key=lambda item: item[1],
        reverse=True,
    )
    return ranked[:k]