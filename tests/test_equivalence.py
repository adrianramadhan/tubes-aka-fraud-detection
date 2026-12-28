import random
import unittest
from pathlib import Path

from config import SEED
from src.evaluator_iterative import evaluate_iterative
from src.evaluator_recursive import evaluate_recursive
from src.generator import generate_balanced_tree, generate_skewed_tree, generate_transaction
from src.io_loader import load_from_json
from src.models import Predicate, RuleNode, Transaction


class TestFraudTreeEvaluation(unittest.TestCase):
    def test_single_leaf_tree(self):
        tx = Transaction(nominal=15_000_000, perangkat="mobile", negara="ID", jam_transaksi=12)
        leaf_true = RuleNode(predicate=Predicate("nominal", ">", 10_000_000))
        leaf_false = RuleNode(predicate=Predicate("nominal", ">", 20_000_000))

        for node, expected in [(leaf_true, True), (leaf_false, False)]:
            r_rec = evaluate_recursive(node, tx)
            r_iter = evaluate_iterative(node, tx)
            self.assertEqual(r_rec.decision, expected)
            self.assertEqual(r_iter.decision, expected)
            self.assertEqual(r_rec.basic_ops, 1)
            self.assertEqual(r_iter.basic_ops, 1)

    def test_truth_table_and_or(self):
        tx = Transaction(nominal=10_000_000, perangkat="mobile", negara="ID", jam_transaksi=12)
        t_leaf = RuleNode(predicate=Predicate("nominal", "==", 10_000_000))
        f_leaf = RuleNode(predicate=Predicate("nominal", "!=", 10_000_000))

        cases = [
            ("AND", t_leaf, t_leaf, True, 3),
            ("AND", t_leaf, f_leaf, False, 3),
            ("AND", f_leaf, t_leaf, False, 2),
            ("AND", f_leaf, f_leaf, False, 2),
            ("OR", t_leaf, t_leaf, True, 2),
            ("OR", t_leaf, f_leaf, True, 2),
            ("OR", f_leaf, t_leaf, True, 3),
            ("OR", f_leaf, f_leaf, False, 3),
        ]

        for op, left, right, expected_dec, expected_ops in cases:
            tree = RuleNode(op=op, left=left, right=right)
            r_rec = evaluate_recursive(tree, tx)
            r_iter = evaluate_iterative(tree, tx)
            self.assertEqual(r_rec.decision, expected_dec)
            self.assertEqual(r_iter.decision, expected_dec)
            self.assertEqual(r_rec.basic_ops, expected_ops)
            self.assertEqual(r_iter.basic_ops, expected_ops)

    def test_equivalence_random_trees(self):
        rng = random.Random(SEED)
        for _ in range(100):
            n_bal = rng.choice([15, 31, 63, 127, 255])
            tree_bal = generate_balanced_tree(n_bal, rng, "average")
            tx = generate_transaction(rng, "average")
            r_rec = evaluate_recursive(tree_bal, tx)
            r_iter = evaluate_iterative(tree_bal, tx)
            self.assertEqual(r_rec.decision, r_iter.decision)
            self.assertEqual(r_rec.basic_ops, r_iter.basic_ops)

            n_skew = rng.choice([15, 31, 63, 127])
            tree_skew = generate_skewed_tree(n_skew, rng, "average")
            r_rec_s = evaluate_recursive(tree_skew, tx)
            r_iter_s = evaluate_iterative(tree_skew, tx)
            self.assertEqual(r_rec_s.decision, r_iter_s.decision)
            self.assertEqual(r_rec_s.basic_ops, r_iter_s.basic_ops)

    def test_sample_json_input(self):
        sample_path = Path(__file__).resolve().parent.parent / "data" / "sample_rules.json"
        root, transactions = load_from_json(str(sample_path))
        expected = [True, True, False]
        for tx, exp in zip(transactions, expected):
            r_rec = evaluate_recursive(root, tx)
            r_iter = evaluate_iterative(root, tx)
            self.assertEqual(r_rec.decision, exp)
            self.assertEqual(r_iter.decision, exp)
            self.assertEqual(r_rec.basic_ops, r_iter.basic_ops)

    def test_recursion_depth_limit_edge_case(self):
        rng = random.Random(SEED)
        deep_tree = generate_skewed_tree(2501, rng, "worst")  # depth = 1251
        tx = generate_transaction(rng, "worst")

        with self.assertRaises(RecursionError):
            evaluate_recursive(deep_tree, tx)

        r_iter = evaluate_iterative(deep_tree, tx)
        self.assertTrue(r_iter.decision)
        self.assertEqual(r_iter.basic_ops, 2501)


if __name__ == "__main__":
    unittest.main()
