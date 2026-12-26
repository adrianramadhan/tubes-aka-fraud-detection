from typing import List, Tuple
from src.models import EvalResult, RuleNode, Transaction


def evaluate_iterative(root: RuleNode, tx: Transaction) -> EvalResult:
    # Stack menyimpan (node, state): state 0 = kunjungi, state 1 = cek short-circuit anak kiri
    stack: List[Tuple[RuleNode, int]] = [(root, 0)]
    basic_ops = 0
    max_depth = 1
    last_val = False

    while stack:
        if len(stack) > max_depth:
            max_depth = len(stack)

        node, state = stack.pop()

        if state == 0:
            basic_ops += 1
            if node.is_leaf():
                assert node.predicate is not None
                last_val = node.predicate.evaluate(tx)
            else:
                assert node.left is not None
                stack.append((node, 1))
                stack.append((node.left, 0))
        else:
            if node.op == "AND" and not last_val:
                last_val = False
            elif node.op == "OR" and last_val:
                last_val = True
            else:
                assert node.right is not None
                stack.append((node.right, 0))

    return EvalResult(decision=last_val, basic_ops=basic_ops, max_depth=max_depth)
