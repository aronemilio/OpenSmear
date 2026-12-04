"""Entrenamiento reproducible en PyTorch y exportación ONNX para OpenSmear."""

from __future__ import annotations

import argparse
import csv
import random
from pathlib import Path
from typing import Any

import yaml

from src.data.splitter import grouped_train_val_test_split


def load_config(path: str | Path) -> dict[str, Any]:
    """Carga un archivo YAML de configuración de experimento."""
    with Path(path).open("r", encoding="utf-8") as fh:
        cfg = yaml.safe_load(fh)
    if not isinstance(cfg, dict):
        raise ValueError(f"Configuración inválida en {path}")
    return cfg


def build_split_manifests(
    manifest_csv: str | Path,
    out_dir: str | Path,
    group_col: str = "slide_id",
    train_ratio: float = 0.70,
    val_ratio: float = 0.15,
    seed: int = 42,
) -> dict[str, int]:
    """Genera train.csv, val.csv y test.csv agrupados sin fuga de datos."""
    with Path(manifest_csv).open("r", encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))
    if not rows:
        raise ValueError("El manifiesto de entrada está vacío")
    if group_col not in rows[0]:
        raise ValueError(f"Falta columna de agrupación '{group_col}' en {manifest_csv}")

    groups = [row[group_col] for row in rows]
    train_idx, val_idx, test_idx = grouped_train_val_test_split(
        groups, train_ratio=train_ratio, val_ratio=val_ratio, seed=seed
    )

    out_path = Path(out_dir)
    out_path.mkdir(parents=True, exist_ok=True)
    fieldnames = list(rows[0].keys())
    counts: dict[str, int] = {}
    for split_name, indices in (("train", train_idx), ("val", val_idx), ("test", test_idx)):
        counts[split_name] = len(indices)
        with (out_path / f"{split_name}.csv").open("w", encoding="utf-8", newline="") as fh:
            writer = csv.DictWriter(fh, fieldnames=fieldnames)
            writer.writeheader()
            for idx in indices:
                writer.writerow(rows[idx])
    return counts


def export_onnx(model: Any, export_path: str | Path, image_size: int = 224) -> Path:
    """Exporta un modelo PyTorch a ONNX para inferencia offline ligera."""
    import torch

    out = Path(export_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    model.eval()
    dummy = torch.randn(1, 3, image_size, image_size)
    torch.onnx.export(
        model,
        dummy,
        str(out),
        input_names=["image"],
        output_names=["logits"],
        dynamic_axes={"image": {0: "batch"}, "logits": {0: "batch"}},
        opset_version=17,
    )
    return out


def build_resnet18(num_classes: int, pretrained: bool = True) -> Any:
    """Construye el backbone ResNet-18 configurado para clasificación de frotis."""
    import torch.nn as nn
    from torchvision import models

    weights = models.ResNet18_Weights.DEFAULT if pretrained else None
    net = models.resnet18(weights=weights)
    net.fc = nn.Linear(net.fc.in_features, num_classes)
    return net


def run_training(cfg: dict[str, Any], dry_run: bool = False) -> None:
    """Ejecuta el pipeline de entrenamiento o valida configuración en modo dry-run."""
    seed = int(cfg.get("seed", 42))
    random.seed(seed)
    model_cfg = cfg["model"]
    train_cfg = cfg["training"]

    if dry_run:
        print(
            f"[dry-run] seed={seed} model={model_cfg['name']} "
            f"classes={model_cfg['num_classes']} epochs={train_cfg['epochs']}"
        )
        return

    import torch

    torch.manual_seed(seed)
    net = build_resnet18(
        num_classes=int(model_cfg["num_classes"]),
        pretrained=bool(model_cfg.get("pretrained", True)),
    )
    out = export_onnx(net, Path(cfg["data"]["processed_dir"]) / "model.onnx")
    print(f"Modelo inicializado y exportado a {out}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Entrenamiento reproducible OpenSmear")
    parser.add_argument("--config", default="configs/default.yaml")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    run_training(load_config(args.config), dry_run=args.dry_run)


if __name__ == "__main__":
    main()
