"""Partición agrupada por lámina o paciente para prevenir data leakage."""

from __future__ import annotations

import random
from collections import defaultdict
from typing import Hashable, Sequence


def grouped_train_val_test_split(
    groups: Sequence[Hashable],
    train_ratio: float = 0.70,
    val_ratio: float = 0.15,
    seed: int = 42,
) -> tuple[list[int], list[int], list[int]]:
    """Divide índices en train/val/test garantizando que ningún grupo se repita entre splits."""
    if not (0.0 < train_ratio < 1.0 and 0.0 <= val_ratio < 1.0 and train_ratio + val_ratio < 1.0):
        raise ValueError("train_ratio y val_ratio deben ser positivos y sumar menos de 1.0")

    by_group: dict[Hashable, list[int]] = defaultdict(list)
    for idx, g in enumerate(groups):
        by_group[g].append(idx)

    unique_groups = list(by_group.keys())
    rng = random.Random(seed)
    rng.shuffle(unique_groups)

    n = len(unique_groups)
    n_train = max(1, int(round(n * train_ratio)))
    n_val = max(1, int(round(n * val_ratio))) if n >= 3 else 0
    if n_train + n_val >= n and n >= 3:
        n_train = max(1, n - n_val - 1)

    train_groups = unique_groups[:n_train]
    val_groups = unique_groups[n_train : n_train + n_val]
    test_groups = unique_groups[n_train + n_val :]

    train_idx = [i for g in train_groups for i in by_group[g]]
    val_idx = [i for g in val_groups for i in by_group[g]]
    test_idx = [i for g in test_groups for i in by_group[g]]
    return train_idx, val_idx, test_idx
