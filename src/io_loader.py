"""Parser opsional untuk membaca pohon aturan dan transaksi dari berkas JSON."""

import json
from pathlib import Path
from typing import Dict, List, Tuple
from src.models import Predicate, RuleNode, Transaction


def _parse_node(data: Dict) -> RuleNode:
    if "predicate" in data:
        p = data["predicate"]
        return RuleNode(predicate=Predicate(attr=p["attr"], op=p["op"], value=p["value"]))
    return RuleNode(
        op=data["op"],
        left=_parse_node(data["left"]),
        right=_parse_node(data["right"]),
    )


def load_from_json(filepath: str) -> Tuple[RuleNode, List[Transaction]]:
    """Memuat satu pohon aturan dan daftar transaksi dari file JSON."""
    raw = json.loads(Path(filepath).read_text(encoding="utf-8"))
    root = _parse_node(raw["rule_tree"])
    transactions = [Transaction(**tx) for tx in raw["transactions"]]
    return root, transactions
