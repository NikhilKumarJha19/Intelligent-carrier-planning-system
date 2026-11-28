"""
Intelligent Courier Planning System
Algorithms: parcel sorting, 0/1 knapsack, Dijkstra, Nearest Neighbor TSP.
Run: python main.py
"""
from dataclasses import dataclass
from typing import Dict, List, Tuple, Optional
import csv
from pathlib import Path

@dataclass
class Parcel:
    parcel_id: str
    destination: str
    weight: int          # kg
    priority: int        # 1 = highest
    deadline: str
    value: int           # delivery value / benefit

def load_parcels(path: str = "data/parcels.csv") -> List[Parcel]:
    with open(path, newline="", encoding="utf-8") as f:
        return [Parcel(row["parcel_id"], row["destination"], int(row["weight"]),
                       int(row["priority"]), row["deadline"], int(row["value"]))
                for row in csv.DictReader(f)]

def load_graph(path: str = "data/roads.csv") -> Dict[str, Dict[str, int]]:
    graph: Dict[str, Dict[str, int]] = {}
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            a, b, distance = row["from"], row["to"], int(row["distance"])
            graph.setdefault(a, {})[b] = distance
            graph.setdefault(b, {})[a] = distance
    return graph

def sort_parcels(parcels: List[Parcel]) -> List[Parcel]:
    """Sort by priority (ascending), then deadline, then value (descending)."""
    return sorted(parcels, key=lambda p: (p.priority, p.deadline, -p.value))

def knapsack(parcels: List[Parcel], capacity: int) -> Tuple[List[Parcel], int]:
    """0/1 knapsack using dynamic programming; each parcel is selected at most once."""
    n = len(parcels)
    dp = [[0] * (capacity + 1) for _ in range(n + 1)]
    for i, p in enumerate(parcels, start=1):
        for cap in range(capacity + 1):
            dp[i][cap] = dp[i-1][cap]
            if p.weight <= cap:
                dp[i][cap] = max(dp[i][cap], dp[i-1][cap-p.weight] + p.value)
    chosen = []
    cap = capacity
    for i in range(n, 0, -1):
        if dp[i][cap] != dp[i-1][cap]:
            p = parcels[i-1]
            chosen.append(p)
            cap -= p.weight
    chosen.reverse()
    return chosen, dp[n][capacity]

def dijkstra(graph: Dict[str, Dict[str, int]], start: str) -> Tuple[Dict[str, float], Dict[str, Optional[str]]]:
    """Shortest distance and predecessor from start; non-negative road distances."""
    import heapq
    distances = {node: float("inf") for node in graph}
    previous = {node: None for node in graph}
    if start not in graph:
        return distances, previous
    distances[start] = 0
    heap = [(0, start)]
    while heap:
        dist, node = heapq.heappop(heap)
        if dist != distances[node]:
            continue
        for neighbor, weight in graph[node].items():
            new_dist = dist + weight
            if new_dist < distances[neighbor]:
                distances[neighbor] = new_dist
                previous[neighbor] = node
                heapq.heappush(heap, (new_dist, neighbor))
    return distances, previous

def reconstruct_path(previous: Dict[str, Optional[str]], target: str) -> List[str]:
    path = []
    node = target
    while node is not None:
        path.append(node)
        node = previous.get(node)
    return list(reversed(path))

def nearest_neighbor_tsp(distance_matrix: Dict[str, Dict[str, float]], start: str) -> Tuple[List[str], float]:
    """Approximate TSP route: repeatedly visit the nearest unvisited node."""
    if start not in distance_matrix:
        return [start], 0.0
    unvisited = set(distance_matrix) - {start}
    route = [start]
    total = 0.0
    current = start
    while unvisited:
        reachable = [(distance_matrix[current].get(node, float("inf")), node)
                     for node in unvisited]
        distance, next_node = min(reachable)
        if distance == float("inf"):
            # No connection to remaining nodes; report a partial route safely.
            break
        total += distance
        route.append(next_node)
        unvisited.remove(next_node)
        current = next_node
    if current in distance_matrix and start in distance_matrix[current]:
        total += distance_matrix[current][start]
        route.append(start)
    return route, total

def all_pairs_shortest_paths(graph: Dict[str, Dict[str, int]]) -> Dict[str, Dict[str, float]]:
    """Run Dijkstra from each node to create the distance matrix."""
    matrix = {}
    for node in graph:
        matrix[node], _ = dijkstra(graph, node)
    return matrix

def plan_delivery(parcels: List[Parcel], graph: Dict[str, Dict[str, int]],
                  start: str, capacity: int = 15):
    prioritized = sort_parcels(parcels)
    selected, value = knapsack(prioritized, capacity)
    matrix = all_pairs_shortest_paths(graph)
    destinations = list(dict.fromkeys(p.destination for p in selected))
    # Only locations present in the graph are route stops.
    stops = [start] + [d for d in destinations if d != start and d in graph]
    submatrix = {a: {b: matrix[a][b] for b in stops} for a in stops}
    route, route_distance = nearest_neighbor_tsp(submatrix, start)
    return prioritized, selected, value, route, route_distance, matrix

def print_report(parcels, capacity=15, start="Depot"):
    graph = load_graph()
    prioritized, selected, value, route, route_distance, matrix = plan_delivery(
        parcels, graph, start, capacity)
    print("=" * 68)
    print("       INTELLIGENT COURIER PLANNING SYSTEM - DEMO")
    print("=" * 68)
    print(f"Vehicle capacity: {capacity} kg | Starting point: {start}")
    print("\n1) PRIORITIZED PARCELS")
    print(f"{'ID':<7}{'Destination':<16}{'Weight':>8}{'Priority':>10}{'Deadline':>14}")
    for p in prioritized:
        print(f"{p.parcel_id:<7}{p.destination:<16}{p.weight:>8}{p.priority:>10}{p.deadline:>14}")
    print("\n2) OPTIMAL PACKAGE SELECTION (0/1 KNAPSACK)")
    print(f"Selected {len(selected)} parcels | Total weight: {sum(p.weight for p in selected)} kg"
          f" | Total value: {value}")
    print("Selected IDs:", ", ".join(p.parcel_id for p in selected) or "None")
    print("\n3) DELIVERY ROUTE (Nearest Neighbor TSP approximation)")
    print(" -> ".join(route))
    print(f"Estimated route distance: {route_distance:.1f} km")
    print("\n4) SHORTEST DISTANCES FROM DEPOT (Dijkstra)")
    distances, previous = dijkstra(graph, start)
    for node in sorted(distances):
        if distances[node] != float("inf"):
            print(f"{start} to {node}: {distances[node]:.1f} km")
    print("\nNote: route is an approximation; actual roads/traffic may differ.")
    print("=" * 68)

if __name__ == "__main__":
    parcels = load_parcels()
    print_report(parcels)
