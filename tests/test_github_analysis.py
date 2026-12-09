import unittest
from graph_lib import AdjacencyListGraph
from github_analysis import (
    CollaborationNetworkBuilder,
    weighted_pagerank,
    brandes_betweenness_centrality,
)


class TestGitHubAnalysis(unittest.TestCase):
    def setUp(self):
        self.sample_records = [
            {
                "number": 1,
                "title": "Bug na rota",
                "is_pr": False,
                "state": "closed",
                "author": "alice",
                "closed_by": "bob",
                "merged_by": None,
                "commenters": ["bob", "carol", "alice"],
                "reviewers": [],
            },
            {
                "number": 2,
                "title": "Fix bug na rota",
                "is_pr": True,
                "state": "closed",
                "author": "carol",
                "closed_by": "bob",
                "merged_by": "bob",
                "commenters": ["bob"],
                "reviewers": ["bob", "dave"],
            },
        ]

    def test_build_four_networks_and_weights(self):
        builder = CollaborationNetworkBuilder(self.sample_records)
        networks = builder.build_all_networks()

        self.assertEqual(
            set(networks.keys()),
            {"comments", "issue_closures", "pr_reviews_merges", "integrated"},
        )

        alice = builder.user_to_id["alice"]
        bob = builder.user_to_id["bob"]
        carol = builder.user_to_id["carol"]
        dave = builder.user_to_id["dave"]

        # Comentários: bob -> alice (1.0), carol -> alice (1.0), bob -> carol (1.0); sem laço alice -> alice
        g_comm = networks["comments"]
        self.assertFalse(g_comm.hasEdge(alice, alice))
        self.assertEqual(g_comm.getEdgeWeight(bob, alice), 1.0)
        self.assertEqual(g_comm.getEdgeWeight(carol, alice), 1.0)
        self.assertEqual(g_comm.getEdgeWeight(bob, carol), 1.0)

        # Fechamento de issue: bob -> alice (1.0)
        g_close = networks["issue_closures"]
        self.assertEqual(g_close.getEdgeCount(), 1)
        self.assertEqual(g_close.getEdgeWeight(bob, alice), 1.0)

        # Revisões e merges de PR: bob -> carol (1.0 review + 2.0 merge = 3.0), dave -> carol (1.0)
        g_rev = networks["pr_reviews_merges"]
        self.assertEqual(g_rev.getEdgeWeight(bob, carol), 3.0)
        self.assertEqual(g_rev.getEdgeWeight(dave, carol), 1.0)

        # Integrado: bob -> carol = 3.0 (comentário PR) + 4.0 (review) + 5.0 (merge) = 12.0
        g_int = networks["integrated"]
        self.assertEqual(g_int.getEdgeWeight(bob, carol), 12.0)

    def test_pagerank_sum_and_ranking(self):
        g = AdjacencyListGraph(3)
        # 0 -> 2 e 1 -> 2 (vértice 2 recebe maior prestígio)
        g.addEdge(0, 2)
        g.addEdge(1, 2)
        g.addEdge(2, 0)

        scores = weighted_pagerank(g)
        self.assertAlmostEqual(sum(scores), 1.0, places=6)
        self.assertGreater(scores[2], scores[0])
        self.assertGreater(scores[2], scores[1])

    def test_brandes_betweenness_bridge(self):
        # Caminho direcionado: 0 -> 1 -> 2 (vértice 1 é a única ponte)
        g = AdjacencyListGraph(3)
        g.addEdge(0, 1)
        g.addEdge(1, 2)

        bc = brandes_betweenness_centrality(g, normalized=True)
        self.assertAlmostEqual(bc[0], 0.0)
        self.assertAlmostEqual(bc[1], 0.5)
        self.assertAlmostEqual(bc[2], 0.0)


if __name__ == "__main__":
    unittest.main()