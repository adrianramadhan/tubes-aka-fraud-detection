import csv
import json
import platform
import random
import statistics
import sys
import time
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from config import BALANCED_SIZES, REPEATS, SEED, SKEWED_SIZES
from src.evaluator_iterative import evaluate_iterative
from src.evaluator_recursive import evaluate_recursive
from src.generator import generate_balanced_tree, generate_skewed_tree, generate_transaction


def run_benchmarks() -> None:
    default_limit = sys.getrecursionlimit()
    sys.setrecursionlimit(20000)

    out_dir = ROOT_DIR / "results" / "raw"
    out_dir.mkdir(parents=True, exist_ok=True)

    env_info = {
        "python_version": platform.python_version(),
        "os": platform.platform(),
        "processor": platform.processor(),
        "seed": SEED,
        "repeats": REPEATS,
        "default_recursion_limit": default_limit,
        "benchmark_recursion_limit": sys.getrecursionlimit(),
    }
    (out_dir / "env_info.json").write_text(json.dumps(env_info, indent=2), encoding="utf-8")

    raw_rows = []
    summary_rows = []

    topologies = [
        ("balanced", BALANCED_SIZES, generate_balanced_tree),
        ("skewed", SKEWED_SIZES, generate_skewed_tree),
    ]
    scenarios = ["best", "average", "worst"]
    algorithms = [
        ("recursive", evaluate_recursive),
        ("iterative", evaluate_iterative),
    ]

    rng = random.Random(SEED)
    batch_size = 20

    for topo_name, sizes, tree_fn in topologies:
        for scenario in scenarios:
            for n in sizes:
                tree = tree_fn(n, rng, scenario)
                txs = [generate_transaction(rng, scenario) for _ in range(batch_size)]

                for algo_name, eval_fn in algorithms:
                    eval_fn(tree, txs[0])  # warm-up

                    times_ms = []
                    ops_list = []
                    depths_list = []

                    for rep in range(1, REPEATS + 1):
                        t0 = time.perf_counter_ns()
                        for tx in txs:
                            res = eval_fn(tree, tx)
                            ops_list.append(res.basic_ops)
                            depths_list.append(res.max_depth)
                        t1 = time.perf_counter_ns()

                        avg_ms = (t1 - t0) / batch_size / 1_000_000.0
                        times_ms.append(avg_ms)

                        raw_rows.append({
                            "topology": topo_name,
                            "scenario": scenario,
                            "n": n,
                            "algorithm": algo_name,
                            "repeat": rep,
                            "time_ms": round(avg_ms, 6),
                            "basic_ops": round(statistics.mean(ops_list[-batch_size:]), 2),
                            "max_depth": max(depths_list[-batch_size:]),
                        })

                    summary_rows.append({
                        "topology": topo_name,
                        "scenario": scenario,
                        "n": n,
                        "algorithm": algo_name,
                        "mean_ms": round(statistics.mean(times_ms), 6),
                        "median_ms": round(statistics.median(times_ms), 6),
                        "std_ms": round(statistics.stdev(times_ms), 6) if len(times_ms) > 1 else 0.0,
                        "mean_basic_ops": round(statistics.mean(ops_list), 2),
                        "max_depth": max(depths_list),
                    })

    raw_csv = out_dir / "benchmark_raw.csv"
    with raw_csv.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(raw_rows[0].keys()))
        writer.writeheader()
        writer.writerows(raw_rows)

    summary_csv = out_dir / "benchmark_summary.csv"
    with summary_csv.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(summary_rows[0].keys()))
        writer.writeheader()
        writer.writerows(summary_rows)

    print(f"Benchmark selesai:\n- {raw_csv}\n- {summary_csv}")


if __name__ == "__main__":
    run_benchmarks()
