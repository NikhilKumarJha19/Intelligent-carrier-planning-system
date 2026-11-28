import unittest
from main import Parcel, sort_parcels, knapsack, dijkstra, reconstruct_path, nearest_neighbor_tsp

class CourierTests(unittest.TestCase):
    def setUp(self):
        self.parcels = [
            Parcel("A", "X", 4, 2, "2026-12-02", 30),
            Parcel("B", "Y", 3, 1, "2026-12-01", 50),
            Parcel("C", "Z", 5, 3, "2026-12-03", 40),
        ]
    def test_priority_sort(self):
        result = sort_parcels(self.parcels)
        self.assertEqual([p.parcel_id for p in result], ["B", "A", "C"])
    def test_knapsack_capacity_and_value(self):
        chosen, value = knapsack(self.parcels, 7)
        self.assertLessEqual(sum(p.weight for p in chosen), 7)
        self.assertEqual(value, 80) # B + C (3+5 exceeds 7), optimum B+A = 80
    def test_dijkstra(self):
        graph = {"A": {"B": 4, "C": 10}, "B": {"A": 4, "C": 2}, "C": {"A": 10, "B": 2}}
        dist, prev = dijkstra(graph, "A")
        self.assertEqual(dist["C"], 6)
        self.assertEqual(reconstruct_path(prev, "C"), ["A", "B", "C"])
    def test_nearest_neighbor(self):
        matrix = {"A": {"A":0, "B":2, "C":5}, "B":{"A":2,"B":0,"C":3}, "C":{"A":5,"B":3,"C":0}}
        route, length = nearest_neighbor_tsp(matrix, "A")
        self.assertEqual(route, ["A", "B", "C", "A"])
        self.assertEqual(length, 10)

if __name__ == "__main__":
    unittest.main()
