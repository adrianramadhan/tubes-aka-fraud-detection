import argparse
import random
import sys
import unittest

from config import SEED
from src.evaluator_iterative import evaluate_iterative
from src.evaluator_recursive import evaluate_recursive
from src.generator import generate_balanced_tree, generate_transaction
from src.io_loader import load_from_json


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Evaluasi Pohon Aturan Deteksi Fraud: Tree-Walk Rekursif vs Iteratif"
    )
    parser.add_argument(
        "--mode",
        choices=["demo", "file", "test", "benchmark", "plot"],
        default="demo",
    )
    parser.add_argument("--input", default="data/sample_rules.json")
    args = parser.parse_args()

    if args.mode == "demo":
        rng = random.Random(SEED)
        tree = generate_balanced_tree(31, rng, "average")
        tx = generate_transaction(rng, "average")
        r_rec = evaluate_recursive(tree, tx)
        r_iter = evaluate_iterative(tree, tx)
        print(f"Transaksi: {tx}")
        print(f"Rekursif : fraud={r_rec.decision}, ops={r_rec.basic_ops}, depth={r_rec.max_depth}")
        print(f"Iteratif : fraud={r_iter.decision}, ops={r_iter.basic_ops}, depth={r_iter.max_depth}")

    elif args.mode == "file":
        root, transactions = load_from_json(args.input)
        print(f"Memuat berkas: {args.input} ({len(transactions)} transaksi)")
        for idx, tx in enumerate(transactions, start=1):
            r_rec = evaluate_recursive(root, tx)
            r_iter = evaluate_iterative(root, tx)
            print(
                f"Tx #{idx}: fraud={r_rec.decision} | "
                f"ops(rec={r_rec.basic_ops}, iter={r_iter.basic_ops}) | "
                f"depth(rec={r_rec.max_depth}, iter={r_iter.max_depth})"
            )

    elif args.mode == "test":
        suite = unittest.defaultTestLoader.discover("tests")
        result = unittest.TextTestRunner(verbosity=2).run(suite)
        sys.exit(0 if result.wasSuccessful() else 1)

    elif args.mode == "benchmark":
        from scripts.run_benchmark import run_benchmarks

        run_benchmarks()

    elif args.mode == "plot":
        from scripts.generate_plots import main as plot_main

        plot_main()


if __name__ == "__main__":
    main()
