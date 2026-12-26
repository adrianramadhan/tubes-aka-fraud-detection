"""Generator pohon aturan (balanced & skewed) dan data transaksi pseudo-acak."""

import random
from src.models import Predicate, RuleNode, Transaction

DEVICES = ["mobile", "web", "unknown_device", "emulator"]
COUNTRIES = ["ID", "SG", "US", "RU"]


def _random_predicate(rng: random.Random) -> Predicate:
    """Membuat predikat acak dengan peluang True sekitar 50% pada transaksi acak."""
    choice = rng.randint(0, 3)
    if choice == 0:
        return Predicate("nominal", ">", 10_000_000)
    if choice == 1:
        return Predicate("perangkat", "in", ["unknown_device", "emulator"])
    if choice == 2:
        return Predicate("negara", "!=", "ID")
    return Predicate("jam_transaksi", "<", 6)


def _worst_true_predicate(index: int) -> Predicate:
    """Predikat yang selalu bernilai True terhadap transaksi skenario worst."""
    mod = index % 4
    if mod == 0:
        return Predicate("nominal", ">", 1_000_000)
    if mod == 1:
        return Predicate("perangkat", "==", "emulator")
    if mod == 2:
        return Predicate("negara", "!=", "ID")
    return Predicate("jam_transaksi", "<", 5)


def generate_transaction(rng: random.Random, scenario: str = "average") -> Transaction:
    """Membangkitkan satu transaksi sesuai skenario uji (best, average, worst)."""
    if scenario == "best":
        # Nominal kecil sehingga predikat akar (nominal > 50_000_000) langsung False
        return Transaction(nominal=100_000, perangkat="mobile", negara="ID", jam_transaksi=14)
    if scenario == "worst":
        # Memenuhi seluruh kondisi fraud sehingga tidak pernah terjadi short-circuit
        return Transaction(nominal=25_000_000, perangkat="emulator", negara="RU", jam_transaksi=2)
    return Transaction(
        nominal=rng.choice([500_000, 2_000_000, 15_000_000, 30_000_000]),
        perangkat=rng.choice(DEVICES),
        negara=rng.choice(COUNTRIES),
        jam_transaksi=rng.randint(0, 23),
    )


def generate_balanced_tree(num_nodes: int, rng: random.Random, scenario: str = "average") -> RuleNode:
    """Membangkitkan full binary tree seimbang dengan total num_nodes (harus ganjil)."""
    if num_nodes < 1 or num_nodes % 2 == 0:
        raise ValueError("num_nodes harus bilangan ganjil >= 1")

    num_leaves = (num_nodes + 1) // 2
    leaf_idx = 0

    def _build(k_leaves: int, is_root: bool = False) -> RuleNode:
        nonlocal leaf_idx
        if k_leaves == 1:
            idx = leaf_idx
            leaf_idx += 1
            if scenario == "worst":
                return RuleNode(predicate=_worst_true_predicate(idx))
            return RuleNode(predicate=_random_predicate(rng))

        left_k = k_leaves // 2
        right_k = k_leaves - left_k

        if scenario == "best" and is_root:
            # Paksa anak kiri akar berupa daun yang memicu short-circuit AND -> False
            left_node = RuleNode(predicate=Predicate("nominal", ">", 50_000_000))
            right_node = _build(k_leaves - 1, is_root=False)
            return RuleNode(op="AND", left=left_node, right=right_node)

        op = "AND" if scenario == "worst" else rng.choice(["AND", "OR"])
        return RuleNode(op=op, left=_build(left_k), right=_build(right_k))

    return _build(num_leaves, is_root=True)


def generate_skewed_tree(num_nodes: int, rng: random.Random, scenario: str = "average") -> RuleNode:
    """Membangkitkan full binary tree miring kanan (right-skewed) secara iteratif.

    Dibangun secara iteratif dari bawah ke atas agar tidak terkena batas rekursi
    saat membangkitkan pohon berukuran besar.
    """
    if num_nodes < 1 or num_nodes % 2 == 0:
        raise ValueError("num_nodes harus bilangan ganjil >= 1")

    num_leaves = (num_nodes + 1) // 2

    def _make_leaf(idx: int) -> RuleNode:
        if scenario == "worst":
            return RuleNode(predicate=_worst_true_predicate(idx))
        return RuleNode(predicate=_random_predicate(rng))

    # Mulai dari daun paling bawah di sisi kanan
    current = _make_leaf(num_leaves - 1)

    for idx in range(num_leaves - 2, -1, -1):
        is_root = idx == 0
        if scenario == "best" and is_root:
            left_leaf = RuleNode(predicate=Predicate("nominal", ">", 50_000_000))
            op = "AND"
        else:
            left_leaf = _make_leaf(idx)
            op = "AND" if scenario == "worst" else rng.choice(["AND", "OR"])

        current = RuleNode(op=op, left=left_leaf, right=current)

    return current
