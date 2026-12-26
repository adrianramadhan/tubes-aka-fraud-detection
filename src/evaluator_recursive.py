from src.models import EvalResult, RuleNode, Transaction


def evaluate_recursive(root: RuleNode, tx: Transaction) -> EvalResult:
    basic_ops = 0
    max_depth = 0

    def _walk(node: RuleNode, depth: int) -> bool:
        nonlocal basic_ops, max_depth
        basic_ops += 1
        if depth > max_depth:
            max_depth = depth

        if node.is_leaf():
            assert node.predicate is not None
            return node.predicate.evaluate(tx)

        assert node.left is not None and node.right is not None
        left_val = _walk(node.left, depth + 1)

        # Short-circuit evaluation
        if node.op == "AND" and not left_val:
            return False
        if node.op == "OR" and left_val:
            return True

        return _walk(node.right, depth + 1)

    decision = _walk(root, 1)
    return EvalResult(decision=decision, basic_ops=basic_ops, max_depth=max_depth)
