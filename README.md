# Intelligent Courier Planning System
A Python capstone prototype for parcel prioritization, package selection, shortest paths, and delivery route approximation.

## Requirements
- Python 3.9 or newer
- Optional: matplotlib (for runtime chart)

## Run the application
Open a terminal in this project folder and run:
```bash
python main.py
```
The program reads `data/parcels.csv` and `data/roads.csv`, then prints parcel priorities, selected parcels, shortest distances, and a delivery route.

## Run tests
```bash
python -m unittest discover -s tests -v
```

## Generate runtime evidence
```bash
pip install matplotlib
python benchmark.py
```
This creates `outputs/runtime_results.csv` and `outputs/runtime_chart.png`.

## Algorithms
1. **Sorting:** Python's Timsort; priority ascending, deadline ascending, value descending. Complexity O(n log n).
2. **0/1 Knapsack:** Dynamic programming; maximize parcel value under capacity. Complexity O(nW), where W is capacity.
3. **Dijkstra:** shortest distance from a source in a non-negative weighted graph. With a binary heap, approximately O((V+E) log V).
4. **Nearest Neighbor TSP:** greedy approximation; repeatedly visits the closest unvisited destination and returns to depot. O(k²) for k stops.

## Data formats
`parcels.csv`: parcel ID, destination, weight, priority, deadline, value.
`roads.csv`: undirected road edges and distance in km.

## Limitations
The sample dataset is synthetic. The route is an approximation, uses static road distances, and does not model live traffic, vehicle restrictions, time windows, or multiple vehicles. Real deployment would need map/traffic data and stronger routing optimization.
