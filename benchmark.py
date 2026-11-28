"""Runtime benchmark for core algorithms. Run: python benchmark.py"""
import time, random, csv
from pathlib import Path
from main import Parcel, sort_parcels, knapsack, dijkstra

def elapsed(fn, repeats=3):
    values=[]
    for _ in range(repeats):
        t=time.perf_counter(); fn(); values.append(time.perf_counter()-t)
    return min(values)

rows=[]
for n in [10, 25, 50, 100, 200]:
    parcels=[Parcel(f"P{i}", "D", random.randint(1,10), random.randint(1,5),
                    "2026-12-31", random.randint(10,100)) for i in range(n)]
    sort_t=elapsed(lambda: sort_parcels(parcels))
    # Cap at 100 to keep the DP table modest and reproducible.
    dp_t=elapsed(lambda: knapsack(parcels, 100))
    rows.append({"n":n,"sorting_seconds":sort_t,"knapsack_seconds":dp_t})
out=Path("outputs"); out.mkdir(exist_ok=True)
with open(out/"runtime_results.csv","w",newline="",encoding="utf-8") as f:
    writer=csv.DictWriter(f,fieldnames=rows[0].keys()); writer.writeheader(); writer.writerows(rows)
try:
    import matplotlib.pyplot as plt
    x=[r["n"] for r in rows]
    plt.figure(figsize=(8,5))
    plt.plot(x,[r["sorting_seconds"] for r in rows],marker="o",label="Sorting")
    plt.plot(x,[r["knapsack_seconds"] for r in rows],marker="s",label="0/1 Knapsack (capacity 100)")
    plt.xlabel("Number of parcels"); plt.ylabel("Runtime (seconds)")
    plt.title("Courier Algorithms - Runtime Comparison"); plt.grid(True); plt.legend()
    plt.tight_layout(); plt.savefig(out/"runtime_chart.png",dpi=160)
    print("Chart saved to outputs/runtime_chart.png")
except ImportError:
    print("matplotlib not installed; CSV results saved. Install with: pip install matplotlib")
print("Runtime data saved to outputs/runtime_results.csv")
for row in rows: print(row)
