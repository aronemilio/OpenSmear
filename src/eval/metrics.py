"""Métricas de clasificación y matriz de confusión sin dependencias pesadas."""

from __future__ import annotations

from typing import Sequence


def confusion_matrix(
    y_true: Sequence[int],
    y_pred: Sequence[int],
    num_classes: int | None = None,
) -> list[list[int]]:
    """Calcula la matriz de confusión [real][predicho]."""
    if len(y_true) != len(y_pred):
        raise ValueError("y_true y y_pred deben tener la misma longitud")
    if not y_true:
        raise ValueError("y_true y y_pred no pueden estar vacíos")

    n_cls = num_classes or (max(max(y_true), max(y_pred)) + 1)
    mat = [[0] * n_cls for _ in range(n_cls)]
    for t, p in zip(y_true, y_pred):
        if not (0 <= t < n_cls and 0 <= p < n_cls):
            raise ValueError(f"Etiqueta fuera de rango [0, {n_cls}): {(t, p)}")
        mat[t][p] += 1
    return mat


def classification_metrics(
    y_true: Sequence[int],
    y_pred: Sequence[int],
    num_classes: int | None = None,
) -> dict[str, object]:
    """Calcula accuracy, recall macro, F1 macro y matriz de confusión."""
    mat = confusion_matrix(y_true, y_pred, num_classes=num_classes)
    n_cls = len(mat)
    total = len(y_true)
    correct = sum(mat[i][i] for i in range(n_cls))

    recalls: list[float] = []
    f1s: list[float] = []
    for c in range(n_cls):
        tp = mat[c][c]
        fn = sum(mat[c]) - tp
        fp = sum(mat[r][c] for r in range(n_cls)) - tp
        precision = tp / (tp + fp) if (tp + fp) else 0.0
        recall = tp / (tp + fn) if (tp + fn) else 0.0
        f1 = (2 * precision * recall / (precision + recall)) if (precision + recall) else 0.0
        recalls.append(recall)
        f1s.append(f1)

    return {
        "accuracy": correct / total,
        "macro_recall": sum(recalls) / n_cls,
        "macro_f1": sum(f1s) / n_cls,
        "per_class_recall": recalls,
        "per_class_f1": f1s,
        "confusion_matrix": mat,
    }
