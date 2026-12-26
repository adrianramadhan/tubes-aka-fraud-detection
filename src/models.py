from dataclasses import dataclass
from typing import Any, Optional


@dataclass(frozen=True)
class Transaction:
    nominal: float
    perangkat: str
    negara: str
    jam_transaksi: int  # 0..23


@dataclass(frozen=True)
class Predicate:
    attr: str
    op: str
    value: Any

    def evaluate(self, tx: Transaction) -> bool:
        tx_val = getattr(tx, self.attr)
        if self.op == ">":
            return tx_val > self.value
        if self.op == ">=":
            return tx_val >= self.value
        if self.op == "<":
            return tx_val < self.value
        if self.op == "<=":
            return tx_val <= self.value
        if self.op == "==":
            return tx_val == self.value
        if self.op == "!=":
            return tx_val != self.value
        if self.op == "in":
            return tx_val in self.value
        raise ValueError(f"Operator tidak dikenal: {self.op}")


@dataclass
class RuleNode:
    op: Optional[str] = None  # "AND" atau "OR"
    left: Optional["RuleNode"] = None
    right: Optional["RuleNode"] = None
    predicate: Optional[Predicate] = None

    def is_leaf(self) -> bool:
        return self.predicate is not None


@dataclass(frozen=True)
class EvalResult:
    decision: bool
    basic_ops: int
    max_depth: int
