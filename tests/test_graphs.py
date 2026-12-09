import os
import tempfile
import unittest
from graph_lib import AdjacencyMatrixGraph, AdjacencyListGraph


class BaseGraphTests:
    GraphClass = None

    def setUp(self):
        self.g = self.GraphClass(4)

    def test_initial_state(self):
        self.assertEqual(self.g.getVertexCount(), 4)
        self.assertEqual(self.g.getEdgeCount(), 0)
        self.assertTrue(self.g.isEmptyGraph())
        self.assertFalse(self.g.isCompleteGraph())
        self.assertFalse(self.g.isConnected())

    def test_add_and_remove_edges_idempotency(self):
        self.g.addEdge(0, 1)
        self.g.addEdge(0, 1)
        self.assertEqual(self.g.getEdgeCount(), 1)
        self.assertTrue(self.g.hasEdge(0, 1))
        self.assertFalse(self.g.hasEdge(1, 0))

        self.g.removeEdge(0, 1)
        self.g.removeEdge(0, 1)
        self.assertEqual(self.g.getEdgeCount(), 0)
        self.assertFalse(self.g.hasEdge(0, 1))

    def test_no_self_loops(self):
        with self.assertRaises(ValueError):
            self.g.addEdge(2, 2)

    def test_invalid_indices(self):
        with self.assertRaises(IndexError):
            self.g.addEdge(-1, 2)
        with self.assertRaises(IndexError):
            self.g.hasEdge(0, 4)
        with self.assertRaises(IndexError):
            self.g.getVertexWeight(10)

    def test_relations_and_degrees(self):
        self.g.addEdge(0, 1)
        self.g.addEdge(0, 2)
        self.g.addEdge(3, 1)

        self.assertTrue(self.g.isSuccessor(0, 1))
        self.assertTrue(self.g.isPredecessor(0, 1))
        self.assertTrue(self.g.isDivergent(0, 1, 0, 2))
        self.assertFalse(self.g.isDivergent(0, 1, 3, 1))
        self.assertTrue(self.g.isConvergent(0, 1, 3, 1))
        self.assertTrue(self.g.isIncident(0, 1, 0))
        self.assertTrue(self.g.isIncident(0, 1, 1))
        self.assertFalse(self.g.isIncident(0, 1, 2))

        self.assertEqual(self.g.getVertexOutDegree(0), 2)
        self.assertEqual(self.g.getVertexInDegree(0), 0)
        self.assertEqual(self.g.getVertexInDegree(1), 2)

    def test_weights_and_exceptions(self):
        self.assertEqual(self.g.getVertexWeight(0), 0.0)
        self.g.setVertexWeight(0, 4.5)
        self.assertEqual(self.g.getVertexWeight(0), 4.5)

        with self.assertRaises(ValueError):
            self.g.getEdgeWeight(0, 1)
        with self.assertRaises(ValueError):
            self.g.setEdgeWeight(0, 1, 2.0)

        self.g.addEdge(0, 1)
        self.assertEqual(self.g.getEdgeWeight(0, 1), 1.0)
        self.g.setEdgeWeight(0, 1, 3.75)
        self.assertEqual(self.g.getEdgeWeight(0, 1), 3.75)

    def test_connectivity_and_completeness(self):
        self.g.addEdge(0, 1)
        self.g.addEdge(2, 1)
        self.g.addEdge(2, 3)
        self.assertTrue(self.g.isConnected())

        for u in range(4):
            for v in range(4):
                if u != v:
                    self.g.addEdge(u, v)
        self.assertTrue(self.g.isCompleteGraph())
        self.assertEqual(self.g.getEdgeCount(), 12)

    def test_gephi_export(self):
        self.g.setVertexWeight(0, 2.5)
        self.g.addEdge(0, 1)
        self.g.setEdgeWeight(0, 1, 5.0)
        with tempfile.NamedTemporaryFile(suffix=".gexf", delete=False) as tmp:
            path = tmp.name
        try:
            self.g.exportToGEPHI(path)
            with open(path, "r", encoding="utf-8") as f:
                content = f.read()
            self.assertIn('defaultedgetype="directed"', content)
            self.assertIn('source="0" target="1" weight="5.0"', content)
        finally:
            if os.path.exists(path):
                os.remove(path)


class TestAdjacencyMatrixGraph(BaseGraphTests, unittest.TestCase):
    GraphClass = AdjacencyMatrixGraph


class TestAdjacencyListGraph(BaseGraphTests, unittest.TestCase):
    GraphClass = AdjacencyListGraph


if __name__ == "__main__":
    unittest.main()